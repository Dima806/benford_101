"""The from-scratch Benford expected frequencies are correct."""

import numpy as np

from src.tests.expected import (
    first_digit_expected,
    first_two_expected,
    second_digit_expected,
)


def test_first_digit_matches_the_law():
    expected = first_digit_expected()
    assert expected.shape == (9,)
    assert np.isclose(expected[0], 0.30103, atol=1e-5)  # digit 1 leads about 30%
    assert np.isclose(expected[-1], 0.045757, atol=1e-5)  # digit 9 under 5%
    assert np.isclose(expected.sum(), 1.0)
    assert np.all(np.diff(expected) < 0)  # strictly decreasing from 1 to 9


def test_first_two_digits_sum_to_one():
    expected = first_two_expected()
    assert expected.shape == (90,)
    assert np.isclose(expected.sum(), 1.0)
    assert expected[0] > expected[-1]  # 10 is far more common as a prefix than 99


def test_second_digit_sums_to_one_and_is_flatter_than_the_first():
    expected = second_digit_expected()
    assert expected.shape == (10,)
    assert np.isclose(expected.sum(), 1.0)
    assert np.argmax(expected) == 0  # 0 is the most common second digit
    assert expected.max() - expected.min() < 0.04  # much closer to uniform than the first digit
