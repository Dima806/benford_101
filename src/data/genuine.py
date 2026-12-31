"""Genuine, scale-spanning quantities that follow Benford by construction."""

from __future__ import annotations

import numpy as np


def genuine_values(n: int, *, seed: int, decades: int = 6, start: float = 0.0) -> np.ndarray:
    """A quantity whose base-10 logarithm is uniform across `decades` orders of magnitude.

    A log-uniform magnitude is exactly the scale-invariance condition behind Benford, so the
    leading digits conform tightly. This is the clean reference generator.
    """
    rng = np.random.default_rng(seed)
    log10_value = rng.uniform(start, start + decades, size=n)
    return 10.0**log10_value


def multiplicative_ledger(
    n: int, *, seed: int, n_factors: int = 12, low: float = 0.3, high: float = 12.0
) -> np.ndarray:
    """A product of positive factors, the way real ledger figures compound.

    By the multiplicative central limit theorem the product is log-normal and spans several
    orders of magnitude, so its leading digits follow Benford. This is the realistic generator.
    """
    rng = np.random.default_rng(seed)
    factors = rng.uniform(low, high, size=(n, n_factors))
    return np.prod(factors, axis=1)
