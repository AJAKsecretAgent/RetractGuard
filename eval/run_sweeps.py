"""Seeded sweeps. Usage: python -m eval.run_sweeps [--trials 400] [--seed 5000] [--backend proxy|isaac] [--workers 5]"""
import argparse
import csv
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path

import numpy as np

from config import Config
from envs.proxy_tissue import ProxyBackend
from envs.replay import ReplayBackend
from envs.surgical_env import Scenario, SurgicalEnv
from router import PLANNERS
from twin import DriftMarginTwin

# Which hidden perturbations each condition switches on: (drift, stiffness, anchors).
CONDITIONS = {
    "control": (False, False, False),   # zero-fault negative control
    "matched": (True, False, False),    # drift only; tissue matches the twin's nominal values
    "stiffness": (True, True, False),
    "anchors": (True, False, True),
    "combined": (True, True, True),
}


def make_scenarios(cfg, condition, seeds):
    """The same seed gives the same draws in every condition, so all comparisons are paired."""
    drift, stiff, anchors = CONDITIONS[condition]
    scenarios = []
    for seed in seeds:
        rng = np.random.default_rng([seed, 0])
        u = {k: rng.uniform(*getattr(cfg, k + "_range")) for k in
             ("clearance", "drift_amp", "onset", "ramp", "stiffness", "anchor_shift", "anchor_release")}
        if not drift:
            u["drift_amp"] = 0.0
        if not stiff:
            u["stiffness"] = 1.0
        if not anchors:
            u["anchor_shift"] = u["anchor_release"] = 0.0
        scenarios.append(Scenario(seed, **u))
    return scenarios


def run_batch(cfg, backend, planner_name, scenarios, twin, on_step=None):
    """Run one planner on a batch; returns one result row per scenario."""
    env = SurgicalEnv(cfg, backend)
    observations = env.reset(scenarios)
    cls = PLANNERS[planner_name]
    planners = [cls(cfg, twin) if cls is PLANNERS["commitment_aware"] else cls(cfg) for _ in scenarios]
    reversals, waits = np.zeros(len(scenarios), int), np.zeros(len(scenarios), int)
    direction = np.zeros(len(scenarios))
    while not env.done.all():
        active = ~env.done
        before = np.array([a.insertion for a in env.arms])
        commands = [p.act(o) for p, o in zip(planners, observations)]
        waits += active & np.array([a.outside and c[1] <= cfg.mouth for a, c in zip(env.arms, commands)])
        observations = env.step(commands)
        move = np.sign(np.array([a.insertion for a in env.arms]) - before)
        reversals += (move * direction < 0) & active
        direction = np.where(move != 0, move, direction)
        if on_step:
            on_step(env, planners)
    shortest = 2 * (cfg.direct_goal - cfg.mouth)
    rows = []
    for i, (s, arm) in enumerate(zip(scenarios, env.arms)):
        completed = bool(env._work_done(i) and arm.outside and not env.event[i])
        rows.append(dict(
            seed=s.seed, planner=planner_name, violation=int(env.event[i]), entered=int(env.entered[i]),
            safe_exit=int(env.entered[i] and arm.outside and not env.event[i]), completed=int(completed),
            time=round(env.end_time[i], 2), detour_cost=round(env.path[i] / shortest - 1, 4),
            took_detour=int(abs(arm.yaw) > 1e-9), waited_steps=int(waits[i]),
            reversals=int(reversals[i]), peak_force=round(env.peak_force[i], 4)))
    return rows


def make_backend(kind, cfg, num_envs):
    if kind == "isaac":
        from envs.isaac_backend import IsaacBackend
        return ReplayBackend(IsaacBackend(cfg, num_envs))
    return ReplayBackend(ProxyBackend(cfg))


def run_condition(job):
    """All planners on one condition, sharing one tissue simulation. Conditions run in parallel."""
    kind, cfg, condition, seeds = job
    backend, twin = make_backend(kind, cfg, len(seeds)), DriftMarginTwin(cfg)
    scenarios = make_scenarios(cfg, condition, seeds)
    rows = [{"condition": condition, **r} for name in PLANNERS
            for r in run_batch(cfg, backend, name, scenarios, twin)]
    backend.close()
    return rows


