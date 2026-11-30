"""Hugging Face Space: two decisions, made visible.

Tab 1: raw versus Lobanov-normalised vowel spaces (Ohio vowels).
Tab 2: the same frequency contrast with a trial-level or subject-level
interval (English lexical decision).

The point is not the filter. It is that the reader can flip a decision and see
the figure change: normalisation collapses two speakers; the unit of analysis
widens or narrows the interval.

Data: vowels::ohiovowels and languageR::lexdec, bundled as CSV.
"""

from __future__ import annotations

import base64
import io
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import datashader as ds
import datashader.transfer_functions as tf
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import gradio as gr
import soundfile as sf
from matplotlib.patches import Ellipse
from scipy import signal, stats

try:  # Only present on ZeroGPU Spaces; the app itself is CPU-only.
    import spaces

    @spaces.GPU(duration=1)
    def _zerogpu_startup_check():
        return True

except ImportError:  # local runs
    pass

BLUE = "#005176"
CORAL = "#ea564f"
MUTED = "#547685"
COLOURS = {"JOHG09": BLUE, "OHDMTV_M": CORAL}

HERE = Path(__file__).resolve().parent
VOWELS = pd.read_csv(HERE / "ohiovowels.csv")
LEXDEC = pd.read_csv(HERE / "lexdec.csv")
LEXDEC["RT_ms"] = np.exp(LEXDEC["RT"])

RNG = np.random.default_rng(20261202)


def make_cloud(rows: int = 1_200_000) -> pd.DataFrame:
    """Resample the open trials to a large cloud, for the rendering demo."""
    idx = RNG.integers(0, len(LEXDEC), size=rows)
    cloud = LEXDEC.iloc[idx][["Frequency", "RT_ms"]].reset_index(drop=True)
    cloud["Frequency"] = cloud["Frequency"] + RNG.normal(0, 0.03, rows)
    cloud["RT_ms"] = cloud["RT_ms"] + RNG.normal(0, 6, rows)
    return cloud


CLOUD = make_cloud()
AUDIO, SR = sf.read(HERE / "wonderland_excerpt.wav", dtype="float32")
if AUDIO.ndim > 1:
    AUDIO = AUDIO.mean(axis=1)


def figure_html(fig) -> str:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150)
    plt.close(fig)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return (
        f'<img src="data:image/png;base64,{b64}" '
        'alt="Figure generated on the server" '
        'style="width:100%;max-width:920px;height:auto;display:block;">'
    )


def add_ellipse(ax, x, y, colour) -> None:
    if len(x) < 3:
        return
    cov = np.cov(x, y)
    vals, vecs = np.linalg.eigh(cov)
    order = vals.argsort()[::-1]
    vals, vecs = vals[order], vecs[:, order]
    angle = np.degrees(np.arctan2(*vecs[:, 0][::-1]))
    width, height = 2 * np.sqrt(vals)
    ax.add_patch(
        Ellipse(
            (np.mean(x), np.mean(y)),
            width,
            height,
            angle=angle,
            fill=False,
            edgecolor=colour,
            linewidth=1.4,
        )
    )


def vowel_view(normalisation: str, show_ellipses: bool, speakers: list[str]):
    data = VOWELS[VOWELS["speaker"].isin(speakers)].copy()
    if normalisation == "Lobanov":
        for formant in ("F1", "F2"):
            data[formant] = data.groupby("speaker")[formant].transform(
                lambda s: (s - s.mean()) / s.std(ddof=1)
            )
        x_label, y_label = "F2 (z)", "F1 (z)"
        title = "Lobanov-normalised formants"
        gap = None
    else:
        x_label, y_label = "F2 (Hz)", "F1 (Hz)"
        title = "Raw formants"
        means = data.groupby("speaker")[["F1", "F2"]].mean()
        gap = (
            float(means["F1"].max() - means["F1"].min()),
            float(means["F2"].max() - means["F2"].min()),
        )

    fig, ax = plt.subplots(figsize=(8.6, 4.4), dpi=150)
    for speaker, part in data.groupby("speaker"):
        colour = COLOURS.get(speaker, MUTED)
        ax.scatter(
            part["F2"],
            part["F1"],
            s=12,
            alpha=0.35,
            color=colour,
            linewidths=0,
            label=speaker,
        )
        if show_ellipses:
            add_ellipse(ax, part["F2"].to_numpy(), part["F1"].to_numpy(), colour)

    ax.invert_xaxis()
    ax.invert_yaxis()
    ax.set_xlabel(x_label)
    ax.set_ylabel(y_label)
    ax.set_title(title, loc="left", fontweight="bold", color=BLUE)
    if gap is not None:
        ax.text(
            0.01,
            0.98,
            f"speaker means differ by {gap[0]:.0f} Hz (F1), {gap[1]:.0f} Hz (F2)",
            transform=ax.transAxes,
            va="top",
            fontsize=9,
            color=MUTED,
        )
    else:
        ax.text(
            0.01,
            0.98,
            "speaker-internal z-scores: the two clouds now coincide",
            transform=ax.transAxes,
            va="top",
            fontsize=9,
            color=MUTED,
        )
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(color="#e8e8e8", linewidth=0.7)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="lower left")
    fig.tight_layout()

    rows = (
        data.groupby("speaker")[["F1", "F2"]]
        .mean()
        .round(1)
        .reset_index()
        .rename(columns={"F1": "mean F1", "F2": "mean F2"})
    )
    return figure_html(fig), rows


