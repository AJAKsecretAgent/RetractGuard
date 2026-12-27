"""Regenerate every image in the README. Usage: python -m docs.make_figures (needs matplotlib and pillow)

The animation is simulated live with the FEM proxy; the charts read the CSV files in results/.
"""
import csv
import io
import logging
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from PIL import Image

from config import Config
from eval.export_keyframes import pick_seed
from eval.run_sweeps import make_backend, make_scenarios, run_batch
from twin import DriftMarginTwin

OUT = Path("docs/images")
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
BLUE, ORANGE, AQUA, GRAY = "#257de0", "#f47230", "#00b894", "#8a8a8a"
GOOD, CRITICAL = "#0a8a1c", "#dc3c3d"
TISSUE = LinearSegmentedColormap.from_list("tissue", ["#cce3fd", "#519ced", "#0e3d7e"])
MM = 1e3
CFG = Config()
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)  # fallback-font notices

plt.rcParams.update({
    "font.family": ["Segoe UI", "Arial", "DejaVu Sans"], "font.size": 11, "text.color": INK,
    "axes.edgecolor": "#bbbbbb", "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
    "axes.axisbelow": True, "axes.titlelocation": "left", "axes.titleweight": "semibold"})


def record(planner, scenario):
    """Run one trial and keep what is needed to draw it."""
    frames, backend = [], make_backend("proxy", CFG, 1)

    def on_step(env, planners):
        arm = env.arms[0]
        frames.append(dict(t=env.t, pos=env.pos[0].copy(), rest=env.rest[0], yaw=arm.yaw, ins=arm.insertion,
                           force=env.force[0], event=bool(env.event[0]), done=bool(env.done[0]),
                           working=0 < env.dwelled[0] < CFG.dwell, worked=bool(env._work_done(0)),
                           retracting=planners[0].retracting))

    run_batch(CFG, backend, planner, [scenario], DriftMarginTwin(CFG), on_step)
    tets, z = backend.tets, frames[0]["rest"][:, 2]
    top = [[n for n in tet if z[n] > z.max() - 1e-9] for tet in tets]
    return frames, np.array([t for t in top if len(t) == 3])


def draw_shaft(ax, yaw, insertion, color="#4a4a4a", alpha=1.0):
    d, n = np.array([np.cos(yaw), np.sin(yaw)]), np.array([-np.sin(yaw), np.cos(yaw)])
    r, tip = CFG.shaft_radius * MM, insertion * MM
    ax.fill(*np.array([-6 * d + r * n, (tip - r) * d + r * n, tip * d, (tip - r) * d - r * n, -6 * d - r * n]).T,
            color=color, alpha=alpha, zorder=3, lw=0)
    ax.plot(0, 0, "o", ms=6, mfc="white", mec=INK, mew=1.5, zorder=5)


def draw_targets(ax):
    for yaw, depth in ((0, CFG.direct_goal), (CFG.detour_yaw, CFG.detour_goal)):
        ax.plot(depth * MM * np.cos(yaw), depth * MM * np.sin(yaw), "o", ms=15, mfc="none", mec=GOOD, mew=2, zorder=4)


def scene_axes(ax):
    ax.set(xlim=(-10, 116), ylim=(-58, 27), aspect="equal")
    ax.axis("off")


def status(f, planner):
    if f["event"]:
        return "✖ Force limit breached", CRITICAL
    if f["done"]:
        return "✔ Task done, safely out", GOOD
    if f["worked"]:
        return "Task done, withdrawing", INK
    if f["working"]:
        return "Working at the target", INK
    if abs(f["yaw"]) > 1e-9:
        return "Taking the clear route", INK
    if f["retracting"]:
        return "Exit at risk: backing out", BLUE
    return "Going in", INK


