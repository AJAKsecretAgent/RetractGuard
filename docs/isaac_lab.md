# Isaac Lab

## Install

About 4.5 GB. Tested on Windows 11 with an RTX 4070 SUPER; needs NVIDIA driver 595.97 or newer.

```
pip install uv
uv venv --python 3.12 .venv
uv pip install --python .venv "isaaclab[tetrahedralization]==3.1.0" pytest --index https://pypi.nvidia.com --torch-backend cu130 --index-strategy unsafe-best-match --prerelease allow
```

Then activate `.venv` and run `python -m pytest -q`; the Isaac Lab test should no longer be skipped.

## Settings

Set at the top of `envs/isaac_backend.py`:

| Flag | Here | Isaac Lab default | Notes |
|---|---|---|---|
| `edge_refinement` | 13 | 4.0 | About 5 mm edges, 171-181 nodes |
| `particle_radius` | 1 mm | 8 mm | The default is over half the slab's 15 mm thickness |
| `num_substeps` | 2 | 1 | |
| VBD `iterations` | 10 | 10 | |
| `k_damp` | 0 | 0 | |
| `density` | 1000 | 1.0 | Close to water; gravity is off |
| physics `dt` | 0.02 s | set per scene | 5 physics steps per control step |

**Refinement check.** For a 6 mm push with perturbed anchors, a mesh with five times the nodes,
twice the substeps, four times the iterations and a halved time step each moved the wall by about
0.5 mm or less, similar to the spread between repeated meshes. The proxy also agrees with
Isaac Lab to about 0.5 mm. `particle_radius`, `k_damp` and `density` were not varied.

**Repeatability.** The automatic mesher gives a slightly different mesh each run, so Isaac results
are not bit-identical: two full sweeps differed by up to 1 percentage point in the violation
rates compared. Proxy results repeat exactly. Within a condition, all planners see the same
simulated tissue (`envs/replay.py`), so comparisons are always paired.

**Scope.** Isaac Lab simulates the tissue. The arm and the contact force are computed the same way
for both backends, so the arm is not an Isaac articulation. Every slab is simulated at nominal
stiffness; the perturbed stiffness enters through the force. Isaac keyframes are point clouds.
