"""Screen a column for a Benford departure, with the applicability gate in front of any flag.

A departure is a screen that says "investigate here", never proof of fraud. The gate is the
guardrail: a flag is never returned on data that fails the preconditions. `evaluate` measures a
raw departure (used to demonstrate the false-alarm danger on non-applicable data); `screen`
puts the gate in front of it (the responsible path).
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

import numpy as np
from numpy.typing import ArrayLike

from src.data.applicability import (
    ApplicabilityReport,
    applicability_report,
    assert_applicable,
)
from src.tests.diagnostics import (
    SUSPICIOUS_BANDS,
    chi_square,
    mad,
    mad_conformity,
    nonconform_threshold,
)
from src.tests.digit_tests import count_values, observed_for
from src.tests.expected import expected_for


@dataclass
class DigitTestResult:
    test: str
    n: int
    chi2: float
    p_value: float
    mad: float
    conformity: str
    excess: float  # MAD as a multiple of the nonconforming threshold; > 1 means flagged
    significant: bool  # chi-square p-value below alpha
    flagged: bool  # MAD band is marginal or worse


@dataclass
class ScreenResult:
    applicable: bool
    reasons: list[str]
    result: DigitTestResult | None
    flagged: bool
    verdict: str


def evaluate(
    values: ArrayLike, *, test: str = "first_two", alpha: float = 0.05
) -> DigitTestResult:
    """Raw departure diagnostics for a column, with no applicability gate."""
    observed = observed_for(values, test)
    expected = expected_for(test)
    n = count_values(values)
    statistic, p_value = chi_square(observed, expected, n)
    mad_value = mad(observed, expected)
    band = mad_conformity(mad_value, test)
    excess = mad_value / nonconform_threshold(test)
    return DigitTestResult(
        test=test,
        n=n,
        chi2=statistic,
        p_value=p_value,
        mad=mad_value,
        conformity=band,
        excess=excess,
        significant=p_value < alpha,
        flagged=band in SUSPICIOUS_BANDS,
    )


def _verdict(result: DigitTestResult) -> str:
    tail = "departure worth investigating, not proof of fraud" if result.flagged else "conforms"
    return f"{result.test}: MAD {result.mad:.4f} ({result.conformity}) - {tail}"


def screen(
    values: ArrayLike, *, test: str = "first_two", alpha: float = 0.05, strict: bool = False
) -> ScreenResult:
    """Responsible screen: check preconditions first, then flag only if the data qualifies.

    If the data fails the gate the flag is withheld (and, with strict=True, refused outright via
    ApplicabilityError). A departure on non-applicable data is never reported as a flag.
    """
    report: ApplicabilityReport = applicability_report(values)
    if not report.applicable:
        if strict:
            assert_applicable(values)
        verdict = "withheld, data does not qualify for a Benford test: " + "; ".join(
            report.reasons
        )
        return ScreenResult(
            applicable=False, reasons=report.reasons, result=None, flagged=False, verdict=verdict
        )
    result = evaluate(values, test=test, alpha=alpha)
    return ScreenResult(
        applicable=True,
        reasons=[],
        result=result,
        flagged=result.flagged,
        verdict=_verdict(result),
    )


def flag_rate(
    blocks: Iterable[ArrayLike],
    *,
    test: str = "first_two",
    alpha: float = 0.05,
    gated: bool = False,
) -> float:
    """Fraction of blocks flagged, either by the raw departure or by the gated screen."""
    flags: list[bool] = []
    for block in blocks:
        if gated:
            flags.append(screen(block, test=test, alpha=alpha).flagged)
        else:
            flags.append(evaluate(block, test=test, alpha=alpha).flagged)
    return float(np.mean(flags)) if flags else 0.0


def catch_rate(
    doctored_blocks: Iterable[ArrayLike], *, test: str = "first_two", alpha: float = 0.05
) -> float:
    """How often the screen catches ledgers that contain planted fabrication."""
    return flag_rate(doctored_blocks, test=test, alpha=alpha, gated=False)


def false_alarm_rate(
    honest_blocks: Iterable[ArrayLike],
    *,
    test: str = "first_two",
    alpha: float = 0.05,
    gated: bool = False,
) -> float:
    """How often the screen fires on honest data. Ungated on non-applicable data is the danger."""
    return flag_rate(honest_blocks, test=test, alpha=alpha, gated=gated)
