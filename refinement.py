"""Portable coordinate update for F0, given prepared inputs and compatible parameters."""

import numpy as np

FEATURES = 39
HIDDEN = 36
CAP = 0.025


def f0_displacements(features, basis, w1, b1, w2, b2):
    """Apply the F0 map with PyTorch-style weight dimensions to prepared features."""
    features, basis, w1, b1, w2, b2 = (
        np.asarray(x, dtype=np.float32) for x in (features, basis, w1, b1, w2, b2)
    )
    n = len(features) if features.ndim == 2 else 0
    expected = ((n, FEATURES), (n, 3, 3), (HIDDEN, FEATURES),
                (HIDDEN,), (3, HIDDEN), (3,))
    arrays = (features, basis, w1, b1, w2, b2)
    if any(x.shape != shape or not np.isfinite(x).all() for x, shape in zip(arrays, expected)):
        raise ValueError("unexpected feature, basis, parameter shape, or non-finite data")
    hidden = np.tanh(features @ w1.T + b1)
    w = hidden @ w2.T + b2
    local = CAP * w / np.sqrt(1.0 + np.square(w).sum(axis=1, keepdims=True))
    return (basis @ local[..., None])[..., 0]


def apply_f0(cloud, movable, protected, features, basis, w1, b1, w2, b2):
    """Return a copy with only the permitted point coordinates updated."""
    cloud = np.asarray(cloud)
    movable = np.asarray(movable)
    protected = np.asarray(protected)
    if cloud.ndim != 2 or cloud.shape[1] != 3 or not np.issubdtype(cloud.dtype, np.floating):
        raise ValueError("cloud must be an N-by-3 floating-point array")
    for indices in (movable, protected):
        if indices.ndim != 1 or not np.issubdtype(indices.dtype, np.integer):
            raise ValueError("point indices must be one-dimensional integer arrays")
        if np.any(indices < 0) or np.any(indices >= len(cloud)):
            raise ValueError("point index lies outside the cloud")
    if len(np.unique(movable)) != len(movable) or np.intersect1d(movable, protected).size:
        raise ValueError("movable slots must be unique and disjoint from protected slots")
    delta = f0_displacements(features, basis, w1, b1, w2, b2)
    if len(delta) != len(movable):
        raise ValueError("one feature vector and basis are required per movable slot")
    result = cloud.copy()
    result[movable] += delta
    return result

