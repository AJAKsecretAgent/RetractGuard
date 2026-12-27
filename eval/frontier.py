"""Safety against cost, with every baseline tuned. Usage: python -m eval.frontier [--trials 400] [--seed 5000]

Mixes drift-free ("control") and drifting ("combined") trials to cover a range of drift rates,
and ablates the router's two checks.
"""
import argparse
import os
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

from config import Config
from eval.run_sweeps import make_backend, make_scenarios, run_batch, write_csv
from router import DIRECT, PLANNERS, CommitmentAware
from twin import DriftMarginTwin

RATES = (0.05, 0.1, 0.25, 0.5, 0.75, 1.0)


class EntryCheckOnly(CommitmentAware):
    def keep_going(self, obs):
        return True


class ExitCheckOnly(CommitmentAware):
    def choose_route(self, obs):
        if self.entered:
            return super().choose_route(obs)
        self.entered = True
        return DIRECT


METHODS = {"greedy": ("greedy", {}), "commitment_aware": ("commitment_aware", {}),
           "entry_check_only": ("entry_check_only", {}), "exit_check_only": ("exit_check_only", {}),
           **{f"padding_{p * 1e3:.2f}mm": ("static_inflation", {"static_pad": p})
              for p in (0.002, 0.0025, 0.00275, 0.003, 0.00325, 0.0035, 0.00375)},
           "always_detour": ("static_inflation", {"static_pad": 1.0}),
           **{f"barrier_{f:.2f}N": ("myopic_barrier", {"barrier_force": f}) for f in (0.02, 0.05, 0.1, 0.15)}}


def run(job):
    condition, seeds, names = job
    PLANNERS.update(entry_check_only=EntryCheckOnly, exit_check_only=ExitCheckOnly)
    cfg, out = Config(), {}
    backend, scenarios = make_backend("proxy", cfg, len(seeds)), make_scenarios(cfg, condition, seeds)
    for name in names:
        planner, changes = METHODS[name]
        c = replace(cfg, **changes)
        twin = DriftMarginTwin(c) if issubclass(PLANNERS[planner], CommitmentAware) else None
        rows = run_batch(c, backend, planner, scenarios, twin)
        out[condition, name] = [np.mean([r[k] for r in rows]) for k in ("violation", "completed", "detour_cost", "time")]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--trials", type=int, default=400)
    ap.add_argument("--seed", type=int, default=5000)
    ap.add_argument("--workers", type=int, default=min(8, max(1, (os.cpu_count() or 2) // 2)))
    args = ap.parse_args()
    os.environ["OPENBLAS_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "1"
    seeds, names = range(args.seed, args.seed + args.trials), list(METHODS)
    jobs = [(cond, seeds, names[i::4]) for cond in ("control", "combined") for i in range(4)]
    with ProcessPoolExecutor(args.workers) as pool:
        cells = {k: v for part in pool.map(run, jobs) for k, v in part.items()}
    rows = []
    for rate in RATES:
        for name in names:
            v, done, cost, time = (1 - rate) * np.array(cells["control", name]) + rate * np.array(cells["combined", name])
            rows.append(dict(drift_rate=rate, method=name, violation_rate=v, completion_rate=done, path_cost=cost, time_s=time))
        block = rows[-len(names):]
        for r in block:  # beaten = another method is no worse on both and better on one
            r["beaten_by"] = " ".join(o["method"] for o in block if o is not r
                                      and o["violation_rate"] <= r["violation_rate"] and o["path_cost"] <= r["path_cost"]
                                      and (o["violation_rate"], o["path_cost"]) != (r["violation_rate"], r["path_cost"]))
    Path("results").mkdir(exist_ok=True)
    write_csv("results/frontier.csv", rows)
    lines = [f"Proxy backend, {args.trials} trials per condition, seeds {args.seed}-{seeds[-1]}. Path cost is the mean",
             "over all trials, relative to the direct route (a breached trial stops early, which lowers it).", ""]
    for rate in RATES:
        lines += [f"### Drift in {rate:.0%} of procedures", "", "| Method | Violations | Completed | Path cost | Time (s) | Beaten by |",
                  "|---|---|---|---|---|---|"]
        lines += [f"| {r['method']} | {r['violation_rate']:.2%} | {r['completion_rate']:.1%} | {r['path_cost']:+.1%} | "
                  f"{r['time_s']:.1f} | {r['beaten_by'] or '-'} |" for r in rows if r["drift_rate"] == rate] + [""]
    text = "\n".join(lines)
    Path("results/frontier.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