def animation(seed):
    scenario = make_scenarios(CFG, "combined", [seed])[0]
    runs = [("Shortest path (greedy)", *record("greedy", scenario)),
            ("RetractGuard", *record("commitment_aware", scenario))]
    end = max(r[1][-1]["t"] for r in runs)
    ticks = list(np.arange(0, end, 0.5)) + [end] * 24  # hold the last frame
    images = []
    fig, axes = plt.subplots(2, 2, figsize=(10, 5.3), dpi=88, height_ratios=[3.1, 1])
    for t in ticks:
        for col, (title, frames, tris) in enumerate(runs):
            k = min(int(np.searchsorted([f["t"] for f in frames], t - 1e-6)), len(frames) - 1)
            f, ax, strip = frames[k], axes[0, col], axes[1, col]
            ax.clear(), strip.clear()
            scene_axes(ax)
            moved = np.linalg.norm(f["pos"] - f["rest"], axis=1) * MM
            ax.tripcolor(f["pos"][:, 0] * MM, f["pos"][:, 1] * MM, tris, moved, cmap=TISSUE, vmin=0, vmax=12,
                         shading="gouraud", zorder=2)
            ax.triplot(f["pos"][:, 0] * MM, f["pos"][:, 1] * MM, tris, color="white", lw=0.4, zorder=2)
            draw_targets(ax)
            draw_shaft(ax, f["yaw"], f["ins"], CRITICAL if f["event"] else "#4a4a4a")
            ax.set_title(title, fontsize=14, pad=4)
            text, color = status(f, title)
            ax.text(-10, -50, text, fontsize=13, weight="semibold", color=color)
            ax.text(50, 24, "soft tissue", ha="center", color=MUTED, fontsize=10)
            past = frames[:k + 1]
            strip.plot([p["t"] for p in past], [p["force"] for p in past], color=INK, lw=2)
            strip.axhline(CFG.force_limit, color=CRITICAL, lw=1.2, ls="--")
            strip.text(end, CFG.force_limit + 0.012, "limit", color=MUTED, ha="right", fontsize=9)
            strip.set(xlim=(0, end), ylim=(0, 0.38), yticks=[0, 0.3], xlabel="time (s)")
            strip.set_ylabel("force (N)")
        if not images:
            fig.tight_layout()
        buf = io.BytesIO()
        fig.savefig(buf, format="png", facecolor="white")
        images.append(Image.open(buf).convert("RGB"))
    plt.close(fig)
    palette = images[len(images) // 2].quantize(128)
    images = [im.quantize(palette=palette, dither=Image.Dither.NONE) for im in images]
    images[0].save(OUT / "demo.gif", save_all=True, append_images=images[1:], duration=80, loop=0, optimize=True)
    return runs


def setup_figure(runs):
    """Static scene: the two routes and why the short one can trap the shaft."""
    frames, tris = runs[0][1], runs[0][2]
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.9), dpi=150)
    for ax, f, title in ((axes[0], frames[0], "Two ways to reach the target"),
                         (axes[1], frames[-1], "The trap: tissue closes behind the tip")):
        scene_axes(ax)
        ax.set_title(title, fontsize=13)
        moved = np.linalg.norm(f["pos"] - f["rest"], axis=1) * MM
        ax.tripcolor(f["pos"][:, 0] * MM, f["pos"][:, 1] * MM, tris, moved, cmap=TISSUE, vmin=0, vmax=12,
                     shading="gouraud", zorder=2)
        ax.triplot(f["pos"][:, 0] * MM, f["pos"][:, 1] * MM, tris, color="white", lw=0.5, zorder=2)
        ax.text(50, 24, "soft tissue", ha="center", color=MUTED, fontsize=10)
        draw_targets(ax)
    ax = axes[0]
    arrow = dict(arrowstyle="-|>", lw=2, color=ORANGE, shrinkA=0, shrinkB=9)
    ax.annotate("", (80, 0), (22, 0), arrowprops=arrow, zorder=6)
    tip = CFG.detour_goal * MM * np.array([np.cos(CFG.detour_yaw), np.sin(CFG.detour_yaw)])
    ax.annotate("", tip, tip * 0.2, arrowprops=dict(arrow, color=BLUE))
    draw_shaft(ax, 0, CFG.mouth)
    ax.text(48, -8, "short route", ha="center", fontsize=10.5)
    ax.text(36, -33, "clear detour (+57.5%)", ha="center", fontsize=10.5)
    ax.text(0, 8, "fixed pivot", ha="center", color=MUTED, fontsize=10)
    draw_shaft(axes[1], 0, frames[-1]["ins"])
    axes[1].annotate("tissue presses on the shaft,\npast the force limit", (50, -4), (50, -36), ha="center",
                     fontsize=10.5, arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.2))
    fig.tight_layout()
    fig.savefig(OUT / "setup.png", facecolor="white")
    plt.close(fig)


