"""Hugging Face Space: lexical-decision explorer.

A deliberately small Gradio app: one dataset, one filter, one figure, one
table. It exists to show what a server-side app buys you that a static figure
does not: the reader can change the view.

Data: languageR::lexdec (1,659 trials, 21 subjects), bundled as lexdec.csv.
"""

from __future__ import annotations

import base64
import io
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import gradio as gr

try:  # Only present on ZeroGPU Spaces; the app itself is CPU-only.
    import spaces

    @spaces.GPU(duration=1)
    def _zerogpu_startup_check():
        return True

except ImportError:  # local runs
    pass

BLUE = "#005176"
CORAL = "#ea564f"

DATA = Path(__file__).with_name("lexdec.csv")
df = pd.read_csv(DATA)
df["RT_ms"] = np.exp(df["RT"])

MIN_FREQ = float(np.floor(df["Frequency"].min() * 10) / 10)
MAX_FREQ = float(np.ceil(df["Frequency"].max() * 10) / 10)


def update(freq_lo: float, freq_hi: float, word_class: str):
    lo, hi = sorted((float(freq_lo), float(freq_hi)))
    view = df[df["Frequency"].between(lo, hi)]
    if word_class != "all":
        view = view[view["Class"] == word_class]

    fig, ax = plt.subplots(figsize=(8.4, 4.2), dpi=150)
    ax.scatter(
        view["Frequency"],
        view["RT_ms"],
        s=10,
        alpha=0.35,
        color=BLUE,
        linewidths=0,
    )
    if len(view) > 20:
        med = view.groupby("Frequency")["RT_ms"].median()
        ax.plot(med.index, med.values, color=CORAL, linewidth=2)
    ax.set_xlabel("log word frequency")
    ax.set_ylabel("RT (ms)")
    ax.set_ylim(300, 1400)
    ax.set_title(
        f"{len(view):,} of {len(df):,} trials",
        loc="left",
        fontweight="bold",
        color=BLUE,
    )
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#e5e5e5")
    ax.set_axisbelow(True)
    fig.tight_layout()

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150)
    plt.close(fig)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    image = (
        f'<img src="data:image/png;base64,{b64}" '
        'alt="Reaction time by word frequency" '
        'style="width:100%;max-width:900px;height:auto;display:block;">'
    )

    table = (
        view.sort_values("RT_ms", ascending=False)
        .head(40)[["Word", "Subject", "Class", "Frequency", "RT_ms"]]
        .rename(columns={"RT_ms": "RT (ms)"})
        .round({"Frequency": 2, "RT (ms)": 0})
    )
    return image, table


with gr.Blocks(title="Lexical decision explorer") as demo:
    gr.Markdown(
        """
        # Lexical decision explorer

        Open data from `languageR::lexdec` (1,659 trials, 21 subjects, 79 words).
        Filter by word frequency and semantic class; the red line is the median
        RT per frequency value. This is a **server-side** app: the Python
        process filters the data and redraws the figure.
        """
    )
    with gr.Row():
        freq_lo = gr.Slider(
            minimum=MIN_FREQ,
            maximum=MAX_FREQ,
            value=MIN_FREQ,
            step=0.1,
            label="minimum log frequency",
        )
        freq_hi = gr.Slider(
            minimum=MIN_FREQ,
            maximum=MAX_FREQ,
            value=MAX_FREQ,
            step=0.1,
            label="maximum log frequency",
        )
        word_class = gr.Radio(
            choices=["all", "animal", "plant"],
            value="all",
            label="semantic class",
        )
    plot = gr.HTML()
    table = gr.Dataframe(label="Slowest trials in view", wrap=True)
    button = gr.Button("Update", variant="primary")
    inputs = [freq_lo, freq_hi, word_class]
    button.click(update, inputs, [plot, table])
    demo.load(update, inputs, [plot, table])

if __name__ == "__main__":
    # Spaces' proxy does not need Gradio's experimental SSR/Node layer.
    demo.launch(ssr_mode=False)
