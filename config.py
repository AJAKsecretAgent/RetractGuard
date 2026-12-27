"""Every tunable in the project. SI units (m, s, N, Pa) throughout."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    # --- Fixed manipulator (straight-shaft RCM; pivot at the origin) ---
    shaft_radius: float = 0.004
    insertion_speed: float = 0.005
    yaw_speed: float = 0.35            # rad/s; yaw is interlocked while the shaft is inserted
    mouth: float = 0.020               # insertion depth of the channel mouth = commitment boundary
    direct_goal: float = 0.080         # insertion depth of the target through the tissue channel
    detour_yaw: float = -0.45          # rad; alternative approach, clear of the tissue
    detour_goal: float = 0.110

    # --- Tissue slab: x along the channel, inner face at y = shaft_radius + clearance ---
    slab_size: tuple = (0.060, 0.015, 0.015)
    slab_cells: tuple = (12, 3, 3)     # oracle mesh
    twin_cells: tuple = (6, 2, 2)      # the twin's own, coarser mesh
    youngs_nominal: float = 5.0e3
    poisson: float = 0.4
    drive_halfwidth: float = 0.010     # half-length of the outer-face patch that injects drift
    n_stations: int = 13               # observation points along the channel

    # --- The one irreversible event: total shaft-tissue contact force above this limit ---
    force_limit: float = 0.30

    # --- Mission (identical for all planners) ---
    dt: float = 0.1
    warmup: float = 2.0                # observe-only time before the mission clock starts
    dwell: float = 5.0                 # working time at the target
    abort_time: float = 90.0           # everyone is told to withdraw after this
    max_time: float = 120.0
    obs_noise: float = 1.0e-4          # std of each clearance reading
    window: int = 20                   # samples of clearance history given to planners

    # --- Router: commitment-aware rule ---
    margin_min: float = 0.10           # N; required margin_to_irreversible
    drift_max: float = 0.004           # m; largest acceptable drift_bound
    latency: float = 0.5               # s; reaction time added to each horizon
    max_delay: float = 5.0             # s; total waiting budget at the boundary, then detour

    # --- Twin ---
    twin_window: int = 10              # most recent samples used to fit the drift rate
    drift_inflation: float = 1.0
    stiffness_safety: float = 1.3

    # --- Frozen baselines ---
    static_pad: float = 0.0025         # static_inflation: clearance required to choose the channel
    barrier_force: float = 0.15        # myopic_barrier: back off above this measured force

    # --- Scenario ranges (uniform) ---
    clearance_range: tuple = (0.002, 0.004)
    drift_amp_range: tuple = (0.0, 0.012)
    onset_range: tuple = (0.0, 20.0)
    ramp_range: tuple = (5.0, 30.0)
    stiffness_range: tuple = (0.6, 1.8)       # multiplies youngs_nominal
    anchor_shift_range: tuple = (-0.010, 0.010)
    anchor_release_range: tuple = (0.0, 0.7)  # share of the far-end anchor that lets go
