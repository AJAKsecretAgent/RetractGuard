"""Stand-in for isaaclab.assets.DeformableObject: quasi-static linear tetrahedral FEM.

Mirrors only the members the project uses (names as in Isaac Lab v3.1.0):
  num_instances, max_sim_vertices_per_body, reset(), write_data_to_sim(), update(dt),
  write_nodal_kinematic_target_to_sim_index(targets),   # (N, V, 4); flag 0 = driven, 1 = free
  data.nodal_pos_w.torch, data.default_nodal_state_w.torch
"""
from functools import lru_cache
from itertools import permutations, product
from types import SimpleNamespace

import numpy as np
import scipy.sparse as sp
import torch
from scipy.sparse.linalg import splu


@lru_cache
def box_model(size, cells, poisson):
    nodes, tets = box_mesh(size, cells)
    return nodes, tets, stiffness_matrix(nodes, tets, poisson)


def box_mesh(size, cells):
    """Conforming tet mesh of a box: six tets per cell, sharing the cell diagonal."""
    n = np.array(cells) + 1
    nodes = np.array(list(product(*[np.linspace(0, s, k) for s, k in zip(size, n)])))
    tets = []
    for cell in product(*[range(c) for c in cells]):
        for order in permutations(range(3)):
            p = np.array(cell)
            tet = [np.ravel_multi_index(p, n)]
            for axis in order:
                p[axis] += 1
                tet.append(np.ravel_multi_index(p, n))
            tets.append(tet)
    return nodes, np.array(tets)


def stiffness_matrix(nodes, tets, poisson):
    """Global stiffness for unit Young's modulus."""
    lam, mu = poisson / ((1 + poisson) * (1 - 2 * poisson)), 1 / (2 * (1 + poisson))
    D = np.diag([2 * mu] * 3 + [mu] * 3)
    D[:3, :3] += lam
    rows, cols, vals = [], [], []
    for tet in tets:
        M = np.c_[np.ones(4), nodes[tet]]
        g = np.linalg.inv(M)[1:].T  # shape-function gradients, one row per node
        B = np.zeros((6, 12))
        for i, (a, b, c) in enumerate(g):
            B[:, 3 * i:3 * i + 3] = [[a, 0, 0], [0, b, 0], [0, 0, c], [b, a, 0], [0, c, b], [c, 0, a]]
        dof = (3 * tet[:, None] + np.arange(3)).ravel()
        rows.append(np.repeat(dof, 12))
        cols.append(np.tile(dof, 12))
        vals.append((B.T @ D @ B * abs(np.linalg.det(M)) / 6).ravel())
    n = 3 * len(nodes)
    return sp.csc_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n))


class ProxyDeformableObject:
    def __init__(self, size, cells, poisson, origins):
        """origins: (N, 3) position of each slab's minimum corner."""
        self.nodes, self.tets, self._K = box_model(tuple(size), tuple(cells), poisson)
        self.num_instances, self.max_sim_vertices_per_body = len(origins), len(self.nodes)
        self._rest = np.asarray(origins)[:, None] + self.nodes
        state = np.concatenate([self._rest, np.zeros_like(self._rest)], axis=-1)
        self.data = SimpleNamespace(
            default_nodal_state_w=SimpleNamespace(torch=torch.from_numpy(state)),
            nodal_pos_w=SimpleNamespace(torch=torch.from_numpy(self._rest.copy())))
        self.reset()

    def reset(self):
        self._response = [None] * self.num_instances
        self.data.nodal_pos_w.torch = torch.from_numpy(self._rest.copy())

    def write_nodal_kinematic_target_to_sim_index(self, targets):
        self._targets = targets.numpy()

    def write_data_to_sim(self):
        pass

    def update(self, dt):
        """Solve static equilibrium for the current targets."""
        pos = self._rest.copy()
        for i, target in enumerate(self._targets):
            driven = np.repeat(target[:, 3] == 0, 3)
            if self._response[i] is None or not np.array_equal(self._response[i][0], driven):
                # Linear problem: free-node motion is a fixed matrix times driven-node motion.
                coupling = self._K[~driven][:, driven].toarray()
                self._response[i] = driven, -splu(self._K[~driven][:, ~driven].tocsc()).solve(coupling)
            u = np.zeros(driven.size)
            u[driven] = (target[:, :3] - self._rest[i]).ravel()[driven]
            u[~driven] = self._response[i][1] @ u[driven]
            pos[i] += u.reshape(-1, 3)
        self.data.nodal_pos_w.torch = torch.from_numpy(pos)


class ProxyBackend:
    """Owns the tissue asset and advances it; IsaacBackend has the same interface."""

    def __init__(self, cfg):
        self.cfg = cfg

    def reset(self, origins):
        c = self.cfg
        self.tissue = ProxyDeformableObject(c.slab_size, c.slab_cells, c.poisson, origins)
        self.tets = self.tissue.tets
        return self.tissue

    def step(self):
        self.tissue.write_data_to_sim()
        self.tissue.update(self.cfg.dt)

    def close(self):
        pass