def frontier_figure(rates, name):
    rows = [{k: v if k in ("method", "beaten_by") else float(v) for k, v in r.items()}
            for r in csv.DictReader(open("results/frontier.csv", encoding="utf-8"))]
    fig, axes = plt.subplots(1, len(rates), figsize=(3 + 3.5 * len(rates), 4.4), dpi=150, squeeze=False)
    axes = axes[0]
    for ax, rate in zip(axes, rates):
        block = {r["method"]: (r["path_cost"] * 100, r["violation_rate"] * 100) for r in rows if r["drift_rate"] == rate}
        padding = [v for k, v in block.items() if k.startswith("padding")] + [block["always_detour"]]
        barrier = [v for k, v in block.items() if k.startswith("barrier")]
        for pts, color, label in ((padding, ORANGE, "Fixed padding (tuned)"), (barrier, AQUA, "Force barrier (tuned)")):
            ax.plot(*zip(*sorted(pts)), "-o", color=color, lw=2, ms=8, mec="white", mew=1.5, label=label)
        ax.plot(*block["greedy"], "s", color=GRAY, ms=8, mec="white", mew=1.5, label="Shortest path")
        ax.plot(*block["commitment_aware"], "D", color=BLUE, ms=12, mec="white", mew=2, label="RetractGuard", zorder=5)
        top = block["greedy"][1]
        ax.annotate("RetractGuard", block["commitment_aware"], (0, 13), textcoords="offset points", ha="center", weight="semibold")
        ax.annotate("always\ndetour", block["always_detour"], (8, 0), textcoords="offset points", color=MUTED, fontsize=10)
        ax.set(xlabel="extra path (% of the direct route)", ylim=(-top * 0.03, top * 1.1), xlim=(-17, 72),
               title=f"Drift in {rate:.0%} of procedures")
        ax.set_ylabel("procedures breaching the limit (%)")
    axes[0].legend(frameon=False, loc="upper right", fontsize=10)
    fig.text(0.995, 0.01, "Lower left is better. " + "Vertical scales differ. " * (len(rates) > 1) + "FEM model, 400 trials per condition.", ha="right",
             color=MUTED, fontsize=9)
    fig.tight_layout(rect=(0, 0.035, 1, 1))
    fig.savefig(OUT / name, facecolor="white")
    plt.close(fig)


def violations_figure():
    rows = [r for r in csv.DictReader(open("results/isaac/summary.csv", encoding="utf-8")) if r["condition"] == "combined"]
    names = {"greedy": "Shortest path", "myopic_barrier": "Force barrier (0.15 N)",
             "static_inflation": "Fixed padding (2.5 mm)", "commitment_aware": "RetractGuard"}
    rows = [next(r for r in rows if r["planner"] == n) for n in list(names)[::-1]]
    rate, lo, hi = (np.array([float(r[k]) * 100 for r in rows])
                    for k in ("violation_rate", "violation_ci_low", "violation_ci_high"))
    fig, ax = plt.subplots(figsize=(8, 2.7), dpi=150)
    ax.barh([names[r["planner"]] for r in rows], rate, height=0.5,
            color=[BLUE if r["planner"] == "commitment_aware" else "#c4c4c4" for r in rows])
    ax.errorbar(rate, range(4), xerr=[rate - lo, hi - rate], fmt="none", ecolor=INK, elinewidth=1.2, capsize=3)
    for i, (r, h) in enumerate(zip(rate, hi)):
        ax.text(h + 0.6, i, f"{r:.1f}%", va="center", weight="semibold")
    ax.grid(False, axis="y")
    ax.tick_params(axis="y", length=0, labelcolor=INK)
    ax.set(xlim=(0, 34), xlabel="trials breaching the force limit (%), with 95% interval")
    fig.tight_layout()
    fig.savefig(OUT / "violations.png", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    seed = pick_seed("results/trials.csv")
    setup_figure(animation(seed))
    frontier_figure([0.1], "frontier.png")
    frontier_figure([0.1, 1.0], "frontier_by_drift_rate.png")
    violations_figure()
    print(f"seed {seed}:", *(f"{p.name} {p.stat().st_size // 1024} KB" for p in sorted(OUT.iterdir())))
