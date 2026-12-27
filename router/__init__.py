"""Four planners. They share everything except choose_route() and keep_going()."""
import numpy as np

from twin import DriftMarginTwin

DIRECT, DETOUR, WAIT = "direct", "detour", "wait"


class Planner:
    def __init__(self, cfg, twin=None):
        self.cfg, self.twin, self.retracting = cfg, twin, False

    def act(self, obs):
        """Shared mission logic; returns (yaw_target, insertion_target)."""
        c = self.cfg
        finish = obs.work_done or obs.t >= c.abort_time
        if obs.outside:
            self.retracting = False
            if finish:
                return obs.yaw, c.mouth
            route = self.choose_route(obs)
            if route == WAIT:
                return obs.yaw, c.mouth
            return (0.0, c.direct_goal) if route == DIRECT else (c.detour_yaw, c.detour_goal)
        if abs(obs.yaw) > 1e-9:  # the detour never touches tissue
            return obs.yaw, c.mouth if finish else c.detour_goal
        if finish or not self.keep_going(obs):
            return obs.yaw, c.mouth
        return obs.yaw, c.direct_goal

    def channel_open(self, obs, pad):
        """Shortest-path test on the geometry seen now, with obstacles padded by `pad`."""
        return obs.clearance.mean(0).min() > pad

    def choose_route(self, obs):
        return DIRECT if self.channel_open(obs, 0.0) else DETOUR

    def keep_going(self, obs):
        return True


class Greedy(Planner):
    """Shortest currently collision-free path; ignores commitment."""


class StaticInflation(Planner):
    """Shortest path with fixed obstacle padding; no retract check."""

    def choose_route(self, obs):
        return DIRECT if self.channel_open(obs, self.cfg.static_pad) else DETOUR


class MyopicBarrier(Planner):
    """Shortest path that backs off while the measured force is too high; no horizon."""

    def keep_going(self, obs):
        return obs.force <= self.cfg.barrier_force


class CommitmentAware(Planner):
    """Advance only while a safe retraction is predicted to stay open."""

    def __init__(self, cfg, twin=None):
        super().__init__(cfg, twin or DriftMarginTwin(cfg))
        self.delay_left, self.entered = cfg.max_delay, False

    def plan(self, start, turn, dwell):
        """Depth over time: move from `start` to `turn`, stay for `dwell`, then withdraw fully."""
        c = self.cfg
        t_turn = (turn - start) / c.insertion_speed
        t_leave = t_turn + dwell
        ahead = np.linspace(0.0, t_leave + (turn - c.mouth) / c.insertion_speed, 40)
        depth = np.interp(ahead, [0.0, t_turn, t_leave, ahead[-1]], [start, turn, turn, c.mouth])
        return ahead, depth

    def feasible(self, obs, plan):
        """THE routing rule."""
        drift_bound, margin = self.twin.estimate(obs.times, obs.clearance, *plan)
        return margin >= self.cfg.margin_min and drift_bound <= self.cfg.drift_max

    def choose_route(self, obs):
        """At the commitment boundary the rule covers the whole trip: in, work, and back out."""
        c = self.cfg
        if self.entered:  # already had to retreat once
            return DETOUR
        if self.feasible(obs, self.plan(obs.insertion, c.direct_goal, c.dwell)):
            self.entered = True
            return DIRECT
        self.delay_left -= c.dt
        return WAIT if self.delay_left >= 0 else DETOUR

    def keep_going(self, obs):
        """Inside, the rule covers withdrawing from here. A retreat is never reversed."""
        self.retracting = self.retracting or not self.feasible(
            obs, self.plan(obs.insertion, obs.insertion, self.cfg.latency))
        return not self.retracting


PLANNERS = {"greedy": Greedy, "static_inflation": StaticInflation,
            "myopic_barrier": MyopicBarrier, "commitment_aware": CommitmentAware}
