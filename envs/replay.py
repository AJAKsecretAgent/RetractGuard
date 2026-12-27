"""Simulate the tissue once per condition and replay it to every planner.

Valid because the shaft does not push back on the tissue, so its motion is planner-independent.
Also makes the comparison exactly paired, even though GPU meshing and solving vary between runs.
"""
from types import SimpleNamespace

import numpy as np
import torch


class ReplayBackend:
    def __init__(self, backend):
        self.backend, self._origins = backend, None

    def reset(self, origins):
        if self._origins is None or not np.array_equal(origins, self._origins):
            self._live, self._origins, self._frames = self.backend.reset(origins), origins, []
            self._start = self._live.data.nodal_pos_w.torch
        self.tets, self._next = self.backend.tets, 0
        self.data = SimpleNamespace(default_nodal_state_w=self._live.data.default_nodal_state_w,
                                    nodal_pos_w=SimpleNamespace(torch=self._start))
        return self

    def write_nodal_kinematic_target_to_sim_index(self, targets):
        self._targets = targets

    def step(self):
        key = hash(self._targets.numpy().tobytes())
        if self._next == len(self._frames):  # past the recording: advance the real simulation
            self._live.write_nodal_kinematic_target_to_sim_index(self._targets)
            self.backend.step()
            self._frames.append((key, self._live.data.nodal_pos_w.torch.cpu().clone()))
        recorded_key, pos = self._frames[self._next]
        if key != recorded_key:
            raise RuntimeError("tissue targets differ from the recording; replay is not valid")
        self.data.nodal_pos_w.torch = pos
        self._next += 1

    def close(self):
        self.backend.close()
