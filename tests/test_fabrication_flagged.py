"""Planted fabrication is flagged by the digit tests and diagnostics."""

import numpy as np

from src.data.fabricate import fabricate_values, planted_ledger
from src.data.genuine import multiplicative_ledger
from src.evaluation.detection import evaluate, screen


def test_uniform_digit_fabrication_is_flagged_by_both_tests():
    ledger = planted_ledger(n_genuine=3000, n_fabricated=2000, seed=7)
    amounts = ledger["amount"].to_numpy()
    for test in ("first_digit", "first_two"):
        result = evaluate(amounts, test=test)
        assert result.flagged
        assert result.conformity == "nonconforming"
        assert result.significant  # chi-square agrees


def test_clean_ledger_is_not_flagged():
    amounts = multiplicative_ledger(20000, seed=8)
    result = screen(amounts, test="first_two")
    assert result.applicable
    assert not result.flagged


def test_fabricated_block_leading_digits_are_too_uniform():
    fabricated = fabricate_values(8000, seed=9, pattern="uniform_digits")
    result = evaluate(fabricated, test="first_digit")
    assert result.flagged
    assert result.mad > 0.015


def test_round_number_fraud_is_missed_by_first_digit_but_caught_by_first_two():
    # Round-number padding keeps Benford-like first digits, so the first-digit test is fooled,
    # but it forces every second digit to 0, which the sensitive first-two-digits test catches.
    genuine = multiplicative_ledger(9000, seed=20)
    rounded = fabricate_values(3000, seed=21, pattern="rounded")
    amounts = np.concatenate([genuine, rounded])
    first_digit = evaluate(amounts, test="first_digit")
    first_two = evaluate(amounts, test="first_two")
    assert not first_digit.flagged
    assert first_two.flagged