def rt_view(unit: str, word_class: str):
    data = LEXDEC if word_class == "all" else LEXDEC[LEXDEC["Class"] == word_class]
    cutoff = data["Frequency"].median()
    data = data.assign(band=np.where(data["Frequency"] >= cutoff, "high", "low"))
    high = data.loc[data["band"] == "high", "RT_ms"]
    low = data.loc[data["band"] == "low", "RT_ms"]
    diff = high.mean() - low.mean()

    if unit == "trial":
        half = stats.t.ppf(0.975, len(high) + len(low) - 2) * np.sqrt(
            high.var(ddof=1) / len(high) + low.var(ddof=1) / len(low)
        )
        unit_label = "trials"
        n_label = f"{len(data):,} trials"
        high_mean, low_mean = high.mean(), low.mean()
        high_ci = stats.t.ppf(0.975, len(high) - 1) * high.std(ddof=1) / np.sqrt(len(high))
        low_ci = stats.t.ppf(0.975, len(low) - 1) * low.std(ddof=1) / np.sqrt(len(low))
    else:
        per_subject = (
            data.groupby(["Subject", "band"])["RT_ms"].mean().unstack("band").dropna()
        )
        diffs = per_subject["high"] - per_subject["low"]
        half = stats.t.ppf(0.975, len(diffs) - 1) * diffs.std(ddof=1) / np.sqrt(
            len(diffs)
        )
        unit_label = "subjects"
        n_label = f"{len(diffs)} subjects with both bands"
        high_mean, low_mean = per_subject["high"].mean(), per_subject["low"].mean()
        high_ci = stats.t.ppf(0.975, len(diffs) - 1) * per_subject["high"].std(
            ddof=1
        ) / np.sqrt(len(diffs))
        low_ci = stats.t.ppf(0.975, len(diffs) - 1) * per_subject["low"].std(
            ddof=1
        ) / np.sqrt(len(diffs))

    fig, ax = plt.subplots(figsize=(6.8, 4.4), dpi=150)
    ax.errorbar(
        [0, 1],
        [low_mean, high_mean],
        yerr=[low_ci, high_ci],
        fmt="o",
        color=BLUE,
        ecolor=CORAL,
        elinewidth=2,
        capsize=5,
        markersize=8,
    )
    ax.set_xticks([0, 1], ["low frequency", "high frequency"])
    ax.set_ylabel("RT (ms)")
    ax.set_ylim(450, 700)
    ax.set_title(
        f"Difference {diff:.0f} ms; CI of the difference ±{half:.0f} ms",
        loc="left",
        fontweight="bold",
        color=BLUE,
    )
    ax.text(
        0.01,
        0.02,
        f"bars: 95% CI of each mean · interval computed over {unit_label}",
        transform=ax.transAxes,
        fontsize=9,
        color=MUTED,
    )
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#e8e8e8")
    ax.set_axisbelow(True)
    fig.tight_layout()

    table = pd.DataFrame(
        [
            ["unit", unit_label],
            ["sample", n_label],
            ["low-frequency mean (ms)", round(low_mean, 0)],
            ["high-frequency mean (ms)", round(high_mean, 0)],
            ["difference (ms)", round(diff, 0)],
            ["95% CI half-width (ms)", round(half, 1)],
        ],
        columns=["metric", "value"],
    )
    return figure_html(fig), table


def cloud_view(resolution: float):
    width = int(resolution)
    height = int(resolution * 0.75)
    x_min = float(CLOUD["Frequency"].min())
    x_max = float(CLOUD["Frequency"].max())
    canvas = ds.Canvas(
        plot_width=width,
        plot_height=height,
        x_range=(x_min, x_max),
        y_range=(300, 1400),
    )
    agg = canvas.points(CLOUD, "Frequency", "RT_ms", ds.count())
    image = tf.shade(agg, cmap=["#ffffff", BLUE], how="eq_hist")
    image = tf.set_background(image, "white")

    fig, ax = plt.subplots(figsize=(8.6, 4.4), dpi=150)
    ax.imshow(
        image.to_pil(),
        extent=(x_min, x_max, 300, 1400),
        origin="upper",
        aspect="auto",
    )
    ax.set_xlabel("log word frequency")
    ax.set_ylabel("RT (ms)")
    ax.set_title(
        f"{len(CLOUD):,} points in {width} × {height} pixels",
        loc="left",
        fontweight="bold",
        color=BLUE,
    )
    fig.tight_layout()

    table = pd.DataFrame(
        [
            ["points", f"{len(CLOUD):,}"],
            ["pixels", f"{width * height:,}"],
            ["points per pixel", f"{len(CLOUD) / (width * height):.1f}"],
        ],
        columns=["metric", "value"],
    )
    return figure_html(fig), table


