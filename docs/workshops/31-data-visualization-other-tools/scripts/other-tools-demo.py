"""Rebuild one ggplot2 figure in matplotlib, seaborn, and plotnine.

Workshop 31 - Data Visualization with Other Tools

The running example is the simulated F0 data from Workshop 30. Each speaker
produced three conditions; the figure shows the per-speaker means (thin grey
lines) and the condition means with 95% confidence intervals.

The three versions make the same decisions in three ways: artists on axes
(matplotlib), a statistical API (seaborn), and the grammar of graphics
(plotnine). The figure should look nearly the same; the code should not.

Run from this folder:

    python scripts/other-tools-demo.py

The script needs pandas, numpy, matplotlib, seaborn, scipy, and plotnine. It
reads the CSV from the ggplot2 workshop folder by default and writes PNG and
SVG files to figures/.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotnine
import seaborn as sns
from plotnine import (
    aes,
    element_blank,
    element_text,
    geom_line,
    geom_point,
    geom_pointrange,
    ggplot,
    ggsave,
    labs,
    scale_x_discrete,
    theme,
    theme_minimal,
)
from scipy import stats

HERE = Path(__file__).resolve().parent
WORKSHOP = HERE.parent
DEFAULT_DATA = WORKSHOP.parent / "30-data-visualization-ggplot2" / "data" / "prominence_trials.csv"
DEFAULT_OUT = WORKSHOP / "figures"

# University of Cologne colours, matching the ggplot2 workshop theme.
UZK_BLUE = "#005176"
UZK_CORAL = "#ea564f"
UZK_MUTED = "#547685"

CONDITIONS = ["plain", "focus", "contrast"]


def load_trials(path: Path) -> pd.DataFrame:
    """Read the trial data and check the columns the figures rely on."""
    trials = pd.read_csv(path)
    required = {"speaker", "condition", "f0_peak"}
    missing = required.difference(trials.columns)
    if missing:
        sys.exit(f"{path} is missing columns: {', '.join(sorted(missing))}")
    trials["condition"] = pd.Categorical(
        trials["condition"], categories=CONDITIONS, ordered=True
    )
    return trials


def style_axis(ax: plt.Axes) -> None:
    """Apply the same minimal styling in both libraries."""
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#e5e5e5", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.set_ylabel("F0 peak (Hz)")
    ax.set_xlabel("")


def speaker_means(trials: pd.DataFrame) -> pd.DataFrame:
    """One row per speaker, one column per condition."""
    return (
        trials.groupby(["speaker", "condition"], observed=True)["f0_peak"]
        .mean()
        .unstack("condition")
    )


def speaker_long(trials: pd.DataFrame) -> pd.DataFrame:
    """One row per speaker and condition, with the condition order kept."""
    long = (
        speaker_means(trials)
        .reset_index()
        .melt(id_vars="speaker", var_name="condition", value_name="f0_peak")
    )
    long["condition"] = pd.Categorical(
        long["condition"], categories=CONDITIONS, ordered=True
    )
    return long


def plot_matplotlib(trials: pd.DataFrame, out: Path) -> Path:
    """A dot-and-interval plot built from first principles."""
    means = speaker_means(trials)
    # The unit of analysis is the speaker, not the trial: average within
    # speaker first, then put the interval on those 24 means.
    condition_means = means.mean()
    n = means.notna().sum()
    ci = stats.t.ppf(0.975, n - 1) * means.std(ddof=1) / np.sqrt(n)

    fig, ax = plt.subplots(figsize=(6.4, 4.2), dpi=200)

    # One line per speaker: this is the within-speaker design the reader needs.
    x = range(len(CONDITIONS))
    for _, row in means.iterrows():
        ax.plot(
            x,
            [row[c] for c in CONDITIONS],
            color="#b8c4ca",
            linewidth=0.7,
            marker="o",
            markersize=2,
            zorder=1,
        )

    # Condition means on top, with 95% t intervals on the speaker means.
    ax.errorbar(
        x,
        condition_means,
        yerr=ci,
        fmt="o",
        color=UZK_BLUE,
        ecolor=UZK_CORAL,
        elinewidth=1.6,
        capsize=4,
        markersize=7,
        zorder=3,
    )
    ax.set_xticks(x, CONDITIONS)
    ax.set_title(
        "F0 peak by condition (95% CI over speakers)",
        loc="left",
        fontweight="bold",
        color=UZK_BLUE,
    )
    style_axis(ax)
    fig.tight_layout()

    path = out / "other-tools-matplotlib.png"
    fig.savefig(path)
    fig.savefig(path.with_suffix(".svg"))
    plt.close(fig)
    return path


def plot_seaborn(trials: pd.DataFrame, out: Path) -> Path:
    """The same figure in seaborn's high-level API."""
    # Aggregate first: seaborn's units= draws one path per unit per x value,
    # so the raw trials would connect within-speaker noise across conditions.
    long = speaker_long(trials)

    sns.set_theme(style="whitegrid", context="notebook")
    mpl.rcParams.update(
        {
            "axes.edgecolor": "#c9d2d6",
            "axes.labelcolor": "#333333",
            "font.size": 10,
        }
    )

    fig, ax = plt.subplots(figsize=(6.4, 4.2), dpi=200)

    sns.lineplot(
        data=long,
        x="condition",
        y="f0_peak",
        units="speaker",
        estimator=None,
        color="#b8c4ca",
        linewidth=0.7,
        marker="o",
        markersize=2,
        legend=False,
        ax=ax,
    )
    sns.pointplot(
        data=long,
        x="condition",
        y="f0_peak",
        order=CONDITIONS,
        errorbar=("ci", 95),
        units="speaker",
        n_boot=2000,
        seed=0,
        color=UZK_BLUE,
        linestyle="none",
        capsize=0.15,
        err_kws={"color": UZK_CORAL, "linewidth": 1.6},
        ax=ax,
    )
    ax.set_title(
        "F0 peak by condition (95% CI over speakers)",
        loc="left",
        fontweight="bold",
        color=UZK_BLUE,
    )
    style_axis(ax)
    ax.set_xlabel("")
    fig.tight_layout()

    path = out / "other-tools-seaborn.png"
    fig.savefig(path)
    plt.close(fig)
    return path


