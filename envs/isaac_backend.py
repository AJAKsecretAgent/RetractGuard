"""Isaac Lab backend with the same interface as ProxyBackend.

Runs on Isaac Lab v3.1.0 with the Newton VBD solver (Python 3.12). The values below were checked
by refining the mesh, time step and iterations; see docs/isaac_lab.md.
"""
import contextlib
import tempfile
from types import SimpleNamespace

import torch

# Tuning flags, with the Isaac Lab v3.1.0 defaults.
EDGE_REFINEMENT = 13.0     # default 4.0; max edge = box diagonal / this, here about 5 mm
PARTICLE_RADIUS = 0.001    # default 0.008, which is over half this slab's thickness
NUM_SUBSTEPS = 2           # default 1
VBD_ITERATIONS = 10        # default 10
K_DAMP = 0.0               # default 0.0
DENSITY = 1000.0           # default 1.0; soft tissue is close to water
PHYSICS_DT = 0.02          # the Isaac Lab tutorial uses 0.01


class IsaacBackend:
    tets = None  # keyframes fall back to a point cloud

    def __init__(self, cfg, num_envs):
        import isaaclab.sim as sim_utils
        from isaaclab.app import launch_simulation
        from isaaclab.assets import DeformableObjectCfg
        from isaaclab.scene import InteractiveSceneCfg
        from isaaclab.utils import configclass, instantiate
        from isaaclab_newton.physics import NewtonCfg, VBDSolverCfg
        from isaaclab_newton.sim.spawners.materials import NewtonDeformableBodyMaterialCfg

        self.cfg = cfg
        E, nu = cfg.youngs_nominal, cfg.poisson

        @configclass
        class SceneCfg(InteractiveSceneCfg):
            tissue = DeformableObjectCfg(
                prim_path="{ENV_REGEX_NS}/Tissue",
                spawn=sim_utils.MeshCuboidCfg(
                    size=cfg.slab_size,
                    edge_refinement=EDGE_REFINEMENT,
                    volume_deformable_props=[],
                    physics_material=NewtonDeformableBodyMaterialCfg(
                        k_mu=E / (2 * (1 + nu)), k_lambda=E * nu / ((1 + nu) * (1 - 2 * nu)),
                        k_damp=K_DAMP, density=DENSITY, particle_radius=PARTICLE_RADIUS)))

        sim_cfg = sim_utils.SimulationCfg(
            dt=PHYSICS_DT, gravity=(0.0, 0.0, 0.0),
            physics=NewtonCfg(solver_cfg=VBDSolverCfg(iterations=VBD_ITERATIONS), num_substeps=NUM_SUBSTEPS))
        scene_cfg = SceneCfg(num_envs=num_envs, env_spacing=0.5)
        self._app = launch_simulation(SimpleNamespace(sim=sim_cfg, scene=scene_cfg), {})
        self._app.__enter__()
        self.sim = sim_utils.SimulationContext(sim_cfg)
        # The mesher drops a debug file in the working directory, so give it a temporary one.
        with tempfile.TemporaryDirectory() as tmp, contextlib.chdir(tmp):
            self.scene = instantiate(scene_cfg)
            self.sim.reset()
        self._asset = self.scene["tissue"]
        self._spawn = self._asset.data.default_nodal_state_w.torch.clone()

    def reset(self, origins):
        """Move each slab so its minimum corner is at origins[i] in that env's local frame."""
        if len(origins) != self._asset.num_instances:
            raise ValueError("Isaac batches must match num_envs")
        state = self._spawn.clone()
        corner = state[..., :3].amin(dim=1, keepdim=True)
        self._offset = self.scene.env_origins[:, None].to(state)
        local = state[..., :3] - corner + torch.as_tensor(origins).to(state)[:, None]
        state[..., :3] = local + self._offset
        state[..., 3:] = 0.0
        self._asset.write_nodal_state_to_sim_index(state)
        self._asset.reset()
        wrap = lambda x: SimpleNamespace(torch=x)
        self.data = SimpleNamespace(default_nodal_state_w=wrap(torch.cat([local, state[..., 3:]], -1)),
                                    nodal_pos_w=wrap(local))
        return self

    def write_nodal_kinematic_target_to_sim_index(self, targets):
        targets = targets.to(self._spawn).clone()
        targets[..., :3] += self._offset
        self._asset.write_nodal_kinematic_target_to_sim_index(targets)

    def step(self):
        for _ in range(round(self.cfg.dt / PHYSICS_DT)):
            self._asset.write_data_to_sim()
            self.sim.step()
            self._asset.update(PHYSICS_DT)
        self.data.nodal_pos_w.torch = self._asset.data.nodal_pos_w.torch - self._offset

    def close(self):
        self._app.__exit__(None, None, None)
