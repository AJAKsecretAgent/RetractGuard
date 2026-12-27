# RetractGuard

**Surgical tool routing that knows when to back out.**

Soft tissue moves. A path that was open on the way in can close around an instrument and make it
unsafe to withdraw. RetractGuard keeps asking one question while the tool advances: *if I left now,
could I still get out without exceeding the force limit?* When the answer becomes no, it retreats
and takes another route.

![Side by side: the shortest-path planner is trapped as tissue closes, while RetractGuard backs out and takes the clear route](docs/images/demo.gif)

*Same simulated tissue, two planners. Example run.*

- **11x fewer force-limit breaches** than shortest-path routing in NVIDIA Isaac Lab (2.2% vs 25.0%)
- **No added time** when the tissue stays still, across 400 control trials
- **About one eighth of the extra path** of fixed safety padding at similar safety, when tissue
  drift is occasional
- **GPU soft-body simulation** in Isaac Lab, cross-checked against a finite-element model written
  from scratch
- **Careful evaluation:** paired trials, held-out seeds, tuned baselines and an ablation study

## The problem

![Left: a short route beside soft tissue and a longer clear detour. Right: the tissue has closed onto the shaft](docs/images/setup.png)

A straight instrument turns about a fixed pivot. The short route to the target runs beside soft
tissue that may start to close at any time. The shaft fills the path behind its tip, so closing
tissue blocks the way out. The detour is always clear, but the full trip is 57.5% longer.

## How it works

```mermaid
flowchart LR
    A[Tissue positions<br/>seen by sensors] --> B[Soft-tissue twin]
    B -->|drift bound| C{Can I still<br/>get out?}
    B -->|margin to<br/>force limit| C
    C -->|yes| D[Keep going]
    C -->|no| E[Back out and<br/>take the detour]
    D --> A
```

- **The twin** estimates how fast the tissue is closing and predicts the force on the shaft as it
  withdraws. It returns just two numbers.
- **The rule** compares those numbers with two thresholds. That is the whole decision.
- **The test is blind.** The twin uses its own coarser tissue model and never sees the true
  stiffness, anchoring or drift.

## Results

**Isaac Lab, 400 paired trials per planner.** The tissue drifts in every trial, with stiffness and
anchoring perturbed. Baselines use their default settings.

![Bar chart of force-limit breaches: shortest path 25.0%, force barrier 17.2%, fixed padding 15.2%, RetractGuard 2.2%](docs/images/violations.png)

**Against tuned baselines.** Each line sweeps one baseline's setting, with drift in 10% of
procedures. RetractGuard breaches in 0.30% of them for 5.5% extra path; padding needs about 43% to
get close (0.40%).

![Breach rate against extra path length with drift in 10% of procedures](docs/images/frontier.png)

An ablation traced the benefit to continuous exit monitoring during insertion. Full tables, other
drift rates, the ablation and limitations are in [docs/results.md](docs/results.md).

## Quick start

The built-in tissue model needs no GPU and no Isaac Lab:

```
pip install -r requirements.txt
python -m pytest -q                  # tests, under a minute
python -m eval.run_sweeps            # all planners, a few minutes -> results/
python -m eval.frontier              # tuned baselines and ablation -> results/
python -m eval.export_keyframes      # 3D snapshots for ParaView -> results/keyframes/
python -m docs.make_figures          # every image on this page
```

To use Isaac Lab, follow [docs/isaac_lab.md](docs/isaac_lab.md), then add `--backend isaac` to
`run_sweeps` or `export_keyframes`.

## Repository

| Path | Contents |
|---|---|
| `router/` | RetractGuard (`commitment_aware` in the code) and the three baselines |
| `twin/` | The tissue estimator that returns two numbers |
| `envs/` | The instrument, the force limit, and the FEM and Isaac Lab tissue models |
| `eval/` | Sweeps, tuned-baseline comparison and keyframe export |
| `config.py` | Every setting in one place |
| `results/` | Tables, raw trials and keyframes; `v1/` holds the first version's results |
| `docs/` | Detailed results, Isaac Lab guide, original proposal and figure script |

## License

[MIT](LICENSE). Simulation research; not for clinical use.
