"""High-throughput figures: 480k audio samples and a 1.2M-point cloud.

    python scripts/make-throughput-figures.py

Inputs: data/wonderland_excerpt.wav (public-domain LibriVox recording)
        data/lexdec.csv (languageR::lexdec; see data/README.md)
Outputs: figures/through-naive-scatter.png
         figures/through-overplot-naive.png
         figures/through-datashade-400.png
         figures/through-datashade-1200.png
         figures/through-spectrogram-256.png
         figures/through-spectrogram-1024.png
         figures/through-spectrogram-scale.png

The 1.2M-point cloud is a bootstrap resample of the 1,659 open lexical-decision
trials, with small jitter. It is manufactured for scale, and labelled that way
in the deck: the density problem is real, the points are not new observations.
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import soundfile as sf
from matplotlib.font_manager import fontManager
from scipy import signal

HERE = Path(__file__).resolve().parent
WORKSHOP = HERE.parent
FIGURES = WORKSHOP / "figures"
AUDIO = WORKSHOP / "data" / "wonderland_excerpt.wav"
LEXDEC = WORKSHOP / "data" / "lexdec.csv"
FONT_DIR = WORKSHOP.parent.parent / "stylesheets" / "fonts"

UZK_BLUE = "#005176"
UZK_CORAL = "#ea564f"
UZK_MUTED = "#547685"

RNG = np.random.default_rng(20261202)


def register_fonts() -> None:
    for weight in (400, 500, 700):
        path = FONT_DIR / f"AlbertSans-{weight}.ttf"
        if path.exists():
            fontManager.addfont(str(path))


def style() -> None:
    mpl.rcParams.update(mpl.rcParamsDefault)
    mpl.rcParams.update(
        {
            "font.family": "Albert Sans",
            "axes.edgecolor": "#c9d2d6",
            "axes.labelcolor": "#333333",
            "axes.titlesize": 11,
            "figure.dpi": 110,
        }
    )


def naive_waveform(time_s: np.ndarray, amp: np.ndarray, duration: float) -> None:
    start = time.perf_counter()
    fig, ax = plt.subplots(figsize=(9, 3.4), dpi=220)
    ax.scatter(
        time_s, amp, s=0.05, alpha=0.25, color=UZK_BLUE, linewidths=0, rasterized=True
    )
    ax.set_xlim(0, duration)
    ax.set_ylim(-1, 1)
    ax.set_xlabel("time (s)")
    ax.set_ylabel("amplitude")
    ax.set_title(
        f"Every sample as a mark: {len(amp):,} points", loc="left", fontweight="bold"
    )
    fig.tight_layout()
    path = FIGURES / "through-naive-scatter.png"
    fig.savefig(path)
    plt.close(fig)
    elapsed = time.perf_counter() - start
    print(f"Wrote {path.relative_to(WORKSHOP)} in {elapsed:.1f} s")


def make_cloud(n_rows: int = 1_200_000) -> pd.DataFrame:
    trials = pd.read_csv(LEXDEC)[["Frequency", "RT"]]
    idx = RNG.integers(0, len(trials), size=n_rows)
    cloud = trials.iloc[idx].reset_index(drop=True)
    cloud["RT_ms"] = np.exp(cloud["RT"])
    cloud["Frequency"] = cloud["Frequency"] + RNG.normal(0, 0.03, n_rows)
    cloud["RT_ms"] = cloud["RT_ms"] + RNG.normal(0, 6, n_rows)
    return cloud


def naive_cloud(cloud: pd.DataFrame) -> None:
    start = time.perf_counter()
    fig, ax = plt.subplots(figsize=(6.6, 4.3), dpi=220)
    ax.scatter(
        cloud["Frequency"],
        cloud["RT_ms"],
        s=0.4,
        alpha=0.02,
        color=UZK_BLUE,
        linewidths=0,
        rasterized=True,
    )
    ax.set_xlabel("log word frequency")
    ax.set_ylabel("RT (ms)")
    ax.set_title(
        f"{len(cloud):,} marks, one colour", loc="left", fontweight="bold"
    )
    fig.tight_layout()
    path = FIGURES / "through-overplot-naive.png"
    fig.savefig(path)
    plt.close(fig)
    elapsed = time.perf_counter() - start
    print(f"Wrote {path.relative_to(WORKSHOP)} in {elapsed:.1f} s")


def datashade_cloud(cloud: pd.DataFrame, width: int, height: int) -> None:
    import datashader as ds
    import datashader.transfer_functions as tf

    start = time.perf_counter()
    canvas = ds.Canvas(
        plot_width=width,
        plot_height=height,
        x_range=(cloud["Frequency"].min(), cloud["Frequency"].max()),
        y_range=(300, 1400),
    )
    agg = canvas.points(cloud, "Frequency", "RT_ms", ds.count())
    image = tf.shade(agg, cmap=["#ffffff", UZK_BLUE], how="eq_hist")
    image = tf.set_background(image, "white")

    # Put the raster back on labelled axes so the slide is readable.
    fig, ax = plt.subplots(figsize=(6.6, 4.3), dpi=220)
    ax.imshow(
        image.to_pil(),
        extent=(
            cloud["Frequency"].min(),
            cloud["Frequency"].max(),
            300,
            1400,
        ),
        origin="upper",
        aspect="auto",
    )
    ax.set_xlabel("log word frequency")
    ax.set_ylabel("RT (ms)")
    ax.set_title(
        f"Datashader raster: {width} x {height} pixels",
        loc="left",
        fontweight="bold",
    )
    fig.tight_layout()
    path = FIGURES / f"through-datashade-{width}.png"
    fig.savefig(path)
    plt.close(fig)
    elapsed = time.perf_counter() - start
    print(f"Wrote {path.relative_to(WORKSHOP)} in {elapsed:.2f} s ({width}x{height})")


def spectrogram_panel(
    x: np.ndarray, fs: int, nperseg: int, path: Path, title: str
) -> None:
    freqs, times, mag = signal.spectrogram(
        x,
        fs=fs,
        window="hann",
        nperseg=nperseg,
        noverlap=int(nperseg * 0.75),
        mode="magnitude",
    )
    db = 20 * np.log10(mag + 1e-10)
    keep = freqs <= 5000

    fig, ax = plt.subplots(figsize=(9, 3.6), dpi=220)
    mesh = ax.pcolormesh(
        times,
        freqs[keep] / 1000,
        db[keep, :],
        shading="auto",
        cmap="magma",
        vmin=np.percentile(db[keep, :], 5),
        vmax=np.percentile(db[keep, :], 99.5),
    )
    ax.set_xlabel("time (s)")
    ax.set_ylabel("frequency (kHz)")
    ax.set_title(title, loc="left", fontweight="bold")
    fig.colorbar(mesh, ax=ax, label="dB", pad=0.01)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    print(f"Wrote {path.relative_to(WORKSHOP)} ({nperseg}-sample window)")


def spectrogram_scale(x: np.ndarray, fs: int) -> None:
    freqs, times, mag = signal.spectrogram(
        x,
        fs=fs,
        window="hann",
        nperseg=512,
        noverlap=384,
        mode="magnitude",
    )
    keep = freqs <= 5000
    db = 20 * np.log10(mag + 1e-10)

    fig, axes = plt.subplots(1, 2, figsize=(10, 3.4), dpi=220)
    for ax, values, title, label in (
        (axes[0], mag[keep, :], "Linear magnitude", "magnitude"),
        (axes[1], db[keep, :], "Decibels", "dB"),
    ):
        mesh = ax.pcolormesh(
            times,
            freqs[keep] / 1000,
            values,
            shading="auto",
            cmap="magma",
        )
        ax.set_title(title, loc="left", fontweight="bold")
        ax.set_xlabel("time (s)")
        ax.set_ylabel("frequency (kHz)")
        fig.colorbar(mesh, ax=ax, label=label, pad=0.01)
    fig.tight_layout()
    path = FIGURES / "through-spectrogram-scale.png"
    fig.savefig(path)
    plt.close(fig)
    print(f"Wrote {path.relative_to(WORKSHOP)}")


def main() -> None:
    if not AUDIO.exists():
        sys.exit(f"Missing {AUDIO}; run python scripts/make-audio-excerpt.py first.")
    if not LEXDEC.exists():
        sys.exit(f"Missing {LEXDEC}; run Rscript scripts/prepare-open-data.R first.")
    FIGURES.mkdir(exist_ok=True)
    register_fonts()
    style()

    x, fs = sf.read(str(AUDIO), dtype="float32")
    if x.ndim > 1:
        x = x.mean(axis=1)
    duration = len(x) / fs
    time_s = np.arange(len(x)) / fs
    print(f"Audio: {len(x):,} samples, {fs} Hz, {duration:.1f} s")

    naive_waveform(time_s, x, duration)

    cloud = make_cloud()
    print(f"Cloud: {len(cloud):,} resampled trials")
    naive_cloud(cloud)
    datashade_cloud(cloud, 400, 300)
    datashade_cloud(cloud, 1200, 900)

    spectrogram_panel(
        x, fs, 256, FIGURES / "through-spectrogram-256.png",
        "Short window: time is sharp, frequency is smeared",
    )
    spectrogram_panel(
        x, fs, 1024, FIGURES / "through-spectrogram-1024.png",
        "Long window: frequency is sharp, time is smeared",
    )
    spectrogram_scale(x, fs)


if __name__ == "__main__":
    main()
