"""Build the notebook that is uploaded to the UoC JupyterHub."""

from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def cell(kind: str, source: str) -> dict:
    base = {"cell_type": kind, "metadata": {}, "source": source.splitlines(True)}
    if kind == "code":
        base.update({"execution_count": None, "outputs": []})
    return base


notebook = {
    "cells": [
        cell(
            "markdown",
            "# Lexical decision explorer\n\n"
            "Open data from `languageR::lexdec` (1,659 trials, 21 subjects, 79 words). "
            "This is the JupyterHub counterpart of the static examples and the Gradio "
            "Space: the data stay on the server and the figure is redrawn here.\n\n"
            "The CSV is already in this folder (`lexdec.csv`). Run the cells in order.\n",
        ),
        cell(
            "code",
            "import sys\n"
            "import numpy as np\n"
            "import pandas as pd\n"
            "import matplotlib.pyplot as plt\n\n"
            "df = pd.read_csv('lexdec.csv')\n"
            "df['RT_ms'] = np.exp(df['RT'])\n\n"
            "print(f'{len(df):,} trials, {df.Subject.nunique()} subjects, {df.Word.nunique()} words')\n"
            "print(f'median RT: {df.RT_ms.median():.0f} ms')\n"
            "df.head()\n",
        ),
        cell(
            "code",
            "fig, ax = plt.subplots(figsize=(9, 4.2), dpi=150)\n"
            "ax.scatter(df['Frequency'], df['RT_ms'], s=10, alpha=0.35,\n"
            "           color='#005176', linewidths=0)\n"
            "med = df.groupby('Frequency')['RT_ms'].median()\n"
            "ax.plot(med.index, med.values, color='#ea564f', linewidth=2)\n"
            "ax.set_xlabel('log word frequency')\n"
            "ax.set_ylabel('RT (ms)')\n"
            "ax.set_ylim(300, 1400)\n"
            "ax.set_title(f\"{len(df):,} trials, median {df.RT_ms.median():.0f} ms\",\n"
            "             loc='left', fontweight='bold', color='#005176')\n"
            "ax.spines[['top', 'right']].set_visible(False)\n"
            "ax.grid(axis='y', color='#e5e5e5')\n"
            "ax.set_axisbelow(True)\n"
            "fig.tight_layout()\n"
            "fig.savefig('rt-by-frequency.png')\n"
            "fig\n",
        ),
        cell(
            "code",
            "print('python', sys.version.split()[0])\n"
            "print('pandas', pd.__version__, '| numpy', np.__version__)\n"
            "try:\n"
            "    import plotly\n"
            "    print('plotly', plotly.__version__)\n"
            "except Exception:\n"
            "    print('plotly not installed')\n"
            "try:\n"
            "    import bokeh\n"
            "    print('bokeh', bokeh.__version__)\n"
            "except Exception:\n"
            "    print('bokeh not installed')\n"
            "try:\n"
            "    import panel\n"
            "    print('panel', panel.__version__)\n"
            "except Exception:\n"
            "    print('panel not installed')\n",
        ),
        cell(
            "markdown",
            "## What the figure says\n\n"
            "Higher-frequency words are recognised faster. The red line is the median RT "
            "per frequency value, not a model; it is a description of the sample.\n\n"
            "For the workshop, the next step is the same figure as a **Panel** or **Bokeh** "
            "app: the reader moves a slider, the server filters, and the figure is redrawn. "
            "That needs a live Python process, which is exactly what this server provides.\n",
        ),
    ],
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3",
        },
        "language_info": {"name": "python"},
    },
    "nbformat": 4,
    "nbformat_minor": 5,
}

path = HERE / "lexdec-explorer.ipynb"
path.write_text(json.dumps(notebook, indent=1) + "\n", encoding="utf-8")
print(f"Wrote {path}")
