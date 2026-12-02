---
ai-assistance: heavy
---

# Data Visualization with Other Tools

**Workshop 31 - Winter Semester 2026-27**

<div class="session-meta" markdown="1">

| Field              | Details                                                                                                           |
| ------------------ | ----------------------------------------------------------------------------------------------------------------- |
| Date               | 2 December 2026                                                                                                   |
| Time               | 14:00 - 15:30                                                                                                     |
| Location           | House of Prominence, Attic (Top floor), Luxemburger Str. 299, Cologne                                             |
| Speaker            | Job Schepens                                                                                                      |
| Prerequisites      | Bring a laptop; Python or R installed if you want to code along (setup below)                                     |
| Materials status   | Available — three decks, demo script, data, live demos, and [resources](resources.md).                            |
| Slides / recording | [Static](slides-static.html) · [Exploration](slides-exploration.html) · [High-throughput](slides-throughput.html) |

</div>

## Why use anything other than `ggplot2`?

Most participants walk into this session with a reasonable question: Workshop 30
showed how `ggplot2` builds clear, reproducible figures in R — so why learn
another tool at all?

The short answer is that **for static, scripted publication figures in R, you
often should stay with `ggplot2`.** This session is not an argument that
`ggplot2` is obsolete, and it is not a tour of every plotting library. You reach
for a different tool when the figure's job hits one of four limits:

- **Your pipeline or collaborator is in Python** — `plotnine`, Lets-Plot,
  `matplotlib`, and `seaborn` keep the figure next to the analysis code.
- **The reader needs to explore** — hover labels, zoom, and linked panels live
  in the browser (`plotly`, Altair, Bokeh, Vega-Lite, Observable Plot).
- **The dataset has more marks than a vector file can draw** — hundreds of
  thousands to millions of gaze samples, pitch tracks, or audio frames need
  rasterisation or GPU layers (Datashader, `deck.gl`, `scattermore`).
- **The data shape is unusual, or the figure is a one-off** — networks, maps,
  and quick press or slide graphics have dedicated tools (`ggraph`, Gephi,
  `sf`, `geopandas`, QGIS, Datawrapper, Inkscape) that save you from fighting a
  general chart grammar.

Across all of these tools, **the grammar and the honesty rules travel; the
defaults and the archive cost do not.** Each switch buys speed, interaction, or
polish, and costs something — usually transparency over defaults or the ease of
rebuilding the figure later.

## Choosing a tool

Before switching away from `ggplot2` — or picking any tool for a new figure —
walk through six questions:

1. **Will someone else rebuild this figure?** If yes, script it, and keep the
   script next to the data.
2. **Does the reader need to explore?** If yes, build the interactive version
   and a static fallback; if no, skip the interactivity.
3. **Is the figure a one-off for a slide or a press release?** A GUI tool is
   fine. Archive the project file and the data, and write down the settings.
4. **Is it going into a paper?** Prefer vector output and few dependencies. A
   figure that needs three packages to rebuild is easier to defend than one
   that needs thirteen.
5. **Is the data shape unusual?** Networks and maps have domain tools
   (`ggraph`, Gephi, `sf`, `geopandas`); a general chart library will fight
   you.
6. **Did the tool choose the statistic?** It chose the interval, the smoother,
   and the bin width. Check each one against the claim in the caption.

> **If two rules conflict, the archive wins.** A prettier figure that cannot be
> rebuilt is a liability in a replication package.

### Stay in `ggplot2` or switch?

Switching tasks does not always mean leaving R — often a targeted extension
solves the constraint before a new ecosystem is needed:

| Situation                        | Stay in `ggplot2`?                        | Practical alternative                                          |
| -------------------------------- | ----------------------------------------- | -------------------------------------------------------------- |
| Static journal figure in R       | **Yes** (`patchwork`, `ggdist`, `ggrepel`) | —                                                              |
| 100k–1M points in R              | **Often yes** (`scattermore`, `ggpointdensity`) | Datashader or `deck.gl` for interactive zoom               |
| Networks or static maps in R     | **Yes** (`ggraph`, `sf`)                  | Gephi or QGIS for interactive layout                           |
| Quick hover/zoom in HTML         | Sometimes (`plotly::ggplotly()`)          | `plotly`, Altair, Bokeh, Observable Plot                       |
| Python codebase or collaborator  | No                                        | `plotnine` or Lets-Plot (same grammar); `matplotlib`           |
| One-off slide or press graphic   | Optional                                  | Datawrapper, RAWGraphs, Inkscape (archive project + settings)  |

## Try it now

