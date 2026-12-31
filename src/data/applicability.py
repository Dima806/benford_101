"""The precondition gate.

Benford applies only to data that spans several orders of magnitude and is neither assigned
nor bounded. This module decides whether a column even qualifies, so a departure is never read
as fraud on data the law never covered. The detection pipeline must pass this gate first.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from numpy.typing import ArrayLike

MIN_ORDERS_OF_MAGNITUDE = 3.0
MIN_DISTINCT_LEADING_DIGITS = 7
MIN_ORDER_SPREAD = 0.15


class ApplicabilityError(ValueError):
    """Raised when a Benford test is demanded on data that fails the preconditions."""


@dataclass
class ApplicabilityReport:
    applicable: bool
    orders_of_magnitude: float
    distinct_leading_digits: int
    order_spread: float
    reasons: list[str] = field(default_factory=list)


def applicability_report(
    values: ArrayLike,
    *,
    min_orders: float = MIN_ORDERS_OF_MAGNITUDE,
    min_distinct_leading: int = MIN_DISTINCT_LEADING_DIGITS,
    min_order_spread: float = MIN_ORDER_SPREAD,
) -> ApplicabilityReport:
    """Measure each precondition and explain any that fail."""
    arr = np.abs(np.asarray(values, dtype=float))
    arr = arr[np.isfinite(arr) & (arr > 0.0)]
    reasons: list[str] = []
    if arr.size == 0:
        return ApplicabilityReport(False, 0.0, 0, 0.0, ["no positive finite values"])

    orders = float(np.log10(arr.max()) - np.log10(arr.min()))
    order_of_magnitude = np.floor(np.log10(arr))
    leading = np.floor(arr / np.power(10.0, order_of_magnitude)).astype(int)
    distinct = int(np.unique(leading).size)
    spread = float(np.std(order_of_magnitude))

    spans_enough = orders >= min_orders
    enough_digits = distinct >= min_distinct_leading
    not_assigned = spread >= min_order_spread

    if not spans_enough:
        reasons.append(f"spans only {orders:.2f} orders of magnitude (need >= {min_orders})")
    if not enough_digits:
        reasons.append(
            f"only {distinct} distinct leading digits occur (need >= {min_distinct_leading})"
        )
    if not not_assigned:
        reasons.append(
            f"magnitude barely varies (order spread {spread:.3f}); looks assigned or fixed-width"
        )

    applicable = spans_enough and enough_digits and not_assigned
    return ApplicabilityReport(applicable, orders, distinct, spread, reasons)


def is_applicable(values: ArrayLike) -> bool:
    """True when the data meets every Benford precondition."""
    return applicability_report(values).applicable


def assert_applicable(values: ArrayLike) -> None:
    """Raise ApplicabilityError if the data fails any precondition. The hard gate."""
    report = applicability_report(values)
    if not report.applicable:
        message = "data does not qualify for a Benford test: " + "; ".join(report.reasons)
        raise ApplicabilityError(message)
