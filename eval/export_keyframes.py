"""Headless keyframe export. Usage: python -m eval.export_keyframes [--seed N] [--backend proxy|isaac]

Writes four frames of one 'combined' scenario, each as <name>.vtk (tissue mesh with scalars,
opens in ParaView) and <name>.json (shaft pose, force and the twin's two scalars).
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

from config import Config
from eval.run_sweeps import make_backend, make_scenarios, run_batch
from router import CommitmentAware
from twin import DriftMarginTwin


def pick_seed(trials_csv):
    """First seed where greedy breaches and the commitment-aware router backs out and completes."""
    rows = [r for r in csv.DictReader(open(trials_csv, encoding="utf-8")) if r["condition"] == "combined"]
    greedy = {r["seed"] for r in rows if r["planner"] == "greedy" and r["violation"] == "1"}
    return next(int(r["seed"]) for r in rows if r["planner"] == "commitment_aware" and r["seed"] in greedy
                and r["completed"] == "1" and r["entered"] == "1" and r["took_detour"] == "1")


def write_vtk(path, points, tets, scalars):
    cells = tets if tets is not None else np.arange(len(points))[:, None]
    size = cells.shape[1]
    lines = ["# vtk DataFile Version 3.0", path.stem, "ASCII", "DATASET UNSTRUCTURED_GRID",
             f"POINTS {len(points)} float", *(f"{x:.6g} {y:.6g} {z:.6g}" for x, y, z in points),
             f"CELLS {len(cells)} {cells.size + len(cells)}", *(" ".join(map(str, (size, *c))) for c in cells),
             f"CELL_TYPES {len(cells)}", *(["10" if size == 4 else "1"] * len(cells)), f"POINT_DATA {len(points)}"]
    for name, values in scalars.items():
        lines += [f"SCALARS {name} float 1", "LOOKUP_TABLE default", *(f"{v:.6g}" for v in values)]
    path.write_text("\n".join(lines) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int)
    ap.add_argument("--backend", choices=["proxy", "isaac"], default="proxy")
    args = ap.parse_args()
    results = Path("results/isaac" if args.backend == "isaac" else "results")
    out = results / "keyframes"
    cfg = Config()
    seed = pick_seed(results / "trials.csv") if args.seed is None else args.seed
    scenarios, twin = make_scenarios(cfg, "combined", [seed]), DriftMarginTwin(cfg)
    router = CommitmentAware(cfg, twin)  # used only for its withdrawal plan
    backend = make_backend(args.backend, cfg, 1)
    out.mkdir(parents=True, exist_ok=True)
    saved = set()

    def save(name, env, planner):
        if name in saved:
            return
        saved.add(name)
        arm, obs = env.arms[0], env._observations()[0]
        drift, margin = twin.estimate(obs.times, obs.clearance, *router.plan(arm.insertion, arm.insertion, cfg.latency))
        rest, pos = env.rest[0], env.pos[0]
        write_vtk(out / f"{name}.vtk", pos, env.backend.tets, {
            "displacement_m": np.linalg.norm(pos - rest, axis=1),
            "shaft_penetration_m": np.maximum(cfg.shaft_radius - pos[:, 1], 0) * (pos[:, 0] <= arm.insertion)})
        (out / f"{name}.json").write_text(json.dumps({
            "seed": seed, "planner": planner, "t_s": round(env.t, 2), "shaft_pivot_m": [0, 0, 0],
            "shaft_tip_m": [round(float(v), 5) for v in arm.tip], "shaft_radius_m": cfg.shaft_radius,
            "contact_force_N": round(float(env.force[0]), 4), "force_limit_N": cfg.force_limit,
            "irreversible_event": bool(env.event[0]), "drift_bound_m": round(drift, 5),
            "margin_to_irreversible_N": round(margin, 4)}, indent=2))

    def on_ours(env, planners):
        arm = env.arms[0]
        if abs(arm.yaw) < 1e-9 and not arm.outside:
            save("1_commitment_boundary", env, "commitment_aware")  # first step past the mouth
            if arm.insertion >= cfg.mouth + 0.010:
                save("2_entry", env, "commitment_aware")
            if planners[0].retracting:
                save("3_retract_corridor", env, "commitment_aware")

    def on_greedy(env, planners):
        if env.event[0]:
            save("4_failure_case", env, "greedy")

    run_batch(cfg, backend, "commitment_aware", scenarios, twin, on_ours)
    run_batch(cfg, backend, "greedy", scenarios, twin, on_greedy)
    backend.close()
    print(f"seed {seed}: wrote {', '.join(sorted(saved))} to {out}")


if __name__ == "__main__":
    main()
