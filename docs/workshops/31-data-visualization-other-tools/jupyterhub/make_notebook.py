"""Build the notebook that participants pull with nbgitpuller."""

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
            "# Two visualization decisions\n\n"
            "This notebook makes the same two points as the Workshop 31 decks:\n\n"
            "1. **Normalisation changes the picture.** Raw vowel formants separate "
            "two speakers; Lobanov z-scores collapse them.\n"
            "2. **The unit of analysis changes the interval.** The same frequency "
            "effect has a narrow trial-level interval and a wider subject-level one.\n\n"
            "Data: `ohiovowels.csv` (`vowels::ohiovowels`) and `lexdec.csv` "
            "(`languageR::lexdec`). Run the cells in order.\n",
        ),
        cell(
            "code",
            "import sys\n"
            "from pathlib import Path\n"
            "import numpy as np\n"
            "import pandas as pd\n"
            "import matplotlib.pyplot as plt\n"
            "from matplotlib.patches import Ellipse\n"
            "from scipy import stats\n\n"
            "BLUE, CORAL, MUTED = '#005176', '#ea564f', '#547685'\n"
            "COLOURS = {'JOHG09': BLUE, 'OHDMTV_M': CORAL}\n\n"
            "def data_file(name):\n"
            "    # Next to the notebook (one folder from the repository root), or in\n"
            "    # the workshop's data/ folder when the repository is cloned whole.\n"
            "    for candidate in (Path(name), Path('../data') / name, Path('data') / name):\n"
            "        if candidate.exists():\n"
            "            return candidate\n"
            "    raise FileNotFoundError(name)\n\n"
            "print('python', sys.version.split()[0], '| pandas', pd.__version__)\n",
        ),
        cell(
            "markdown",
            "## 1. Vowel space: raw versus Lobanov\n\n"
            "Lobanov normalisation z-scores each formant **within each speaker**:\n\n"
            "$$F'_{ij} = \\frac{F_{ij} - \\bar{F}_i}{s_i}$$\n\n"
            "It removes the speaker's mean and scale. That is a decision: it makes "
            "speakers comparable and removes exactly the variation a sociophonetic "
            "study may care about.",
        ),
        cell(
            "code",
            "vowels = pd.read_csv(data_file('ohiovowels.csv'))\n"
            "print(f'{len(vowels):,} tokens, {vowels.speaker.nunique()} speakers, '\n"
            "      f'{vowels[\"vowel.frame\"].nunique()} vowel classes')\n"
            "means = vowels.groupby('speaker')[['F1', 'F2']].mean()\n"
            "gap = means.max() - means.min()\n"
            "print(f'speaker means differ by {gap[\"F1\"]:.0f} Hz (F1) and {gap[\"F2\"]:.0f} Hz (F2)')\n"
            "means.round(1)\n",
        ),
        cell(
            "code",
            "def add_ellipse(ax, x, y, colour):\n"
            "    cov = np.cov(x, y)\n"
            "    vals, vecs = np.linalg.eigh(cov)\n"
            "    order = vals.argsort()[::-1]\n"
            "    vals, vecs = vals[order], vecs[:, order]\n"
            "    angle = np.degrees(np.arctan2(*vecs[:, 0][::-1]))\n"
            "    width, height = 2 * np.sqrt(vals)\n"
            "    ax.add_patch(Ellipse((x.mean(), y.mean()), width, height, angle=angle,\n"
            "                         fill=False, edgecolor=colour, linewidth=1.4))\n\n"
            "def vowel_panel(ax, data, x, y, title, xlabel, ylabel):\n"
            "    for speaker, part in data.groupby('speaker'):\n"
            "        colour = COLOURS.get(speaker, MUTED)\n"
            "        ax.scatter(part[x], part[y], s=12, alpha=.35, color=colour,\n"
            "                   linewidths=0, label=speaker)\n"
            "        add_ellipse(ax, part[x].to_numpy(), part[y].to_numpy(), colour)\n"
            "    ax.invert_xaxis(); ax.invert_yaxis()\n"
            "    ax.set(title=title, xlabel=xlabel, ylabel=ylabel)\n"
            "    ax.legend(frameon=False, loc='lower left')\n"
            "    ax.grid(color='#e8e8e8', linewidth=.7); ax.set_axisbelow(True)\n\n"
            "normalised = vowels.copy()\n"
            "for formant in ('F1', 'F2'):\n"
            "    normalised[formant] = normalised.groupby('speaker')[formant].transform(\n"
            "        lambda s: (s - s.mean()) / s.std(ddof=1))\n\n"
            "fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), dpi=150)\n"
            "vowel_panel(axes[0], vowels, 'F2', 'F1', 'Raw formants', 'F2 (Hz)', 'F1 (Hz)')\n"
            "vowel_panel(axes[1], normalised, 'F2', 'F1', 'Lobanov normalised', 'F2 (z)', 'F1 (z)')\n"
            "fig.tight_layout(); fig\n",
        ),
        cell(
            "markdown",
            "The raw panel shows two regions. The normalised panel shows one region: "
            "the between-speaker difference is gone by construction. Neither panel is "
            "wrong; they answer different questions.\n\n"
            "## 2. The interval depends on the unit\n\n"
            "Split words at the median frequency, then compute the same contrast twice: "
            "once with trials as the unit and once with subjects as the unit.",
        ),
        cell(
            "code",
            "lex = pd.read_csv(data_file('lexdec.csv'))\n"
            "lex['RT_ms'] = np.exp(lex['RT'])\n"
            "cut = lex.Frequency.median()\n"
            "lex['band'] = np.where(lex.Frequency >= cut, 'high', 'low')\n\n"
            "high = lex.loc[lex.band == 'high', 'RT_ms']\n"
            "low = lex.loc[lex.band == 'low', 'RT_ms']\n"
            "diff = high.mean() - low.mean()\n\n"
            "trial_ci = stats.t.ppf(.975, len(high) + len(low) - 2) * np.sqrt(\n"
            "    high.var(ddof=1)/len(high) + low.var(ddof=1)/len(low))\n\n"
            "per_subject = lex.groupby(['Subject', 'band']).RT_ms.mean().unstack('band').dropna()\n"
            "diffs = per_subject.high - per_subject.low\n"
            "subject_ci = stats.t.ppf(.975, len(diffs)-1) * diffs.std(ddof=1) / np.sqrt(len(diffs))\n\n"
            "print(f'{len(lex):,} trials, {len(diffs)} subjects with both bands')\n"
            "print(f'difference: {diff:.1f} ms')\n"
            "print(f'95% CI over trials:   +/-{trial_ci:.1f} ms')\n"
            "print(f'95% CI over subjects: +/-{subject_ci:.1f} ms')\n",
        ),
        cell(
            "code",
            "fig, ax = plt.subplots(figsize=(7, 2.8), dpi=150)\n"
            "ax.errorbar([diff, diff], [0, 1], xerr=[trial_ci, subject_ci], fmt='o',\n"
            "            color=BLUE, ecolor=CORAL, elinewidth=2, capsize=5, markersize=8)\n"
            "ax.set_yticks([0, 1], [f'trials (+/-{trial_ci:.1f} ms)',\n"
            "                       f'subjects (+/-{subject_ci:.1f} ms)'])\n"
            "ax.axvline(0, color='#999999', linewidth=1)\n"
            "ax.set_xlabel('high-frequency minus low-frequency RT (ms)')\n"
            "ax.set_title(f'Same estimate ({diff:.0f} ms), two intervals', loc='left', fontweight='bold')\n"
            "ax.set_ylim(-.5, 1.5); ax.grid(axis='x', color='#e8e8e8'); ax.set_axisbelow(True)\n"
            "fig.tight_layout(); fig\n",
        ),
        cell(
            "markdown",
            "Both intervals are computed correctly. The trial-level interval answers "
            "how precisely the sample mean is estimated; the subject-level interval "
            "answers how much the effect would move for new subjects. Only the second "
            "is usually the question in a prominence or reading study.\n\n"
            "## Optional: a widget\n\n"
            "If `ipywidgets` is available, the next cell gives the normalisation "
            "toggle. If it is not, the static panels above already make the point.",
        ),
        cell(
            "code",
            "try:\n"
            "    from ipywidgets import interact\n\n"
            "    @interact(normalisation=['Raw', 'Lobanov'])\n"
            "    def show(normalisation='Raw'):\n"
            "        data = vowels if normalisation == 'Raw' else normalised\n"
            "        fig, ax = plt.subplots(figsize=(7, 4), dpi=120)\n"
            "        vowel_panel(ax, data, 'F2', 'F1', normalisation,\n"
            "                    'F2 (Hz)' if normalisation == 'Raw' else 'F2 (z)',\n"
            "                    'F1 (Hz)' if normalisation == 'Raw' else 'F1 (z)')\n"
            "        fig.tight_layout()\n"
            "        plt.show()\n"
            "except Exception as error:\n"
            "    print('ipywidgets not available:', error)\n",
        ),
        cell(
            "markdown",
            "## Exercises\n\n"
            "1. Change the frequency split from the median to the quartiles. Does the "
            "estimate move? Does the interval?\n"
            "2. Compute the subject-level interval with a paired difference per subject "
            "(the cell above does this for the interval) and compare it with the "
            "unpaired intervals in the figure.\n"
            "3. Normalise by speaker **and** vowel class. What happens to the clusters, "
            "and what are you now comparing?\n"
            "4. Write one caption sentence for each panel that states the unit and the "
            "interval.\n",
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