def wilson(k, n, z=1.96):
    p, d = k / n, 1 + z * z / n
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    mid = (p + z * z / (2 * n)) / d
    return max(0.0, mid - half), min(1.0, mid + half)


def summarise(rows):
    """One row per (condition, planner)."""
    out = []
    for cond in CONDITIONS:
        for name in PLANNERS:
            r = [x for x in rows if x["condition"] == cond and x["planner"] == name]
            total = lambda key: sum(x[key] for x in r)
            done = [x for x in r if x["completed"]]
            lo, hi = wilson(total("violation"), len(r))
            out.append({
                "condition": cond, "planner": name, "trials": len(r),
                "violation_rate": total("violation") / len(r), "violation_ci_low": lo, "violation_ci_high": hi,
                "entered": total("entered"),
                "safe_exit_rate": total("safe_exit") / total("entered") if total("entered") else float("nan"),
                "completion_rate": len(done) / len(r),
                "completion_time_s": np.mean([x["time"] for x in done]) if done else float("nan"),
                "detour_cost": np.mean([x["detour_cost"] for x in done]) if done else float("nan")})
    return out


def markdown(summary):
    lines = ["| Condition | Planner | Violation rate (95% CI) | Safe exit (of entered) | Completed | Time (s) | Detour cost |",
             "|---|---|---|---|---|---|---|"]
    for s in summary:
        lines.append(
            f"| {s['condition']} | {s['planner']} | {s['violation_rate']:.1%} "
            f"({s['violation_ci_low']:.1%}–{s['violation_ci_high']:.1%}) | {s['safe_exit_rate']:.1%} (n={s['entered']}) | "
            f"{s['completion_rate']:.1%} | {s['completion_time_s']:.1f} | {s['detour_cost']:+.1%} |")
    return "\n".join(lines)


def check_control(rows):
    """Negative control: with no drift the router must behave exactly like the shortest path."""
    pick = lambda name: {x["seed"]: x for x in rows if x["condition"] == "control" and x["planner"] == name}
    ours, greedy = pick("commitment_aware"), pick("greedy")
    return {
        "stalled": sum(x["waited_steps"] > 0 for x in ours.values()),
        "oscillated": sum(x["reversals"] > 1 for x in ours.values()),  # one reversal = the normal exit
        "aborted_or_detoured": sum(not x["completed"] or x["took_detour"] for x in ours.values()),
        "slower_than_greedy": sum(x["time"] > greedy[s]["time"] for s, x in ours.items()),
    }


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, rows[0])
        w.writeheader()
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--trials", type=int, default=400)
    ap.add_argument("--seed", type=int, default=5000)
    ap.add_argument("--backend", choices=["proxy", "isaac"], default="proxy")
    ap.add_argument("--workers", type=int, default=min(5, max(1, (os.cpu_count() or 2) // 2)))
    ap.add_argument("--out", type=Path, help="default: results/, or results/isaac/ for Isaac Lab")
    args = ap.parse_args()

    cfg = Config()
    seeds = range(args.seed, args.seed + args.trials)
    jobs = [(args.backend, cfg, condition, seeds) for condition in CONDITIONS]
    out = args.out or Path("results/isaac" if args.backend == "isaac" else "results")
    os.environ["OPENBLAS_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "1"  # one core per worker
    # A fresh process per condition, because Isaac Lab launches one simulation per process.
    with ProcessPoolExecutor(args.workers, mp_context=get_context("spawn"), max_tasks_per_child=1) as pool:
        cells = list(pool.map(run_condition, jobs))
    rows = [row for cell in cells for row in cell]

    summary, control = summarise(rows), check_control(rows)
    out.mkdir(parents=True, exist_ok=True)
    write_csv(out / "trials.csv", rows)
    write_csv(out / "summary.csv", summary)
    verdict = "PASS" if not any(control.values()) else "FAIL"
    text = (f"Backend: {args.backend}. {args.trials} paired trials per cell, seeds {args.seed}–"
            f"{args.seed + args.trials - 1}. Time and detour cost are means over completed trials.\n\n"
            f"{markdown(summary)}\n\nNegative control: **{verdict}** "
            f"({', '.join(f'{k}: {v}' for k, v in control.items())}; trials out of {args.trials})\n")
    (out / "summary.md").write_text(text, encoding="utf-8")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
