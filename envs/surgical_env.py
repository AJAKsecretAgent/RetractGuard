"""Batched environment: N scenarios, one fixed arm each, one irreversible event."""
from dataclasses import dataclass

import numpy as np
import torch

from envs.manipulator import RCMArm
from envs.tissue import boundary_targets, contact_force, face_clearance


@dataclass(frozen=True)
class Scenario:
    """Hidden ground truth; planners never see this object."""
    seed: int
    clearance: float
    drift_amp: float
    onset: float
    ramp: float
    stiffness: float = 1.0
    anchor_shift: float = 0.0
    anchor_release: float = 0.0

    def drive(self, t):
        return self.drift_amp * float(np.clip((t - self.onset) / self.ramp, 0, 1))


@dataclass(frozen=True)
class Observation:
    t: float
    insertion: float
    yaw: float
    outside: bool
    work_done: bool
    force: float             # measured contact force
    times: np.ndarray        # (K,)
    clearance: np.ndarray    # (K, stations), noisy


class SurgicalEnv:
    def __init__(self, cfg, backend):
        self.cfg, self.backend = cfg, backend

    def reset(self, scenarios):
        c, n = self.cfg, len(scenarios)
        self.scenarios = scenarios
        self.origins = np.array([[c.mouth, c.shaft_radius + s.clearance, -c.slab_size[2] / 2] for s in scenarios])
        self.tissue = self.backend.reset(self.origins)
        self.rest = self.tissue.data.default_nodal_state_w.torch[..., :3].cpu().numpy()
        bcs = [boundary_targets(self.rest[i], self.origins[i], c, s.anchor_shift, s.anchor_release)
               for i, s in enumerate(scenarios)]
        self._targets, self._drive = torch.stack([b[0] for b in bcs]), torch.stack([b[1] for b in bcs])
        self.arms = [RCMArm(c) for _ in scenarios]
        self._rng = [np.random.default_rng([s.seed, 1]) for s in scenarios]  # sensor noise
        self.path, self.dwelled, self.end_time = np.zeros(n), np.zeros(n), np.full(n, np.nan)
        self.force, self.peak_force = np.zeros(n), np.zeros(n)
        self.event, self.entered, self.done = (np.zeros(n, bool) for _ in range(3))
        self._history = [[] for _ in scenarios]
        self._tick = -round(c.warmup / c.dt)
        while True:
            self._observe_tissue()
            if self._tick == 0:
                return self._observations()
            self._tick += 1

    @property
    def t(self):
        return self._tick * self.cfg.dt

    def _observe_tissue(self):
        c = self.cfg
        targets = self._targets.clone()
        amp = torch.tensor([s.drive(self.t) for s in self.scenarios], dtype=targets.dtype)
        targets[..., 1] -= amp[:, None] * self._drive
        self.tissue.write_nodal_kinematic_target_to_sim_index(targets)
        self.backend.step()
        self.pos = self.tissue.data.nodal_pos_w.torch.cpu().numpy()
        self.clearance = np.array([face_clearance(self.rest[i], self.pos[i], self.origins[i], c)
                                   for i in range(len(self.scenarios))])
        for i, h in enumerate(self._history):
            h.append((self.t, self.clearance[i] + self._rng[i].normal(0, c.obs_noise, c.n_stations)))
            del h[:-c.window]

    def _work_done(self, i):
        return self.dwelled[i] >= self.cfg.dwell - 1e-9

    def _observations(self):
        return [Observation(self.t, a.insertion, a.yaw, a.outside, bool(self._work_done(i)), self.force[i],
                            np.array([t for t, _ in self._history[i]]), np.array([o for _, o in self._history[i]]))
                for i, a in enumerate(self.arms)]

    def step(self, commands):
        """commands: one (yaw_target, insertion_target) per scenario."""
        c = self.cfg
        self._tick += 1
        self._observe_tissue()
        for i, (arm, s) in enumerate(zip(self.arms, self.scenarios)):
            if self.done[i]:
                continue
            moved = arm.step(*commands[i])
            self.path[i] += moved
            direct = abs(arm.yaw) < 1e-9
            self.entered[i] |= direct and not arm.outside
            goal = c.direct_goal if direct else c.detour_goal
            at_goal = arm.insertion >= goal - 1e-9 and moved < 1e-12
            if not self._work_done(i):
                self.dwelled[i] = self.dwelled[i] + c.dt if at_goal else 0.0
            self.force[i] = contact_force(self.clearance[i], arm.insertion, s.stiffness * c.youngs_nominal, c) \
                if direct else 0.0
            self.peak_force[i] = max(self.peak_force[i], self.force[i])
            self.event[i] = self.force[i] > c.force_limit  # the single irreversible event
            finished = arm.outside and (self._work_done(i) or self.t >= c.abort_time)
            if self.event[i] or finished or self.t >= c.max_time:
                self.done[i], self.end_time[i] = True, self.t
        return self._observations()
