import dataclasses
import importlib.util

import numpy as np
import pytest
import torch

from config import Config
from envs.manipulator import RCMArm
from envs.proxy_tissue import ProxyBackend, ProxyDeformableObject
from envs.replay import ReplayBackend
from envs.surgical_env import Observation, Scenario, SurgicalEnv
from eval import export_keyframes
from eval.run_sweeps import check_control, make_scenarios, run_batch
from router import PLANNERS, CommitmentAware
from twin import DriftMarginTwin

CFG = Config()
TWIN = DriftMarginTwin(CFG)
CLOSING = Scenario(seed=1, clearance=0.003, drift_amp=0.012, onset=3.0, ramp=20.0)


def run(name, scenarios, on_step=None):
    return run_batch(CFG, ProxyBackend(CFG), name, scenarios, TWIN, on_step)


def observation(rate, insertion=0.05):
    """Clearance history for a wall closing at `rate` (m/s), without noise."""
    times = np.arange(-CFG.window + 1, 1) * CFG.dt
    return Observation(0.0, insertion, 0.0, insertion <= CFG.mouth, False, 0.0, times,
                       0.003 - rate * times[:, None] * TWIN._mode)


def test_fem_reproduces_a_uniform_strain():
    body = ProxyDeformableObject((0.06, 0.015, 0.015), (4, 3, 3), 0.4, np.zeros((1, 3)))
    rest = body.data.default_nodal_state_w.torch[0, :, :3].numpy()
    surface = ((rest < 1e-9) | (rest > np.array([0.06, 0.015, 0.015]) - 1e-9)).any(1)
    assert not surface.all()
    moved = rest + rest @ np.array([[.01, .02, 0], [0, -.01, .03], [.01, 0, .02]])
    body.write_nodal_kinematic_target_to_sim_index(torch.from_numpy(np.c_[moved, ~surface])[None])
    body.update(0.1)
    np.testing.assert_allclose(body.data.nodal_pos_w.torch[0].numpy(), moved, atol=1e-9)


def test_twin_returns_exactly_two_scalars_that_respond_to_drift():
    still, closing = (TWIN.estimate(o.times, o.clearance, np.linspace(0, 20, 9), np.full(9, 0.08)) for o in (observation(0), observation(4e-4)))
    for result in (still, closing):
        assert len(result) == 2 and all(type(v) is float for v in result)
    assert still == pytest.approx((0.0, CFG.force_limit), abs=1e-9)
    assert closing[0] > still[0] and closing[1] < still[1]
    assert [m for m in vars(DriftMarginTwin) if not m.startswith("_")] == ["estimate"]


def test_arm_and_tissue_are_identical_across_planners():
    arms, tissue = [], []
    for name in PLANNERS:
        trace = []
        def record(env, _):
            trace.append(env.clearance.copy())
            arms.append((type(env.arms[0]), env.arms[0].cfg))
        run(name, [CLOSING], record)
        tissue.append(trace)
    assert set(arms) == {(RCMArm, CFG)}
    for trace in tissue[1:]:
        n = min(len(trace), len(tissue[0]))
        np.testing.assert_array_equal(trace[:n], tissue[0][:n])


def test_arm_respects_speed_limit_and_yaw_interlock():
    arm = RCMArm(CFG)
    assert arm.step(0.0, 1.0) == pytest.approx(CFG.insertion_speed * CFG.dt)
    arm.step(CFG.detour_yaw, CFG.detour_goal)
    assert arm.outside and arm.yaw == 0.0
    arm.step(CFG.detour_yaw, CFG.detour_goal)
    assert arm.yaw < 0


def test_event_is_single_terminal_and_at_the_limit():
    env = SurgicalEnv(CFG, ProxyBackend(CFG))
    env.reset([CLOSING])
    while not env.done[0]:
        env.step([(0.0, CFG.direct_goal)])
        assert env.event[0] == (env.force[0] > CFG.force_limit)
    assert env.event[0]
    frozen = env.arms[0].insertion, env.force[0]
    env.step([(0.0, CFG.mouth)])
    assert env.event[0] and frozen == (env.arms[0].insertion, env.force[0])


