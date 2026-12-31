"""The genuine generators span magnitudes and conform to Benford within tolerance."""

from src.data.applicability import is_applicable
from src.data.genuine import genuine_values, multiplicative_ledger
from src.evaluation.detection import evaluate


def test_log_uniform_generator_conforms():
    values = genuine_values(20000, seed=1)
    assert is_applicable(values)
    result = evaluate(values, test="first_digit")
    assert result.conformity in {"close", "acceptable"}
    assert not result.flagged


def test_multiplicative_ledger_spans_magnitudes_and_conforms():
    values = multiplicative_ledger(20000, seed=2)
    assert is_applicable(values)
    first_digit = evaluate(values, test="first_digit")
    first_two = evaluate(values, test="first_two")
    assert not first_digit.flagged
    assert not first_two.flagged


def test_genuine_conforms_on_the_sensitive_first_two_test():
    values = genuine_values(30000, seed=3)
    result = evaluate(values, test="first_two")
    assert result.conformity in {"close", "acceptable"}
    assert not result.flagged
