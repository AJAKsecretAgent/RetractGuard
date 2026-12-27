"""The one fixed manipulator: a straight shaft through a remote centre of motion."""
import numpy as np


class RCMArm:
    def __init__(self, cfg):
        self.cfg, self.yaw, self.insertion = cfg, 0.0, cfg.mouth

    @property
    def outside(self):
        return self.insertion <= self.cfg.mouth + 1e-9

    @property
    def tip(self):
        return self.insertion * np.array([np.cos(self.yaw), np.sin(self.yaw), 0.0])

    def step(self, yaw_target, insertion_target):
        """Rate-limited move; returns tip path length. Yaw only moves while withdrawn."""
        c = self.cfg
        if abs(yaw_target - self.yaw) > 1e-9:
            if self.outside:
                d = np.clip(yaw_target - self.yaw, -c.yaw_speed * c.dt, c.yaw_speed * c.dt)
                self.yaw += d
                return abs(d) * self.insertion
            insertion_target = c.mouth  # must withdraw before re-orienting
        step = c.insertion_speed * c.dt
        d = np.clip(max(insertion_target, c.mouth) - self.insertion, -step, step)
        self.insertion += d
        return abs(d)
