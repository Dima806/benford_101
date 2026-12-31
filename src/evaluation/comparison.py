"""The arena: score the leading-digit tests two-sided against the planted labels.

Catch-rate measures power on ledgers that contain planted fabrication. False-alarm-rate measures
the danger on honest data that never qualified for a Benford test, ungated (the mistake) and
gated (the fix). Run as `python -m src.evaluation.comparison`; writes JSON and a figure to outputs/.
"""

from __future__ import annotations

import numpy as np

from src.config import Settings, load_settings
from src.data.fabricate import fabricate_values
from src.data.genuine import multiplicative_ledger
from src.data.non_applicable import (
    ages,
    assigned_ids,
    bounded_ratings,
    few_magnitudes,
    zip_codes,
)
from src.evaluation.detection import catch_rate, false_alarm_rate, flag_rate
from src.visualisation import rates_figure, save_figure, save_json

TESTS = ("first_digit", "first_two")
HONEST_KINDS = ("zip codes", "ratings (1 to 5)", "adult ages", "few magnitudes", "assigned IDs")


def doctored_block(block_size: int, fraction: float, seed: int) -> np.ndarray:
    """A ledger of genuine figures with a planted block of fabricated ones."""
    n_fabricated = int(round(block_size * fraction))
    n_genuine = block_size - n_fabricated
    genuine = multiplicative_ledger(n_genuine, seed=seed)
    fabricated = fabricate_values(n_fabricated, seed=seed + 1, pattern="uniform_digits")
    return np.concatenate([genuine, fabricated])


def honest_block(kind: str, block_size: int, seed: int) -> np.ndarray:
    """One honest, non-applicable column of the requested kind."""
    if kind == "zip codes":
        return zip_codes(block_size, seed=seed)
    if kind == "ratings (1 to 5)":
        return bounded_ratings(block_size, seed=seed)
    if kind == "adult ages":
        return ages(block_size, seed=seed)
    if kind == "few magnitudes":
        return few_magnitudes(block_size, seed=seed)
    return assigned_ids(block_size)


def run_arena(settings: Settings) -> dict:
    """Compute the two-sided rates for every test and return a JSON-ready result."""
    block_size = settings.arena.block_size
    n_trials = settings.arena.n_trials
    fraction = settings.arena.fabricated_fraction
    alpha = settings.diagnostics.alpha
    base = settings.seed

    doctored = [doctored_block(block_size, fraction, base + 5 * i) for i in range(n_trials)]
    clean = [multiplicative_ledger(block_size, seed=base + 5 * i + 3) for i in range(n_trials)]
    honest = [honest_block(HONEST_KINDS[i % 5], block_size, base + 7 * i) for i in range(n_trials)]

    tests: dict[str, dict[str, float]] = {}
    for test in TESTS:
        tests[test] = {
            "catch_rate": catch_rate(doctored, test=test, alpha=alpha),
            "false_positive_genuine": flag_rate(clean, test=test, alpha=alpha, gated=False),
            "false_alarm_ungated": false_alarm_rate(honest, test=test, alpha=alpha, gated=False),
            "false_alarm_gated": false_alarm_rate(honest, test=test, alpha=alpha, gated=True),
        }

    per_category: dict[str, dict[str, float]] = {}
    for kind in HONEST_KINDS:
        blocks = [honest_block(kind, block_size, base + 11 * i) for i in range(n_trials // 5)]
        per_category[kind] = {
            "ungated": false_alarm_rate(blocks, test="first_two", alpha=alpha, gated=False),
            "gated": false_alarm_rate(blocks, test="first_two", alpha=alpha, gated=True),
        }

    return {
        "settings": {
            "block_size": block_size,
            "n_trials": n_trials,
            "fabricated_fraction": fraction,
            "alpha": alpha,
            "seed": base,
        },
        "tests": tests,
        "per_category_first_two_ungated_vs_gated": per_category,
    }


def _print_table(result: dict) -> None:
    print("\nBenford arena: two-sided scoring against planted labels")
    print("-" * 64)
    header = f"{'test':<14}{'catch':>10}{'false+ (gen)':>16}{'false-alarm':>14}{'gated':>8}"
    print(header)
    for test, rates in result["tests"].items():
        print(
            f"{test:<14}"
            f"{rates['catch_rate']:>10.0%}"
            f"{rates['false_positive_genuine']:>16.0%}"
            f"{rates['false_alarm_ungated']:>14.0%}"
            f"{rates['false_alarm_gated']:>8.0%}"
        )
    print("-" * 64)
    print("catch: fabrication caught. false-alarm: honest non-applicable data wrongly flagged.")
    print("gated: the same non-applicable data after the applicability gate (the fix).\n")


def main() -> None:
    settings = load_settings()
    result = run_arena(settings)
    _print_table(result)

    headline = result["tests"]["first_two"]
    figure = rates_figure(
        {
            "catch-rate (fabrication)": headline["catch_rate"],
            "false-alarm (non-applicable, ungated)": headline["false_alarm_ungated"],
            "false-alarm (non-applicable, gated)": headline["false_alarm_gated"],
        },
        title="First-two-digits screen: power and danger, side by side",
    )
    json_path = save_json(result, "arena")
    figure_path = save_figure(figure, "arena_rates")
    print(f"wrote {json_path}")
    print(f"wrote {figure_path}")


if __name__ == "__main__":
    main()
