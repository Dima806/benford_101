"""Benford expected frequencies, built from scratch.

First digit:      P(D1 = d)     = log10(1 + 1/d),            d in 1..9
First two digits: P(D1D2 = d)   = log10(1 + 1/d),            d in 10..99
Second digit:     P(D2 = d)     = sum over d1 of log10(1 + 1/(10*d1 + d)), d in 0..9
"""

from __future__ import annotations

import numpy as np

FIRST_DIGITS = np.arange(1, 10)
FIRST_TWO_DIGITS = np.arange(10, 100)
SECOND_DIGITS = np.arange(0, 10)


def first_digit_expected() -> np.ndarray:
    """Expected first-digit frequencies for digits 1..9."""
    return np.log10(1.0 + 1.0 / FIRST_DIGITS)


def first_two_expected() -> np.ndarray:
    """Expected first-two-digits frequencies for 10..99."""
    return np.log10(1.0 + 1.0 / FIRST_TWO_DIGITS)


def second_digit_expected() -> np.ndarray:
    """Expected second-digit frequencies for 0..9, as a marginal of the first-two law."""
    expected = np.zeros(SECOND_DIGITS.size)
    for index, d2 in enumerate(SECOND_DIGITS):
        first_digits = np.arange(1, 10)
        expected[index] = np.sum(np.log10(1.0 + 1.0 / (10 * first_digits + d2)))
    return expected


def expected_for(test: str) -> np.ndarray:
    """Expected frequencies for a named test: first_digit, first_two, or second_digit."""
    if test == "first_digit":
        return first_digit_expected()
    if test == "first_two":
        return first_two_expected()
    if test == "second_digit":
        return second_digit_expected()
    message = f"unknown test: {test!r}"
    raise ValueError(message)


def domain_for(test: str) -> np.ndarray:
    """The digit domain for a named test."""
    if test == "first_digit":
        return FIRST_DIGITS
    if test == "first_two":
        return FIRST_TWO_DIGITS
    if test == "second_digit":
        return SECOND_DIGITS
    message = f"unknown test: {test!r}"
    raise ValueError(message)