def test_planners_cannot_see_hidden_truth():
    hidden = {f.name for f in dataclasses.fields(Scenario)} - {"clearance"}
    assert not hidden & {f.name for f in dataclasses.fields(Observation)}


def test_commitment_rule_delays_then_detours_when_the_wall_is_closing():
    planner = CommitmentAware(CFG, TWIN)
    obs = observation(4e-4, insertion=CFG.mouth)
    commands = [planner.act(obs) for _ in range(round(CFG.max_delay / CFG.dt) + 2)]
    assert commands[0] == (0.0, CFG.mouth) and commands[-1] == (CFG.detour_yaw, CFG.detour_goal)
    assert CommitmentAware(CFG, TWIN).act(observation(0, CFG.mouth)) == (0.0, CFG.direct_goal)


def test_twin_credits_the_shaft_for_withdrawing():
    o, ahead = observation(4e-4), np.linspace(0, 12, 25)
    staying = TWIN.estimate(o.times, o.clearance, ahead, np.full(25, 0.08))[1]
    leaving = TWIN.estimate(o.times, o.clearance, ahead, np.linspace(0.08, CFG.mouth, 25))[1]
    assert leaving > staying


def test_router_detours_after_one_retreat():
    planner = CommitmentAware(CFG, TWIN)
    assert planner.act(observation(0, CFG.mouth)) == (0.0, CFG.direct_goal)
    assert planner.act(observation(0, CFG.mouth)) == (CFG.detour_yaw, CFG.detour_goal)


def test_retraction_is_latched():
    planner = CommitmentAware(CFG, TWIN)
    assert planner.act(observation(2e-3))[1] == CFG.mouth
    assert planner.act(observation(0))[1] == CFG.mouth


def test_router_avoids_a_trap_that_catches_greedy():
    assert run("greedy", [CLOSING])[0]["violation"] == 1
    ours = run("commitment_aware", [CLOSING])[0]
    assert ours["violation"] == 0 and ours["completed"] == 1


def test_keyframes_export(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("sys.argv", ["export_keyframes", "--seed", "5000"])
    export_keyframes.main()
    assert (tmp_path / "results/keyframes/2_entry.vtk").exists()


def test_negative_control_and_determinism():
    scenarios = make_scenarios(CFG, "control", range(20))
    rows = [{"condition": "control", **r} for n in ("greedy", "commitment_aware") for r in run(n, scenarios)]
    assert not any(check_control(rows).values())
    assert rows[20:] == [{"condition": "control", **r} for r in run("commitment_aware", scenarios)]


def test_replay_matches_live_simulation():
    replay = ReplayBackend(ProxyBackend(CFG))
    for name in PLANNERS:
        assert run_batch(CFG, replay, name, [CLOSING], TWIN) == run(name, [CLOSING])


@pytest.mark.skipif(importlib.util.find_spec("isaaclab") is None, reason="Isaac Lab not installed")
def test_isaac_tissue_agrees_with_the_proxy():
    from envs.isaac_backend import IsaacBackend
    clearances = {}
    def record(kind):
        return lambda env, _: clearances.setdefault(kind, []).append(env.clearance[0].copy())
    backend = ReplayBackend(IsaacBackend(CFG, 1))
    try:
        greedy = run_batch(CFG, backend, "greedy", [CLOSING], TWIN, record("isaac"))[0]
        ours = run_batch(CFG, backend, "commitment_aware", [CLOSING], TWIN)[0]
    finally:
        backend.close()
    run("greedy", [CLOSING], record("proxy"))
    n = min(map(len, clearances.values()))
    assert n > 50
    np.testing.assert_allclose(clearances["isaac"][:n], clearances["proxy"][:n], atol=1e-3)
    assert greedy["violation"] == 1 and ours["violation"] == 0 and ours["completed"] == 1
