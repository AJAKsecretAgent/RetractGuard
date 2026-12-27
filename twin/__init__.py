"""Secondary soft-tissue twin. Its only public output is (drift_bound, margin_to_irreversible)."""
import numpy as np

from envs.proxy_tissue import ProxyDeformableObject
from envs.tissue import boundary_targets, contact_force, face_clearance, stations


class DriftMarginTwin:
    def __init__(self, cfg):
        """Precompute how the channel wall moves per unit drift, on a nominal coarse model."""
        self._cfg = cfg
        origin = np.array([cfg.mouth, cfg.shaft_radius, 0.0])
        model = ProxyDeformableObject(cfg.slab_size, cfg.twin_cells, cfg.poisson, origin[None])
        rest = model.data.default_nodal_state_w.torch[0, :, :3].numpy()
        targets, drive = boundary_targets(rest, origin, cfg)
        unit = 1e-3
        targets[:, 1] -= unit * drive
        model.write_nodal_kinematic_target_to_sim_index(targets[None])
        model.update(0.0)
        self._mode = -face_clearance(rest, model.data.nodal_pos_w.torch[0].numpy(), origin, cfg) / unit

    def estimate(self, times, clearance, ahead, insertion):
        """Bounds while the shaft follows a planned motion: depth insertion[k] at ahead[k] seconds.

        drift_bound: largest predicted inward wall displacement beside the inserted shaft [m].
        margin_to_irreversible: force limit minus the largest predicted contact force [N].
        """
        c, mode = self._cfg, self._mode
        times, clearance = times[-c.twin_window:], clearance[-c.twin_window:]
        amplitude = -clearance @ mode / (mode @ mode)
        rate = np.polyfit(times - times[-1], amplitude, 1)[0]
        now = clearance.mean(0) - rate * (times[-1] - times.mean()) * mode
        drift = max(rate, 0.0) * c.drift_inflation * ahead[:, None] * mode
        force = contact_force(now - drift, insertion, c.stiffness_safety * c.youngs_nominal, c)
        covered = stations(c) <= insertion[:, None] + 1e-9
        return abs(float((drift * covered).max())), float(c.force_limit - force.max())
