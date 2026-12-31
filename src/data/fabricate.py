"""Fabricated and tampered rows, each carrying a known fraud label.

The patterns follow documented human behaviour: invented "random" numbers come out too
uniform in their leading digits; padded figures are nudged just under an approval threshold;
lazy fabrication reuses round numbers.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.data.genuine import multiplicative_ledger

PATTERNS = ("uniform_digits", "threshold", "rounded")


def fabricate_values(
    n: int,
    *,
    seed: int,
    pattern: str = "uniform_digits",
    threshold: float = 1000.0,
    low_exp: int = 2,
    high_exp: int = 6,
) -> np.ndarray:
    """Invented amounts for one fabrication pattern. Leading digits deviate from Benford."""
    rng = np.random.default_rng(seed)
    if pattern == "uniform_digits":
        # A person typing "random" figures spreads the leading digit almost uniformly.
        lead = rng.integers(1, 10, size=n)
        fraction = rng.random(size=n)
        exponent = rng.integers(low_exp, high_exp, size=n)
        values = (lead + fraction) * 10.0**exponent
    elif pattern == "threshold":
        # Amounts padded to sit just under one of a few approval limits.
        limits = threshold * np.array([1.0, 5.0, 10.0])
        chosen = rng.choice(limits, size=n)
        values = chosen * (1.0 - rng.uniform(0.0, 0.02, size=n))
    elif pattern == "rounded":
        # Genuine-looking magnitudes rounded to one significant figure. The first digit stays
        # Benford-like, so the first-digit test is fooled, but every second digit becomes 0, so
        # the first-two-digits and second-digit tests light up. The round-number tell.
        base = multiplicative_ledger(n, seed=seed)
        exponent = np.floor(np.log10(base))
        lead = np.floor(base / 10.0**exponent)
        values = lead * 10.0**exponent
    else:
        message = f"unknown fabrication pattern: {pattern!r} (expected one of {PATTERNS})"
        raise ValueError(message)
    return np.round(values, 2)


def planted_ledger(
    *,
    n_genuine: int,
    n_fabricated: int,
    seed: int,
    pattern: str = "uniform_digits",
    threshold: float = 1000.0,
) -> pd.DataFrame:
    """A shuffled ledger of genuine and fabricated rows with a boolean `fabricated` label."""
    genuine = multiplicative_ledger(n_genuine, seed=seed)
    fabricated = fabricate_values(
        n_fabricated, seed=seed + 1, pattern=pattern, threshold=threshold
    )
    amount = np.concatenate([genuine, fabricated])
    fabricated_label = np.concatenate(
        [np.zeros(n_genuine, dtype=bool), np.ones(n_fabricated, dtype=bool)]
    )
    source = np.array(["genuine"] * n_genuine + ["fabricated"] * n_fabricated)
    frame = pd.DataFrame({"amount": amount, "fabricated": fabricated_label, "source": source})
    return frame.sample(frac=1.0, random_state=seed).reset_index(drop=True)
