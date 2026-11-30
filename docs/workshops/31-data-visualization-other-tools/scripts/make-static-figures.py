"""Static-mode figures in plotnine and matplotlib + SciencePlots.

    python scripts/make-static-figures.py

Input:  data/ohiovowels.csv (from the `vowels` package; see data/README.md)
Output: figures/static-plotnine.{svg,png}
        figures/static-science.{svg,png}

The R script draws the ggplot2 version. This script draws the same
Lobanov-normalised panel twice, once with the grammar in Python and once with
a journal style pack on top of matplotlib.
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.font_manager import FontProperties, fontManager
from matplotlib.patches import Ellipse

HERE = Path(__file__).resolve().parent
WORKSHOP = HERE.parent
FIGURES = WORKSHOP / "figures"
DATA = WORKSHOP / "data" / "ohiovowels.csv"
FONT_DIR = WORKSHOP.parent.parent / "stylesheets" / "fonts"

UZK_BLUE = "#005176"
UZK_CORAL = "#ea564f"
UZK_MUTED = "#547685"
SPEAKERS = ["JOHG09", "OHDMTV_M"]
COLORS = dict(zip(SPEAKERS, [UZK_BLUE, UZK_CORAL]))


def register_fonts() -> None:
    for weight in (400, 500, 700):
        path = FONT_DIR / f"AlbertSans-{weight}.ttf"
        if path.exists():
            fontManager.addfont(str(path))


def load_normalised() -> pd.DataFrame:
    df = pd.read_csv(DATA)
    for col in ("F1", "F2"):
        df[f"{col}z"] = df.groupby("speaker")[col].transform(
            lambda s: (s - s.mean()) / s.std(ddof=1)
        )
    df["speaker"] = pd.Categorical(df["speaker"], categories=SPEAKERS)
    return df


def plot_plotnine(df: pd.DataFrame) -> None:
    from plotnine import (
        aes,
        element_blank,
        element_text,
        geom_point,
        ggplot,
        labs,
        scale_colour_manual,
        scale_x_reverse,
        scale_y_reverse,
        stat_ellipse,
        theme,
        theme_minimal,
    )

    plot = (
        ggplot(df, aes(x="F2z", y="F1z", colour="speaker"))
        + geom_point(size=1.4, alpha=0.55, stroke=0)
        + stat_ellipse(level=0.68, size=0.5, show_legend=False)
        + scale_x_reverse()
        + scale_y_reverse()
        + scale_colour_manual(values=[UZK_BLUE, UZK_CORAL])
        + labs(
            x="F2 (z)",
            y="F1 (z)",
            colour=None,
            title="Same grammar, Python",
            subtitle="Lobanov-normalised formants in plotnine",
        )
        + theme_minimal(base_family="Albert Sans", base_size=12)
        + theme(
            panel_grid_minor=element_blank(),
            plot_title=element_text(ha="left", weight="bold"),
            plot_subtitle=element_text(colour=UZK_MUTED, size=9),
            legend_position="bottom",
        )
    )

    for ext in ("svg", "png"):
        path = FIGURES / f"static-plotnine.{ext}"
        plot.save(path, width=5.2, height=4.2, dpi=220, verbose=False)
        print(f"Wrote {path.relative_to(WORKSHOP)}")


def add_ellipse(
    ax: plt.Axes,
    x: np.ndarray,
    y: np.ndarray,
    color: str,
    level: float = 0.68,
) -> None:
    """Draw the `level` ellipse of a bivariate normal, as stat_ellipse() does.

    For two degrees of freedom the chi-square quantile has a closed form,
    so no scipy import is needed: ppf(p, 2) = -2 * log(1 - p).
    """
    cov = np.cov(x, y)
    vals, vecs = np.linalg.eigh(cov)
    order = vals.argsort()[::-1]
    vals, vecs = vals[order], vecs[:, order]
    angle = np.degrees(np.arctan2(*vecs[:, 0][::-1]))
    # 0.68 -> scale 1.51; the 1-SD ellipse (scale 1) covers only ~39%.
    scale = np.sqrt(-2.0 * np.log(1.0 - level))
    width, height = 2 * scale * np.sqrt(vals)
    ax.add_patch(
        Ellipse(
            (x.mean(), y.mean()),
            width,
            height,
            angle=angle,
            fill=False,
            edgecolor=color,
            linewidth=1.0,
        )
    )


def plot_science(df: pd.DataFrame) -> None:
    import scienceplots  # noqa: F401  (registers the styles)

    mpl.rcParams.update(mpl.rcParamsDefault)
    plt.style.use(["science", "no-latex"])
    mpl.rcParams["text.usetex"] = False

    fig, ax = plt.subplots(figsize=(5.2, 4.2), dpi=220)
    for speaker in SPEAKERS:
        part = df[df["speaker"] == speaker]
        ax.scatter(
            part["F2z"],
            part["F1z"],
            s=9,
            alpha=0.55,
            color=COLORS[speaker],
            linewidths=0,
            label=speaker,
        )
        add_ellipse(
            ax,
            part["F2z"].to_numpy(),
            part["F1z"].to_numpy(),
            COLORS[speaker],
        )

    ax.invert_xaxis()
    ax.invert_yaxis()
    ax.set_xlabel("F2 (z)")
    ax.set_ylabel("F1 (z)")
    ax.set_title("Same data, journal style", loc="left", fontweight="bold")
    ax.legend(frameon=False, loc="lower left")
    fig.text(
        0.99,
        0.005,
        "matplotlib + SciencePlots",
        ha="right",
        va="bottom",
        fontsize=7,
        color=UZK_MUTED,
    )
    fig.tight_layout()

    for ext in ("svg", "png"):
        path = FIGURES / f"static-science.{ext}"
        fig.savefig(path)
        print(f"Wrote {path.relative_to(WORKSHOP)}")
    plt.close(fig)


def main() -> None:
    if not DATA.exists():
        sys.exit(f"Missing {DATA}; run Rscript scripts/prepare-open-data.R first.")
    FIGURES.mkdir(exist_ok=True)
    register_fonts()
    df = load_normalised()
    plot_plotnine(df)
    plot_science(df)


if __name__ == "__main__":
    main()
