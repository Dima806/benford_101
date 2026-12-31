"""Departure diagnostics, built from scratch: chi-square, Nigrini MAD with bands, z-tests."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike
from scipy.stats import chi2 as chi2_distribution

# Nigrini mean-absolute-deviation conformity bands: (upper bound, label), ascending.
# A MAD above the last bound is nonconforming.
MAD_BANDS: dict[str, list[tuple[float, str]]] = {
    "first_digit": [(0.006, "close"), (0.012, "acceptable"), (0.015, "marginal")],
    "first_two": [(0.0012, "close"), (0.0018, "acceptable"), (0.0022, "marginal")],
    "second_digit": [(0.008, "close"), (0.010, "acceptable"), (0.012, "marginal")],
}
# A flag is raised only on a clear (nonconforming) departure; "marginal" is borderline,
# reported for the reader to investigate but not treated as a flag.
SUSPICIOUS_BANDS = frozenset({"nonconforming"})


def chi_square(observed: ArrayLike, expected: ArrayLike, n: int) -> tuple[float, float]:
    """Pearson chi-square on counts; returns (statistic, p_value) with dof = k - 1."""
    observed = np.asarray(observed, dtype=float)
    expected = np.asarray(expected, dtype=float)
    observed_counts = observed * n
    expected_counts = expected * n
    statistic = float(np.sum((observed_counts - expected_counts) ** 2 / expected_counts))
    dof = observed.size - 1
    p_value = float(chi2_distribution.sf(statistic, dof))
    return statistic, p_value


def mad(observed: ArrayLike, expected: ArrayLike) -> float:
    """Mean absolute deviation between observed and expected frequencies."""
    observed = np.asarray(observed, dtype=float)
    expected = np.asarray(expected, dtype=float)
    return float(np.mean(np.abs(observed - expected)))


def nonconform_threshold(test: str) -> float:
    """MAD value at or below which the data is still merely marginal; above it is nonconforming."""
    return MAD_BANDS[test][-1][0]


def mad_conformity(mad_value: float, test: str) -> str:
    """Nigrini conformity label for a MAD value on a named test."""
    for upper, label in MAD_BANDS[test]:
        if mad_value <= upper:
            return label
    return "nonconforming"


def z_statistics(observed: ArrayLike, expected: ArrayLike, n: int) -> np.ndarray:
    """Per-digit z-statistics with Nigrini's continuity correction."""
    observed = np.asarray(observed, dtype=float)
    expected = np.asarray(expected, dtype=float)
    absolute_difference = np.abs(observed - expected)
    correction = 1.0 / (2.0 * n)
    correction = np.where(correction < absolute_difference, correction, 0.0)
    denominator = np.sqrt(expected * (1.0 - expected) / n)
    return (absolute_difference - correction) / denominator
