"""Observed leading-digit distributions extracted from a column of numbers."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike

from src.tests.expected import FIRST_DIGITS, FIRST_TWO_DIGITS, SECOND_DIGITS, domain_for


def _mantissa(values: ArrayLike) -> np.ndarray:
    """Significands in [1, 10) for every positive, finite value (sign and scale removed)."""
    arr = np.abs(np.asarray(values, dtype=float))
    arr = arr[np.isfinite(arr) & (arr > 0.0)]
    exponent = np.floor(np.log10(arr))
    mant = arr / np.power(10.0, exponent)
    # Guard against floating-point values landing just outside [1, 10).
    mant = np.where(mant >= 10.0, mant / 10.0, mant)
    mant = np.where(mant < 1.0, mant * 10.0, mant)
    return mant


def leading_digits(values: ArrayLike) -> np.ndarray:
    """First significant digit (1..9) of every positive value."""
    return np.floor(_mantissa(values)).astype(int)


def leading_two_digits(values: ArrayLike) -> np.ndarray:
    """First two significant digits (10..99) of every positive value."""
    return np.floor(_mantissa(values) * 10.0).astype(int)


def second_digits(values: ArrayLike) -> np.ndarray:
    """Second significant digit (0..9) of every positive value."""
    return leading_two_digits(values) % 10


def observed_distribution(digits: ArrayLike, domain: ArrayLike) -> np.ndarray:
    """Relative frequency of each digit in `domain` among `digits`."""
    digits = np.asarray(digits)
    domain = np.asarray(domain)
    counts = np.array([int(np.count_nonzero(digits == d)) for d in domain], dtype=float)
    total = counts.sum()
    return counts / total if total > 0 else counts


def first_digit_distribution(values: ArrayLike) -> np.ndarray:
    return observed_distribution(leading_digits(values), FIRST_DIGITS)


def first_two_distribution(values: ArrayLike) -> np.ndarray:
    return observed_distribution(leading_two_digits(values), FIRST_TWO_DIGITS)


def second_digit_distribution(values: ArrayLike) -> np.ndarray:
    return observed_distribution(second_digits(values), SECOND_DIGITS)


def observed_for(values: ArrayLike, test: str) -> np.ndarray:
    """Observed frequencies for a named test: first_digit, first_two, or second_digit."""
    if test == "first_digit":
        return first_digit_distribution(values)
    if test == "first_two":
        return first_two_distribution(values)
    if test == "second_digit":
        return second_digit_distribution(values)
    message = f"unknown test: {test!r}"
    raise ValueError(message)


def count_values(values: ArrayLike) -> int:
    """Number of positive, finite values that contribute a leading digit."""
    return int(leading_digits(values).size)


def uniform_distribution(test: str) -> np.ndarray:
    """The naive uniform expectation people assume, for contrast with Benford."""
    size = domain_for(test).size
    return np.full(size, 1.0 / size)
