"""Backend-independent slab logic: boundary conditions, face observation, contact force."""
import numpy as np
import torch


def boundary_targets(rest, origin, cfg, anchor_shift=0.0, anchor_release=0.0):
    """Return ((V, 4) kinematic targets at rest, (V,) mask of the driven patch) for one slab.

    Both x-ends are anchored; a patch on the outer face pushes the slab into the channel.
    `anchor_shift` moves that patch; `anchor_release` frees the part of the far-end anchor
    nearest the channel. Works for structured and unstructured meshes.
    """
    x, y = (rest - origin)[:, 0], (rest - origin)[:, 1]
    length, thickness = cfg.slab_size[:2]
    tol = 1e-4
    drive = (y > thickness - tol) & (abs(x - length / 2 - anchor_shift) <= cfg.drive_halfwidth + tol)
    anchor = (x < tol) | ((x > length - tol) & (y >= anchor_release * thickness - tol))
    targets = np.c_[rest, np.where(drive | anchor, 0.0, 1.0)]
    return torch.from_numpy(targets), torch.from_numpy(drive)


def stations(cfg):
    return cfg.mouth + np.linspace(0, cfg.slab_size[0], cfg.n_stations)


def face_clearance(rest, pos, origin, cfg):
    """Shaft-to-tissue clearance at each station (negative = the shaft is being pressed)."""
    face = rest[:, 1] - origin[1] < 1e-4
    # Closest-in node of each 1 mm column, interpolated to the stations.
    column, index = np.unique(np.round(rest[face, 0], 3), return_inverse=True)
    inner = np.full(len(column), np.inf)
    np.minimum.at(inner, index, pos[face, 1])
    return np.interp(stations(cfg), column, inner) - cfg.shaft_radius


def contact_force(clearance, insertion, youngs, cfg):
    """Total contact force on the inserted shaft (line contact: E * penetration per metre).

    `insertion` may be an array of T depths with `clearance` of shape (T, stations).
    """
    x, dx = stations(cfg), cfg.slab_size[0] / (cfg.n_stations - 1)
    insertion = np.asarray(insertion)[..., None]
    covered = np.clip((insertion - x) / dx + 0.5, 0, 1) * (insertion > cfg.mouth + 1e-9)
    return youngs * dx * np.sum(covered * np.maximum(-clearance, 0), axis=-1)
