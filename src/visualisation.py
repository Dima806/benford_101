"""Shared plotting and output helpers.

One house style, a colourblind-validated palette, and savers that put every figure in
outputs/figures as a PNG and every table of numbers in outputs/data as JSON.
"""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from dataclasses import asdict, is_dataclass
from pathlib import Path
from typing import Any

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from numpy.typing import ArrayLike

OUTPUT_ROOT = Path("outputs")

# Light-surface slots from the validated data-viz palette (colourblind-checked).
PALETTE = {
    "observed": "#257de0",  # blue, categorical slot 1
    "genuine": "#257de0",
    "fabricated": "#dc3c3d",  # status critical red
    "benford": "#f47230",  # orange, the reference law
    "uniform": "#666666",  # secondary ink, the naive assumption
    "accent": "#00b894",  # aqua, categorical slot 3
    "good": "#0aac23",
    "warning": "#fbb315",
    "critical": "#dc3c3d",
    "ink": "#191919",
    "muted": "#666666",
    "grid": "#e7e7e7",
    "baseline": "#c2c2c2",
}


def use_house_style() -> None:
    """Apply readable defaults: large fonts, high dpi, tight bounding box, recessive grid."""
    mpl.rcParams.update(
        {
            "figure.figsize": (8.4, 5.2),
            "figure.dpi": 140,
            "savefig.dpi": 140,
            "savefig.bbox": "tight",
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "font.size": 13,
            "axes.titlesize": 15,
            "axes.titleweight": "bold",
            "axes.labelsize": 13,
            "axes.edgecolor": PALETTE["baseline"],
            "axes.linewidth": 1.0,
            "axes.grid": True,
            "axes.axisbelow": True,
            "grid.color": PALETTE["grid"],
            "grid.linewidth": 1.0,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "xtick.color": PALETTE["muted"],
            "ytick.color": PALETTE["muted"],
            "text.color": PALETTE["ink"],
            "axes.labelcolor": PALETTE["ink"],
            "legend.frameon": False,
            "legend.fontsize": 12,
        }
    )


def _ensure_dir(subdir: str) -> Path:
    path = OUTPUT_ROOT / subdir
    path.mkdir(parents=True, exist_ok=True)
    return path


def save_figure(fig: Figure, name: str, *, subdir: str = "figures") -> Path:
    """Write a figure to outputs/<subdir>/<name>.png and return the path."""
    path = _ensure_dir(subdir) / f"{name}.png"
    fig.savefig(path)
    return path


def _to_jsonable(value: Any) -> Any:
    if is_dataclass(value) and not isinstance(value, type):
        return _to_jsonable(asdict(value))
    if isinstance(value, np.ndarray):
        return [_to_jsonable(item) for item in value.tolist()]
    if isinstance(value, np.floating):
        return float(value)
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, np.bool_):
        return bool(value)
    if isinstance(value, Mapping):
        return {str(key): _to_jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_to_jsonable(item) for item in value]
    return value


def save_json(payload: Any, name: str, *, subdir: str = "data") -> Path:
    """Write any numbers-and-text payload to outputs/<subdir>/<name>.json and return the path."""
    path = _ensure_dir(subdir) / f"{name}.json"
    path.write_text(json.dumps(_to_jsonable(payload), indent=2), encoding="utf-8")
    return path


def _digit_ticks(ax: plt.Axes, domain: Sequence[int] | np.ndarray) -> None:
    positions = np.arange(len(domain))
    labels = [int(d) for d in domain]
    if len(domain) > 15:
        keep = [i for i, d in enumerate(labels) if d % 10 == 0]
        ax.set_xticks(positions[keep])
        ax.set_xticklabels([str(labels[i]) for i in keep])
    else:
        ax.set_xticks(positions)
        ax.set_xticklabels([str(d) for d in labels])


def bars_vs_benford(
    domain: Sequence[int] | np.ndarray,
    observed: ArrayLike,
    *,
    expected: ArrayLike,
    uniform: ArrayLike | None = None,
    title: str,
    xlabel: str,
    observed_label: str = "observed",
) -> Figure:
    """Observed frequencies as bars, Benford as a reference line, uniform as an optional guide."""
    use_house_style()
    observed = np.asarray(observed, dtype=float)
    expected = np.asarray(expected, dtype=float)
    positions = np.arange(len(domain))
    wide = len(domain) > 15

    fig, ax = plt.subplots()
    ax.bar(
        positions, observed, width=0.82, color=PALETTE["observed"], label=observed_label, zorder=2
    )
    ax.plot(
        positions,
        expected,
        color=PALETTE["benford"],
        marker="" if wide else "o",
        markersize=6,
        linewidth=2.4,
        label="Benford's law",
        zorder=3,
    )
    if uniform is not None:
        ax.plot(
            positions,
            np.asarray(uniform, dtype=float),
            color=PALETTE["uniform"],
            linestyle="--",
            linewidth=1.6,
            label="uniform (the naive guess)",
            zorder=3,
        )
    _digit_ticks(ax, domain)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("frequency")
    ax.set_title(title)
    ax.margins(x=0.01)
    ax.legend()
    fig.tight_layout()
    return fig


def grouped_bars(
    domain: Sequence[int] | np.ndarray,
    series: Mapping[str, ArrayLike],
    *,
    expected: ArrayLike,
    title: str,
    xlabel: str,
) -> Figure:
    """Two or three observed distributions side by side against the Benford reference line."""
    use_house_style()
    expected = np.asarray(expected, dtype=float)
    positions = np.arange(len(domain))
    colours = [PALETTE["genuine"], PALETTE["fabricated"], PALETTE["accent"]]
    width = 0.82 / max(len(series), 1)

    fig, ax = plt.subplots()
    for index, (label, freq) in enumerate(series.items()):
        offset = (index - (len(series) - 1) / 2.0) * width
        ax.bar(
            positions + offset,
            np.asarray(freq, dtype=float),
            width=width,
            color=colours[index % len(colours)],
            label=label,
            zorder=2,
        )
    ax.plot(
        positions,
        expected,
        color=PALETTE["benford"],
        marker="o",
        markersize=6,
        linewidth=2.4,
        label="Benford's law",
        zorder=3,
    )
    _digit_ticks(ax, domain)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("frequency")
    ax.set_title(title)
    ax.margins(x=0.01)
    ax.legend()
    fig.tight_layout()
    return fig


def rates_figure(rates: Mapping[str, float], *, title: str) -> Figure:
    """Horizontal bars for a set of named rates in [0, 1]; good is green, bad is red."""
    use_house_style()
    labels = list(rates.keys())
    values = [float(rates[label]) for label in labels]
    positions = np.arange(len(labels))
    colours = [PALETTE["good"] if "catch" in label else PALETTE["critical"] for label in labels]

    fig, ax = plt.subplots(figsize=(8.4, 0.9 * len(labels) + 1.6))
    ax.barh(positions, values, color=colours, zorder=2, height=0.62)
    ax.set_yticks(positions)
    ax.set_yticklabels(labels)
    ax.invert_yaxis()
    ax.set_xlim(0.0, 1.0)
    ax.set_xlabel("rate")
    ax.set_title(title)
    ax.grid(axis="x")
    ax.grid(axis="y", visible=False)
    for position, value in zip(positions.tolist(), values, strict=True):
        ax.text(
            min(value + 0.02, 0.96), position, f"{value:.0%}", va="center", color=PALETTE["ink"]
        )
    fig.tight_layout()
    return fig
