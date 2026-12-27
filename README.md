# RetractGuard

**Surgical tool routing that knows when to back out.**

Soft tissue moves. A path that was open on the way in can close around an instrument and make it
unsafe to withdraw. RetractGuard keeps asking one question while the tool advances: *if I left now,
could I still get out without exceeding the force limit?* When the answer becomes no, it retreats
and takes another route.

![Side by side: the shortest-path planner is trapped as tissue closes, while RetractGuard backs out and takes the clear route](docs/images/demo.gif)

*The same simulated tissue for both planners. This example was picked to show the difference;
RetractGuard also fails sometimes, as the results below show.*

> Research prototype, tested only in simulation. The tissue values and force limit are placeholders,
> not calibrated to real anatomy. Not for clinical use.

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

Drift in every trial, with stiffness and anchoring both perturbed. Simulated in NVIDIA Isaac Lab
with 400 paired trials per planner:

![Bar chart of force-limit breaches: shortest path 25.0%, force barrier 17.2%, fixed padding 15.2%, RetractGuard 2.2%](docs/images/violations.png)

When the tissue does not move, RetractGuard matched the shortest path's time in all 400 trials.

**Tuning the baselines gives a fuller picture.** Each line below sweeps one baseline's setting:

![Breach rate against extra path length at 10% and 100% drift rates](docs/images/frontier.png)

- **Drift is occasional (left):** RetractGuard breaches in 0.30% of procedures for 5.5% extra path.
  Padding needs about 43-52% extra path to reach similar safety.
- **Drift is constant (right):** simply padding heavily, or always taking the detour, is better.

At every drift rate tested up to 75%, no baseline setting was both as safe and as cheap.

### What did not work

The project began with a different idea: check that the exit will stay open *before* entering.
An ablation showed that this entry check changed nothing here, because drift was never visible
beforehand. All of the benefit comes from knowing when to back out.

Other limits to know about: the tissue pushes on the shaft but not the reverse, drift is a smooth
ramp, about 40% of the router's detours were unnecessary, and no MPC or backup-barrier baseline has
been tested. See [docs/results.md](docs/results.md) for the full analysis.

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

## Left out on purpose

- **Two-way shaft-tissue contact.** Needs solver coupling in Isaac Lab and affects every planner.
- **A robot-arm model.** The arm is fixed, so its joints would not change the comparison.
- **More routes or a sampling planner.** Two routes are enough to expose the commitment decision.
- **A learned or probabilistic twin.** The rule needs only two scalars.

## License

[MIT](LICENSE)
