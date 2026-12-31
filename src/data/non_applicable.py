"""Honest data that was never supposed to follow Benford.

Every column here is genuine. It fails Benford only because it violates a precondition:
it is assigned, it is bounded, or it spans too few orders of magnitude. Testing it produces
a departure that means nothing about honesty. This is the false-alarm half of the arena.
"""

from __future__ import annotations

import numpy as np


def assigned_ids(n: int, *, width: int = 6) -> np.ndarray:
    """Sequential fixed-width identifiers, e.g. 100000, 100001, ... Leading digits are assigned."""
    base = 10 ** (width - 1)
    return (base + np.arange(n)).astype(float)


def zip_codes(n: int, *, seed: int) -> np.ndarray:
    """Five-digit postal codes: assigned, fixed width, no magnitude span."""
    rng = np.random.default_rng(seed)
    return rng.integers(10000, 100000, size=n).astype(float)


def bounded_ratings(n: int, *, seed: int, low: int = 1, high: int = 5) -> np.ndarray:
    """Product ratings on a 1..5 scale: bounded, only a handful of leading digits possible."""
    rng = np.random.default_rng(seed)
    return rng.integers(low, high + 1, size=n).astype(float)


def ages(n: int, *, seed: int, low: int = 18, high: int = 90) -> np.ndarray:
    """Adult ages: bounded to roughly one order of magnitude."""
    rng = np.random.default_rng(seed)
    return rng.integers(low, high + 1, size=n).astype(float)


def few_magnitudes(
    n: int, *, seed: int, center: float = 100.0, spread: float = 40.0
) -> np.ndarray:
    """A quantity clustered in a narrow band, spanning well under one order of magnitude."""
    rng = np.random.default_rng(seed)
    return rng.uniform(center - spread, center + spread, size=n)


def non_applicable_catalog(n: int, *, seed: int) -> dict[str, np.ndarray]:
    """One honest, non-conforming column per precondition violation."""
    return {
        "assigned IDs (6-digit)": assigned_ids(n, width=6),
        "zip codes": zip_codes(n, seed=seed),
        "ratings (1 to 5)": bounded_ratings(n, seed=seed + 1),
        "adult ages": ages(n, seed=seed + 2),
        "few magnitudes": few_magnitudes(n, seed=seed + 3),
    }
