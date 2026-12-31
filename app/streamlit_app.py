"""Benford's Law 101, interactive.

Four sections: a digit explorer, a fraud lab, an applicability check, and a diagnostic board.
Run with `make run` (uv run streamlit run app/streamlit_app.py). A departure is a screen that
says "investigate here", never proof of fraud, and a flag is withheld on data that fails the
applicability preconditions.
"""

from __future__ import annotations

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from src.data.applicability import applicability_report
from src.data.fabricate import PATTERNS, planted_ledger
from src.data.genuine import genuine_values, multiplicative_ledger
from src.data.non_applicable import (
    ages,
    assigned_ids,
    bounded_ratings,
    few_magnitudes,
    zip_codes,
)
from src.evaluation.detection import evaluate, screen
from src.tests.digit_tests import observed_for, uniform_distribution
from src.tests.expected import domain_for, expected_for
from src.visualisation import PALETTE

TEST_LABELS = {
    "first_digit": "First digit (1 to 9)",
    "first_two": "First two digits (10 to 99)",
    "second_digit": "Second digit (0 to 9)",
}


def benford_bar(
    test: str, observed: np.ndarray, *, title: str, show_uniform: bool = True
) -> go.Figure:
    domain = [int(d) for d in domain_for(test)]
    expected = expected_for(test)
    figure = go.Figure()
    figure.add_bar(x=domain, y=observed, name="observed", marker_color=PALETTE["observed"])
    figure.add_scatter(
        x=domain,
        y=expected,
        name="Benford's law",
        mode="lines+markers" if test != "first_two" else "lines",
        line={"color": PALETTE["benford"], "width": 3},
    )
    if show_uniform:
        figure.add_scatter(
            x=domain,
            y=uniform_distribution(test),
            name="uniform (naive guess)",
            mode="lines",
            line={"color": PALETTE["uniform"], "width": 2, "dash": "dash"},
        )
    figure.update_layout(
        title=title,
        xaxis_title=TEST_LABELS[test],
        yaxis_title="frequency",
        template="simple_white",
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02},
        margin={"l": 60, "r": 20, "t": 70, "b": 50},
    )
    return figure


def verdict_badge(flagged: bool, conformity: str) -> None:
    if flagged:
        st.error(f"Departure: {conformity}. A screen that says investigate, not proof of fraud.")
    else:
        st.success(f"Conforms: {conformity}. No departure to flag.")


def section_digit_explorer() -> None:
    st.header("1. Digit explorer")
    st.write(
        "Generate scale-spanning data and watch the leading digit land on Benford, not uniform."
    )
    columns = st.columns(2)
    n = columns[0].slider("how many values", 500, 50000, 10000, step=500)
    decades = columns[1].slider("orders of magnitude spanned", 1, 8, 6)
    values = genuine_values(n, seed=1, decades=decades)
    observed = observed_for(values, "first_digit")
    st.plotly_chart(
        benford_bar("first_digit", observed, title="Leading digit of scale-spanning data"),
        use_container_width=True,
    )
    result = evaluate(values, test="first_digit")
    st.metric("first-digit MAD", f"{result.mad:.4f}", help=f"conformity: {result.conformity}")
    st.caption(
        f"Digit 1 leads {observed[0]:.1%} of the time here; the uniform guess would be 11.1%."
    )


def section_fraud_lab() -> None:
    st.header("2. Fraud lab")
    st.write("Fabricate part of a ledger and watch the digit test and the diagnostics respond.")
    columns = st.columns(3)
    n_genuine = columns[0].slider("genuine rows", 500, 8000, 3000, step=100)
    n_fabricated = columns[1].slider("fabricated rows", 0, 8000, 2000, step=100)
    pattern = columns[2].selectbox("fabrication pattern", PATTERNS)
    test = st.radio("test", list(TEST_LABELS)[:2], format_func=TEST_LABELS.get, horizontal=True)

    ledger = planted_ledger(
        n_genuine=n_genuine, n_fabricated=max(n_fabricated, 0), seed=7, pattern=pattern
    )
    amounts = ledger["amount"].to_numpy()
    observed = observed_for(amounts, test)
    share = n_fabricated / max(n_genuine + n_fabricated, 1)
    st.plotly_chart(
        benford_bar(test, observed, title=f"{share:.0%} of the ledger is fabricated"),
        use_container_width=True,
    )
    result = evaluate(amounts, test=test)
    metrics = st.columns(3)
    metrics[0].metric("MAD", f"{result.mad:.4f}")
    metrics[1].metric("chi-square p", f"{result.p_value:.2e}")
    metrics[2].metric("conformity", result.conformity)
    verdict_badge(result.flagged, result.conformity)


def _named_datasets() -> dict[str, np.ndarray]:
    return {
        "genuine ledger (scale-spanning)": multiplicative_ledger(5000, seed=2),
        "assigned IDs (6-digit)": assigned_ids(5000),
        "zip codes": zip_codes(5000, seed=3),
        "ratings (1 to 5)": bounded_ratings(5000, seed=4),
        "adult ages": ages(5000, seed=5),
        "few magnitudes": few_magnitudes(5000, seed=6),
    }


def section_applicability() -> None:
    st.header("3. Applicability check")
    st.write("Before flagging anything, ask whether the data could ever follow Benford.")
    datasets = _named_datasets()
    choice = st.selectbox("dataset", list(datasets))
    values = datasets[choice]
    report = applicability_report(values)

    columns = st.columns(3)
    columns[0].metric("orders of magnitude", f"{report.orders_of_magnitude:.2f}")
    columns[1].metric("distinct leading digits", report.distinct_leading_digits)
    columns[2].metric("magnitude spread", f"{report.order_spread:.3f}")

    if report.applicable:
        st.success("Qualifies for a Benford test.")
    else:
        st.warning("Does not qualify: " + "; ".join(report.reasons))
    outcome = screen(values, test="first_two")
    st.caption(f"Gated screen verdict: {outcome.verdict}")


def section_diagnostic_board() -> None:
    st.header("4. Diagnostic board")
    st.write("First, second, and first-two-digit departures with their conformity verdict.")
    datasets = _named_datasets()
    choice = st.selectbox("dataset", list(datasets), key="board")
    values = datasets[choice]
    rows = []
    for test in TEST_LABELS:
        result = evaluate(values, test=test)
        rows.append(
            {
                "test": TEST_LABELS[test],
                "MAD": round(result.mad, 5),
                "conformity": result.conformity,
                "chi-square p": f"{result.p_value:.2e}",
                "flagged (raw)": "yes" if result.flagged else "no",
            }
        )
    st.table(rows)
    st.caption(
        "Raw flags ignore applicability. On non-applicable data these are false alarms, which is "
        "why the responsible screen checks preconditions first."
    )


def main() -> None:
    st.set_page_config(page_title="Benford's Law 101", page_icon="1", layout="wide")
    st.title("Benford's Law 101")
    st.caption(
        "Real numbers start with 1 far more often than with 9, and the ones that do not might be lying."
    )
    sections = {
        "Digit explorer": section_digit_explorer,
        "Fraud lab": section_fraud_lab,
        "Applicability check": section_applicability,
        "Diagnostic board": section_diagnostic_board,
    }
    choice = st.sidebar.radio("section", list(sections))
    sections[choice]()


if __name__ == "__main__":
    main()