def spectrogram_view(window: int):
    window = int(window)
    freqs, times, mag = signal.spectrogram(
        AUDIO,
        fs=SR,
        window="hann",
        nperseg=window,
        noverlap=int(window * 0.75),
        mode="magnitude",
    )
    db = 20 * np.log10(mag + 1e-10)
    keep = freqs <= 5000

    fig, ax = plt.subplots(figsize=(8.6, 4.0), dpi=150)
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
    ax.set_title(
        f"{window}-sample window: {SR / window:.0f} Hz wide, "
        f"{1000 * window * 0.25 / SR:.1f} ms long",
        loc="left",
        fontweight="bold",
        color=BLUE,
    )
    fig.colorbar(mesh, ax=ax, label="dB", pad=0.01)
    fig.tight_layout()

    table = pd.DataFrame(
        [
            ["window", f"{window} samples"],
            ["frequency step", f"{SR / window:.1f} Hz"],
            ["time step", f"{1000 * window * 0.25 / SR:.1f} ms"],
        ],
        columns=["metric", "value"],
    )
    return figure_html(fig), table


with gr.Blocks(title="Two visualization decisions") as demo:
    gr.Markdown(
        """
        # Two visualization decisions

        Flip a decision and watch the figure change. Nothing here is a filter
        for its own sake; each control is a choice you would have to defend in
        a caption.
        """
    )

    with gr.Tab("Vowel space"):
        gr.Markdown(
            "Do two speakers share a vowel space? Raw formants say no. "
            "Lobanov normalisation says yes. The difference is 93 Hz in F1 and "
            "329 Hz in F2 before normalisation."
        )
        with gr.Row():
            normalisation = gr.Radio(
                ["Raw", "Lobanov"], value="Raw", label="normalisation"
            )
            ellipses = gr.Checkbox(value=True, label="68% ellipses")
            speakers = gr.CheckboxGroup(
                ["JOHG09", "OHDMTV_M"],
                value=["JOHG09", "OHDMTV_M"],
                label="speakers",
            )
        vowel_plot = gr.HTML()
        vowel_table = gr.Dataframe(label="Speaker means", wrap=True)
        vowel_button = gr.Button("Redraw", variant="primary")
        vowel_inputs = [normalisation, ellipses, speakers]
        vowel_button.click(vowel_view, vowel_inputs, [vowel_plot, vowel_table])
        demo.load(vowel_view, vowel_inputs, [vowel_plot, vowel_table])

    with gr.Tab("Interval unit"):
        gr.Markdown(
            "How much faster are high-frequency words? The estimate is about "
            "83 ms. The interval is ±16 ms over trials and ±28 ms over "
            "subjects. Both are computed correctly; only one answers the "
            "question a reader is asking."
        )
        with gr.Row():
            unit = gr.Radio(
                ["trial", "subject"], value="trial", label="unit of analysis"
            )
            word_class = gr.Radio(
                ["all", "animal", "plant"], value="all", label="semantic class"
            )
        rt_plot = gr.HTML()
        rt_table = gr.Dataframe(label="Estimate", wrap=True)
        rt_button = gr.Button("Redraw", variant="primary")
        rt_inputs = [unit, word_class]
        rt_button.click(rt_view, rt_inputs, [rt_plot, rt_table])
        demo.load(rt_view, rt_inputs, [rt_plot, rt_table])

    with gr.Tab("High-throughput"):
        gr.Markdown(
            "### 1.2 million points, one resolution slider\n\n"
            "The points are a resample of the open trials, made only to show the "
            "rendering problem. Datashader counts how many points fall in each "
            "pixel and colours the count. Change the number of pixels: at 200 the "
            "cloud turns into blocks; at 1,200 single points reappear."
        )
        with gr.Row():
            resolution = gr.Slider(
                200, 1200, value=400, step=100, label="raster width (pixels)"
            )
        cloud_plot = gr.HTML()
        cloud_table = gr.Dataframe(label="Rendering", wrap=True)
        cloud_button = gr.Button("Redraw the cloud", variant="primary")
        cloud_button.click(cloud_view, [resolution], [cloud_plot, cloud_table])
        demo.load(cloud_view, [resolution], [cloud_plot, cloud_table])

        gr.Markdown(
            "### A speech spectrogram\n\n"
            "480,000 audio samples become a grid of time and frequency cells. A "
            "short window keeps time sharp and smears frequency; a long window "
            "does the opposite."
        )
        window = gr.Radio(
            [256, 1024], value=256, label="window length (samples)"
        )
        spec_plot = gr.HTML()
        spec_table = gr.Dataframe(label="Resolution", wrap=True)
        spec_button = gr.Button("Redraw the spectrogram", variant="primary")
        spec_button.click(
            spectrogram_view, [window], [spec_plot, spec_table]
        )
        demo.load(spectrogram_view, [window], [spec_plot, spec_table])

if __name__ == "__main__":
    # Spaces' proxy does not need Gradio's experimental SSR/Node layer.
    demo.launch(ssr_mode=False)