- **Hugging Face Space:** [jobsch-vis.hf.space](https://jobsch-vis.hf.space) —
  an `esquisse` for the workshop: pick a dataset or upload your own, map the
  columns, and get the figure plus the script that builds it, in Python and in
  `ggplot2`. Its **Audit** tab shows the same estimate with the interval over
  trials and over subjects.
- **UoC JupyterHub:**
  [open the analysis notebook](https://uni-koeln.jupyterhub.nrw/hub/user-redirect/git-pull?repo=https%3A%2F%2Fgithub.com%2FSFB1252%2Ftalks&branch=main&urlpath=lab%2Ftree%2Ftalks%2Fdocs%2Fworkshops%2F31-data-visualization-other-tools%2Fjupyterhub%2Flexdec-explorer.ipynb)
  — one click clones the repository into your own hub workspace next to its
  data (University of Cologne login).
- **Browser-only examples:** [`examples/`](examples/index.html) — Plotly, D3,
  Vega-Lite, ECharts, Observable Plot, and Bokeh with no server at all.

## Three modes, not three tool families

The session is organised by what the figure has to do, because that is the
choice that constrains the tool:

| Mode                | Question                               | Typical tools                                                        | What success looks like                       |
| ------------------- | -------------------------------------- | -------------------------------------------------------------------- | --------------------------------------------- |
| **Static**          | What is the claim, and can it rebuild? | `ggplot2`, `plotnine`, `matplotlib` + SciencePlots, TikZ             | One sharp vector file anyone can regenerate   |
| **Exploration**     | What is in the data?                   | `seaborn`, Lets-Plot, `plotly`, Altair, Bokeh, Datawrapper, RAWGraphs | Finding the pattern quickly (often thrown away) |
| **High-throughput** | What does the whole dataset look like? | Datashader, `deck.gl`, `plotly-resampler`, `scattermore`, rasters    | An honest summary of millions of points       |

The same project often needs all three: explore with Bokeh, summarise a corpus
with a raster, and publish with `ggplot2` or `plotnine`. The mistake is using
an exploration tool for the publication figure, or a publication tool for
exploration.

For the full comparison tables across 25+ tools — including archive cost,
Quarto HTML/PDF compatibility, and University of Cologne hosting options — see
the **[Resources & Tool Map](resources.md)** page.

## Session plan

| Time  | Segment                                   | What happens                                                                      |
| ----- | ----------------------------------------- | --------------------------------------------------------------------------------- |
| 14:00 | Why another session                       | When to stay in `ggplot2`, the three modes, and the six rules for choosing        |
| 14:05 | Static: three idioms                      | `plotnine` against `matplotlib`; what SciencePlots does and does not fix          |
| 14:20 | Exploration: from defaults to interaction | `seaborn`, Lets-Plot, `plotly`, Altair, Bokeh; what each default decides          |
| 14:40 | Quarto: one source, HTML and PDF          | Static figures against widgets; OJS; conditional content                          |
| 14:50 | High-throughput: phonetics and beyond     | Datashader and rasters; `deck.gl` and WebGPU; what resolution hides               |
| 15:05 | No-code and desktop tools                 | Datawrapper, RAWGraphs, Flourish, Tableau, Gephi, QGIS; speed against the archive |
| 15:15 | Choosing and archiving                    | Decision rules, an export checklist, and where to write down what you clicked     |
| 15:22 | Questions                                 | Open floor                                                                        |

No break is scheduled; the session is 90 minutes, with hands-on exercises at
the end of each deck (two run live during the session, with the third available
for self-study).

## Learning objectives

By the end of the session, you can:

1. **Decide** when to stay in `ggplot2` and when a task justifies Python, a web
   tool, a high-throughput raster, or a GUI.
2. **Read** the same figure across three idioms: a grammar (`ggplot2`/`plotnine`),
   direct drawing (`matplotlib`), and a declarative web specification.
3. **Inspect** what a high-level library decided for you (intervals, resampling
   units, smoothing, bin width) before a figure enters a manuscript.
4. **Predict** what survives a Quarto build to HTML versus PDF, and provide a
   static fallback when interactivity is dropped.
5. **Document** a point-and-click figure so a colleague can verify or rebuild
   it from the replication package.

## Datasets and companion demo

### Datasets used in the three decks

The three slide decks use openly licensed datasets from phonetics and
psycholinguistics (not CRC 1252 project data; sources, licences, and rebuild
commands are in [`data/README.md`](data/README.md)):

- **Deck 1 (Static):** Ohio vowel formants (`data/ohiovowels.csv`) — 447
  tokens, 2 speakers, 25 vowel classes; raw vs. Lobanov-normalised spaces in
  `ggplot2`, `plotnine`, and `matplotlib`.
- **Deck 2 (Exploration):** English lexical decision (`data/lexdec.csv`) —
  1,659 trials, 21 subjects; defaults, row vs. subject intervals, and
  interactive widgets in `seaborn`, Lets-Plot, `plotly`, and Bokeh.
- **Deck 3 (High-throughput):** Public-domain speech excerpt
  (`data/wonderland_excerpt.wav`) — 480,000 audio samples (30 s at 16 kHz);
  Datashader rasters and spectrogram window/scale trade-offs.

### Companion Python demo (Workshop 30 continuity)

To compare idioms directly against Workshop 30's baseline figure,
[`scripts/other-tools-demo.py`](scripts/other-tools-demo.py) reuses the
simulated prominence dataset
([`prominence_trials.csv`](../30-data-visualization-ggplot2/data/prominence_trials.csv),
1,728 trials across 24 speakers and three conditions; see the
[Workshop 30 data README](../30-data-visualization-ggplot2/data/README.md)). It
draws the same dot-and-interval figure in `matplotlib`, `seaborn`, and
`plotnine`, demonstrating Rule 6 in practice:

| Aggregation      | Interval width (`plain`) | What it answers                              |
| ---------------- | ------------------------ | -------------------------------------------- |
| All 1,728 trials | about ±2.4 Hz            | How precisely is this sample mean estimated? |
| 24 speaker means | about ±11.7 Hz           | How much would this shift for new speakers?  |

Both numbers are computed correctly, but only the speaker-level interval answers
the question a reader of a prominence study is asking. `seaborn` defaults to
resampling rows (trials), producing the narrow interval until you pass
`units="speaker"`; `matplotlib` requires you to compute the 24 speaker means and
their _t_-interval explicitly.

Run the continuity demo offline from the workshop directory:

```sh
python -m venv .venv
.venv\Scripts\activate           # Windows
source .venv/bin/activate        # macOS / Linux
pip install pandas matplotlib seaborn scipy plotnine
python scripts/other-tools-demo.py
```

## Materials

**Slide decks**

- **Deck 1 — Static:** [`slides-static.html`](slides-static.html) — Ohio vowels
  in `ggplot2`, `plotnine`, and `matplotlib` with SciencePlots, plus the export
  checklist
- **Deck 2 — Exploration:** [`slides-exploration.html`](slides-exploration.html)
  — lexical-decision data in `seaborn`, Lets-Plot, `plotly`, and Bokeh, with the
  unit-of-analysis problem
- **Deck 3 — High-throughput:**
  [`slides-throughput.html`](slides-throughput.html) — 480,000 audio samples,
  Datashader rasters, spectrograms, and resolution trade-offs

**Interactive demos and code**

- **Gradio app:** [`space/app.py`](space/app.py) — an `esquisse`-style
  builder (upload a table, map the columns, leave with the script) live at
  [jobsch-vis.hf.space](https://jobsch-vis.hf.space), source at
  [jobsch/vis](https://huggingface.co/spaces/jobsch/vis)
- **JupyterHub notebook:**
  [`jupyterhub/lexdec-explorer.ipynb`](jupyterhub/lexdec-explorer.ipynb) — open
  directly via the [nbgitpuller link](#try-it-now)
- **Exploratory notebook:** [`lexdec-exploration.qmd`](lexdec-exploration.qmd) —
  a worked walkthrough of the 1,659 lexical-decision trials, from the raw data
  to condition effects with the right unit of observation
- **Browser-only examples:** [`examples/`](examples/index.html) — Observable
  Plot, D3, Vega-Lite, ECharts, Plotly, and Bokeh on static hosting
- **Standalone widgets:** [`lexdec-plotly.html`](widgets/lexdec-plotly.html)
  and [`lexdec-bokeh.html`](widgets/lexdec-bokeh.html)
- **Companion demo script:**
  [`scripts/other-tools-demo.py`](scripts/other-tools-demo.py)
- **Datasets and licences:** [`data/README.md`](data/README.md)

**Reference and further reading**

- **[Resources & Tool Map](resources.md)** — the full tool comparison tables,
  library trade-offs and defaults, high-throughput notes, Quarto HTML/PDF
  compatibility matrix, University of Cologne hosting options, full deck
  rebuild dependencies, and curated further reading.

## Related CRC 1252 Workshops

- **[Workshop 30: Data Visualization with ggplot2](../30-data-visualization-ggplot2/index.md)**
  — the grammar, the pitfalls, and the baseline figure used here
- **[Workshop 10: Coding in Python/VSCode and LLMs](../10-coding-python-vscode-llms/index.md)**
  — Python environments and editor setup
- **[Workshop 17: Shiny: Creating Dynamic Web Apps from Data](../17-shiny-web-apps/index.md)**
  — interactive applications rather than interactive figures
- **[Workshop 27: lme4 Model Criticism](../27-lme4-model-criticism/index.md)**
  — the models behind model-based plots
- **[Workshop 33: Open Debugging](../33-open-debugging/index.md)** — bring the
  figure that will not render

---

[← Back to Workshop Overview](../index.md)
