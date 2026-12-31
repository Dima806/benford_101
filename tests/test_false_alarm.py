"""Honest non-applicable data false-alarms when tested raw, and the gate withholds the flag."""

import pytest

from src.data.applicability import ApplicabilityError, assert_applicable, is_applicable
from src.data.non_applicable import bounded_ratings, non_applicable_catalog, zip_codes
from src.evaluation.detection import evaluate, screen


def test_non_applicable_data_departs_from_benford_when_tested_raw():
    for name, values in non_applicable_catalog(5000, seed=3).items():
        result = evaluate(values, test="first_digit")
        assert result.flagged, f"{name} should show a (false) departure when tested raw"


def test_applicability_gate_rejects_non_applicable_data():
    ratings = bounded_ratings(5000, seed=4)
    assert not is_applicable(ratings)
    with pytest.raises(ApplicabilityError):
        assert_applicable(ratings)


def test_screen_withholds_the_flag_on_non_applicable_data():
    # The WITHHOLD rule: a flag on data that fails the applicability check is not reported.
    for values in non_applicable_catalog(5000, seed=5).values():
        result = screen(values, test="first_two")
        assert not result.applicable
        assert not result.flagged
        assert result.result is None


def test_strict_screen_raises_on_non_applicable_data():
    zips = zip_codes(5000, seed=6)
    with pytest.raises(ApplicabilityError):
        screen(zips, test="first_two", strict=True)
