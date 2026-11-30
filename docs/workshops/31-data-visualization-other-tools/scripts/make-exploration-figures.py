"""Exploration-mode figures and widgets from the open lexical-decision data.

    python scripts/make-exploration-figures.py

Input:  data/lexdec.csv (languageR::lexdec; see data/README.md)
Output: figures/explore-dist.{png,svg}
        figures/explore-spaghetti.{png,svg}
        figures/explore-units.{png,svg}
        figures/explore-letsplot.png
        widgets/lexdec-plotly.html
        widgets/lexdec-bokeh.html

RT is stored on the log scale (log ms); the figures convert to milliseconds.
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib.font_manager import fontManager
from scipy import stats

HERE = Path(__file__).resolve().parent
WORKSHOP = HERE.parent
FIGURES = WORKSHOP / "figures"
WIDGETS = WORKSHOP / "widgets"
DATA = WORKSHOP / "data" / "lexdec.csv"
FONT_DIR = WORKSHOP.parent.parent / "stylesheets" / "fonts"

UZK_BLUE = "#005176"
UZK_CORAL = "#ea564f"
UZK_MUTED = "#547685"


def register_fonts() -> None:
    for weight in (400, 500, 700):
        path = FONT_DIR / f"AlbertSans-{weight}.ttf"
        if path.exists():
            fontManager.addfont(str(path))


def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA)
    df["RT_ms"] = np.exp(df["RT"])
    df["log_RT"] = df["RT"]
    return df


def style() -> None:
    mpl.rcParams.update(mpl.rcParamsDefault)
    sns.set_theme(style="whitegrid", context="notebook")
    mpl.rcParams.update(
        {
            "font.family": "Albert Sans",
            "axes.edgecolor": "#c9d2d6",
            "axes.labelcolor": "#333333",
            "axes.titlesize": 11,
            "figure.dpi": 110,
        }
    )


def plot_distribution(df: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.8), dpi=220)

    sns.histplot(df["RT_ms"], bins=45, color=UZK_BLUE, alpha=0.75, ax=axes[0])
    axes[0].axvline(df["RT_ms"].median(), color=UZK_CORAL, linewidth=1.4)
    axes[0].set_title("Reaction time (ms)", loc="left", fontweight="bold")
    axes[0].set_xlabel("RT (ms)")
    axes[0].set_ylabel("trials")

    sns.histplot(
        df["log_RT"], bins=45, color=UZK_BLUE, alpha=0.75, kde=True, ax=axes[1]
    )
    axes[1].axvline(df["log_RT"].median(), color=UZK_CORAL, linewidth=1.4)
    axes[1].set_title("log reaction time", loc="left", fontweight="bold")
    axes[1].set_xlabel("log RT (log ms)")
    axes[1].set_ylabel("")

    fig.text(
        0.99,
        0.005,
        f"languageR::lexdec - {len(df):,} trials, {df['Subject'].nunique()} subjects, "
        f"{df['Word'].nunique()} words",
        ha="right",
        va="bottom",
        fontsize=7,
        color=UZK_MUTED,
    )
    fig.tight_layout()
    for ext in ("png", "svg"):
        path = FIGURES / f"explore-dist.{ext}"
        fig.savefig(path)
        print(f"Wrote {path.relative_to(WORKSHOP)}")
    plt.close(fig)


def plot_spaghetti(df: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(6.6, 4.3), dpi=220)

    sns.scatterplot(
        data=df,
        x="Frequency",
        y="RT_ms",
        color="#b8c4ca",
        alpha=0.55,
        s=14,
        linewidth=0,
        ax=ax,
    )

    x_grid = np.linspace(df["Frequency"].min(), df["Frequency"].max(), 50)
    for subject, part in df.groupby("Subject"):
        if len(part) < 8:
            continue
        slope, intercept = np.polyfit(part["Frequency"], part["RT_ms"], 1)
        ax.plot(x_grid, intercept + slope * x_grid, color=UZK_BLUE, alpha=0.25, linewidth=0.8)

    slope, intercept = np.polyfit(df["Frequency"], df["RT_ms"], 1)
    ax.plot(x_grid, intercept + slope * x_grid, color=UZK_CORAL, linewidth=2.2)
    ax.set_xlabel("log word frequency")
    ax.set_ylabel("RT (ms)")
    ax.set_title(
        "Most subjects slope the same way", loc="left", fontweight="bold"
    )
    fig.text(
        0.99,
        0.005,
        "thin lines: per-subject OLS; thick line: pooled slope",
        ha="right",
        va="bottom",
        fontsize=7,
        color=UZK_MUTED,
    )
    fig.tight_layout()
    for ext in ("png", "svg"):
        path = FIGURES / f"explore-spaghetti.{ext}"
        fig.savefig(path)
        print(f"Wrote {path.relative_to(WORKSHOP)}")
    plt.close(fig)


def plot_units(df: pd.DataFrame) -> tuple[float, float]:
    """High vs low frequency, with the interval on trials and on subjects."""
    cutoff = df["Frequency"].median()
    df = df.assign(band=np.where(df["Frequency"] >= cutoff, "high", "low"))

    # Trial-level difference with a pooled t interval.
    hi = df.loc[df["band"] == "high", "RT_ms"]
    lo = df.loc[df["band"] == "low", "RT_ms"]
    diff_trial = hi.mean() - lo.mean()
    se_trial = np.sqrt(hi.var(ddof=1) / len(hi) + lo.var(ddof=1) / len(lo))
    ci_trial = stats.t.ppf(0.975, len(hi) + len(lo) - 2) * se_trial

    # Subject-level: one difference per subject, then a t interval on 21 means.
    per_subject = (
        df.groupby(["Subject", "band"])["RT_ms"].mean().unstack("band").dropna()
    )
    diffs = per_subject["high"] - per_subject["low"]
    ci_subject = stats.t.ppf(0.975, len(diffs) - 1) * diffs.std(ddof=1) / np.sqrt(
        len(diffs)
    )

    fig, ax = plt.subplots(figsize=(6.2, 3.6), dpi=220)
    ys = [0, 1]
    ax.errorbar(
        [diff_trial, diffs.mean()],
        ys,
        xerr=[ci_trial, ci_subject],
        fmt="o",
        color=UZK_BLUE,
        ecolor=UZK_CORAL,
        elinewidth=2,
        capsize=4,
        markersize=7,
    )
    ax.set_yticks(ys, ["trials", "subjects"])
    ax.axvline(0, color="#999999", linewidth=1)
    ax.set_xlabel("high-frequency minus low-frequency RT (ms)")
    ax.set_title("Same contrast, two intervals", loc="left", fontweight="bold")
    ax.text(
        diff_trial,
        -0.18,
        f"±{ci_trial:.1f} ms",
        ha="center",
        va="top",
        fontsize=8,
        color=UZK_MUTED,
    )
    ax.text(
        diffs.mean(),
        1.18,
        f"±{ci_subject:.1f} ms",
        ha="center",
        va="bottom",
        fontsize=8,
        color=UZK_MUTED,
    )
    ax.set_ylim(-0.5, 1.5)
    fig.tight_layout()
    for ext in ("png", "svg"):
        path = FIGURES / f"explore-units.{ext}"
        fig.savefig(path)
        print(f"Wrote {path.relative_to(WORKSHOP)}")
    plt.close(fig)
    return ci_trial, ci_subject


def plot_letsplot(df: pd.DataFrame) -> None:
    from lets_plot import (
        LetsPlot,
        aes,
        geom_point,
        geom_smooth,
        ggplot,
        ggsave,
        ggsize,
        ggtitle,
        labs,
        scale_color_manual,
        theme_minimal,
    )

    LetsPlot.setup_html()
    plot = (
        ggplot(df, aes(x="Frequency", y="RT_ms", color="Class"))
        + geom_point(size=1.6, alpha=0.45)
        + geom_smooth(method="lm", se=False, size=1)
        + scale_color_manual(values=[UZK_BLUE, UZK_CORAL])
        + labs(x="log word frequency", y="RT (ms)")
        + ggtitle("Lets-Plot: the same grammar, another engine")
        + ggsize(620, 400)
        + theme_minimal()
    )
    path = FIGURES / "explore-letsplot.png"
    ggsave(plot, str(path), w=6.2, h=4.0, dpi=220)
    print(f"Wrote {path.relative_to(WORKSHOP)}")


def write_widgets(df: pd.DataFrame) -> None:
    WIDGETS.mkdir(exist_ok=True)

    import plotly.express as px

    fig = px.scatter(
        df,
        x="Frequency",
        y="RT_ms",
        color="Class",
        hover_data=["Word", "Subject", "Length"],
        color_discrete_sequence=[UZK_BLUE, UZK_CORAL],
        labels={"Frequency": "log word frequency", "RT_ms": "RT (ms)"},
        title="Hover a point: which word, which subject?",
    )
    fig.update_traces(marker=dict(size=6, opacity=0.6, line=dict(width=0)))
    fig.update_layout(template="simple_white", font=dict(family="Albert Sans"))
    plotly_path = WIDGETS / "lexdec-plotly.html"
    fig.write_html(plotly_path, include_plotlyjs=True, full_html=True)
    print(f"Wrote {plotly_path.relative_to(WORKSHOP)}")

    from bokeh.models import ColumnDataSource, HoverTool
    from bokeh.plotting import figure, save
    from bokeh.resources import INLINE

    source = ColumnDataSource(
        df[["Frequency", "RT_ms", "Word", "Subject", "Class"]].rename(
            columns={"Frequency": "frequency", "RT_ms": "rt"}
        )
    )
    p = figure(
        width=680,
        height=420,
        title="Bokeh: linked hover, no notebook required",
        x_axis_label="log word frequency",
        y_axis_label="RT (ms)",
        tools="pan,wheel_zoom,box_zoom,reset",
    )
    p.scatter("frequency", "rt", source=source, size=6, alpha=0.55, color=UZK_BLUE)
    p.add_tools(
        HoverTool(
            tooltips=[
                ("word", "@Word"),
                ("subject", "@Subject"),
                ("class", "@Class"),
                ("RT", "@rt{0} ms"),
            ]
        )
    )
    bokeh_path = WIDGETS / "lexdec-bokeh.html"
    save(p, filename=str(bokeh_path), resources=INLINE, title="lexdec")
    print(f"Wrote {bokeh_path.relative_to(WORKSHOP)}")


def main() -> None:
    if not DATA.exists():
        sys.exit(f"Missing {DATA}; run Rscript scripts/prepare-open-data.R first.")
    FIGURES.mkdir(exist_ok=True)
    register_fonts()
    style()
    df = load_data()
    plot_distribution(df)
    plot_spaghetti(df)
    ci_trial, ci_subject = plot_units(df)
    print(f"Trial-level CI: +/-{ci_trial:.1f} ms; subject-level CI: +/-{ci_subject:.1f} ms")
    print(f"Median RT: {df['RT_ms'].median():.0f} ms")
    plot_letsplot(df)
    write_widgets(df)


if __name__ == "__main__":
    main()
