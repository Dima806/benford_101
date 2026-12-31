"""Chi-square and Nigrini MAD match references, from scratch."""

import numpy as np
from scipy.stats import chisquare

from src.tests.diagnostics import (
    chi_square,
    mad,
    mad_conformity,
    z_statistics,
)
from src.tests.expected import first_digit_expected


def test_chi_square_matches_scipy():
    expected = first_digit_expected()
    rng = np.random.default_rng(0)
    observed = expected + rng.normal(0.0, 0.01, size=9)
    observed = observed / observed.sum()
    n = 5000
    statistic, p_value = chi_square(observed, expected, n)
    reference_stat, reference_p = chisquare(f_obs=observed * n, f_exp=expected * n)
    assert np.isclose(statistic, reference_stat)
    assert np.isclose(p_value, reference_p)


def test_mad_is_zero_for_identical_distributions():
    expected = first_digit_expected()
    assert mad(expected, expected) == 0.0


def test_mad_conformity_bands_match_nigrini():
    assert mad_conformity(0.003, "first_digit") == "close"
    assert mad_conformity(0.009, "first_digit") == "acceptable"
    assert mad_conformity(0.013, "first_digit") == "marginal"
    assert mad_conformity(0.020, "first_digit") == "nonconforming"
    assert mad_conformity(0.001, "first_two") == "close"
    assert mad_conformity(0.010, "first_two") == "nonconforming"


def test_z_statistics_are_nonnegative_with_correct_shape():
    expected = first_digit_expected()
    observed = expected.copy()
    observed[0] += 0.05
    observed = observed / observed.sum()
    z_scores = z_statistics(observed, expected, 5000)
    assert z_scores.shape == (9,)
    assert np.all(z_scores >= 0.0)
    assert z_scores[0] > 3.0  # the inflated first digit is strongly significant