def plot_plotnine(trials: pd.DataFrame, out: Path) -> Path:
    """The same figure as a grammar, in Python."""
    means = speaker_means(trials)
    condition_means = means.mean()
    n = means.notna().sum()
    ci = stats.t.ppf(0.975, n - 1) * means.std(ddof=1) / np.sqrt(n)

    summary = pd.DataFrame(
        {
            "condition": CONDITIONS,
            "mean": condition_means.reindex(CONDITIONS).to_numpy(),
            "lo": (condition_means - ci).reindex(CONDITIONS).to_numpy(),
            "hi": (condition_means + ci).reindex(CONDITIONS).to_numpy(),
        }
    )

    plot = (
        ggplot()
        + geom_line(
            speaker_long(trials),
            aes(x="condition", y="f0_peak", group="speaker"),
            colour="#b8c4ca",
            size=0.35,
        )
        + geom_point(
            speaker_long(trials),
            aes(x="condition", y="f0_peak"),
            colour="#b8c4ca",
            size=0.6,
        )
        + geom_pointrange(
            summary,
            aes(x="condition", y="mean", ymin="lo", ymax="hi"),
            colour=UZK_BLUE,
            size=0.6,
            fatten=4,
        )
        + scale_x_discrete(limits=CONDITIONS, expand=(0.2, 0.2))
        + labs(
            x="",
            y="F0 peak (Hz)",
            title="F0 peak by condition (95% CI over speakers)",
        )
        + theme_minimal(base_size=11)
        + theme(
            panel_grid_minor=element_blank(),
            panel_grid_major_x=element_blank(),
            plot_title=element_text(ha="left", weight="bold", colour=UZK_BLUE),
        )
    )

    path = out / "other-tools-plotnine.png"
    ggsave(plot, filename=path, width=6.4, height=4.2, dpi=200, verbose=False)
    ggsave(
        plot,
        filename=path.with_suffix(".svg"),
        width=6.4,
        height=4.2,
        verbose=False,
    )
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--outdir", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()

    if not args.data.exists():
        sys.exit(f"Data file not found: {args.data}\nRun with --data PATH.")
    args.outdir.mkdir(parents=True, exist_ok=True)

    trials = load_trials(args.data)
    written = [
        plot_matplotlib(trials, args.outdir),
        plot_seaborn(trials, args.outdir),
        plot_plotnine(trials, args.outdir),
    ]

    print(f"Read {len(trials)} trials from {args.data}")
    print(
        f"pandas {pd.__version__} | matplotlib {mpl.__version__} | "
        f"seaborn {sns.__version__} | plotnine {plotnine.__version__}"
    )
    for path in written:
        print(f"Wrote {path.relative_to(WORKSHOP)}")


if __name__ == "__main__":
    main()
