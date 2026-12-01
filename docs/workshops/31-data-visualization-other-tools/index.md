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
| Materials status   | Draft program — three decks, demo script, data, and widgets available.                                            |
| Slides / recording | [Static](slides-static.html) · [Exploration](slides-exploration.html) · [High-throughput](slides-throughput.html) |

</div>

## Overview

Workshop 30 built figures in `ggplot2`. A plot there is a recipe: data, what
goes on each axis, which shape to draw, and how to scale it. This session asks
what happens when you use a different tool. The short answer: the recipe and
the honesty rules travel; the defaults do not.

Every tool makes the same choices in a different way. `plotnine` brings the
ggplot2 recipe to Python. `matplotlib` asks you to place every object on the
axes yourself. `seaborn` adds statistical defaults on top. `plotly`, Vega-Lite,
and Observable Plot move the work into the browser; D3 gives you the browser's
building blocks and no recipe at all. Datawrapper, RAWGraphs, and Flourish
remove the code. Each choice buys speed, interaction, or polish, and each one
costs something, usually the ability to rebuild the figure.

This is not a list of every package, and it is not an argument that `ggplot2`
is obsolete. It is a session about choosing by what the figure has to do:
publish, explore, or survive a very large dataset. You leave with one rule for
choosing and one figure rebuilt in a second tool.

## Try it now

- **Hugging Face Space:** [jobsch-vis.hf.space](https://jobsch-vis.hf.space) —
  three tabs: vowel space, interval unit, and high-throughput. Runs Python on a
  server.
- **UoC JupyterHub:** [the analysis notebook](https://uni-koeln.jupyterhub.nrw/hub/user-redirect/git-pull?repo=https%3A%2F%2Fgithub.com%2FSFB1252%2Ftalks&branch=main&urlpath=lab%2Ftree%2Ftalks%2Fdocs%2Fworkshops%2F31-data-visualization-other-tools%2Fjupyterhub%2Flexdec-explorer.ipynb)
  - one click clones the repository into your own hub workspace and opens the
  notebook next to its data (login with your University of Cologne account).
- **Browser-only examples:** [`examples/`](examples/index.html) — Plotly, D3,
  Vega-Lite, ECharts, and Observable Plot with no server at all.

## Learning objectives

By the end of the session, you can:

1. **Read** the same figure in three ways: a grammar (`ggplot2`/`plotnine`),
   direct drawing (`matplotlib`), and a web specification.
2. **Rebuild** a familiar figure in Python and say what the library decided
   for you.
3. **Choose** a mode (static, exploration, high-throughput) and a tool by what
   the figure must do and whether someone else must be able to rebuild it.
4. **Predict** what survives a Quarto build: which figures stay sharp, which
   become interactive, and which disappear in the PDF.
5. **Explain** what it would take for a colleague to rebuild a figure made with
   a point-and-click tool.

## Three modes, not three tool families

The session is organised by what the figure has to do, because that is the
choice that constrains the tool:

- **Static** — one figure, one message, saved and archived. Defaults:
  `ggplot2`/`plotnine`, `matplotlib` with SciencePlots, TikZ if the manuscript
  is LaTeX. Success is a sharp file that someone else can rebuild.
- **Exploration** — many quick views, usually thrown away. Defaults:
  `seaborn`, Lets-Plot, `plotly`, Altair, Bokeh, and the no-code tools. Success
  is finding the pattern, not keeping the chart.
- **High-throughput** — more marks than a page can draw: gaze samples, formant
  tracks over a corpus, spectrograms. Defaults: Datashader, `deck.gl`, raster
  tools. Success is an honest summary of millions of points.

The same data can need all three. A corpus study might explore with Bokeh,
summarise with a raster, and publish with `plotnine`. The mistake is using the
exploration tool for the publication figure, or the publication tool for the
exploration.

## Session plan

| Time  | Segment                                   | What happens                                                                      |
| ----- | ----------------------------------------- | --------------------------------------------------------------------------------- |
| 14:00 | Why another session                       | The baseline figure, the three modes, and the one rule that outranks the rest     |
| 14:05 | Static: three idioms                      | `plotnine` against `matplotlib`; what SciencePlots does and does not fix          |
| 14:20 | Exploration: from defaults to interaction | `seaborn`, Lets-Plot, `plotly`, Altair, Bokeh; what each default decides          |
| 14:40 | Quarto: one source, HTML and PDF          | Static figures against widgets; OJS; conditional content                          |
| 14:50 | High-throughput: phonetics and beyond     | Datashader and rasters; `deck.gl` and WebGPU; what resolution hides               |
| 15:05 | No-code and desktop tools                 | Datawrapper, RAWGraphs, Flourish, Tableau, Gephi, QGIS; speed against the archive |
| 15:15 | Choosing and archiving                    | Decision rules, an export checklist, and where to write down what you clicked     |
| 15:22 | Questions                                 | Open floor                                                                        |

No break is scheduled; the session is 90 minutes with two hands-on pauses.

## The running example

The session reuses the simulated prominence data from Workshop 30:
1,728 trials, 24 speakers, three conditions (`plain`, `focus`, `contrast`),
with an F0 peak per trial. The data are simulated, CC0, and stored with the
ggplot2 workshop, so the figure can be rebuilt offline:

- [`data/prominence_trials.csv`](../30-data-visualization-ggplot2/data/prominence_trials.csv)
  — columns and simulation documented in the
  [data README](../30-data-visualization-ggplot2/data/README.md)

The companion script draws the same dot-and-interval figure three times: from
first principles in `matplotlib`, through `seaborn`'s high-level API, and as a
`plotnine` specification. The three versions should look nearly the same; the
code should not.

```sh
python -m venv .venv
.venv\Scripts\activate           # Windows
source .venv/bin/activate        # macOS / Linux
pip install pandas matplotlib seaborn scipy plotnine
python scripts/other-tools-demo.py
```

The script reads the CSV from the Workshop 30 folder and writes PNG and SVG
files to `figures/`. It needs no network access.

The three decks use different openly licensed datasets from phonetics and
psycholinguistics: Ohio vowel formants, English lexical-decision trials, and a
public-domain audio excerpt. They are not CRC 1252 project data. Sources,
licences, and rebuild commands are in [`data/README.md`](data/README.md).

### The point of the example

All three versions show condition means with 95% intervals. The interval
depends entirely on what you call the unit:

| Aggregation      | Interval width (plain condition) | What it answers                              |
| ---------------- | -------------------------------- | -------------------------------------------- |
| All 1,728 trials | about ±2.4 Hz                    | How precisely is this sample mean estimated? |
| 24 speaker means | about ±11.7 Hz                   | How much would this shift for new speakers?  |

Both numbers are computed correctly. Only one of them answers the question a
reader of a prominence study is asking. `seaborn` will give you the narrow
interval by default, because the default unit is the row of the data frame;
`units="speaker"` changes the resampling unit and widens the interval. The
`matplotlib` version computes a t interval on the same 24 means. The script
shows both, and that segment spends five minutes on why the difference is a
factor of five.

## The tool map

The map follows the three modes. It is a reference, not a ranking, and it is
longer than the session: the session demonstrates one or two tools per mode
and leaves the rest for the reading list.

**Static and publication**

| Tool              | Interface | Model                    | Good for                                               | Static export       | Archive cost |
| ----------------- | --------- | ------------------------ | ------------------------------------------------------ | ------------------- | ------------ |
| `ggplot2`         | R         | Grammar of graphics      | Publication figures, faceted panels                    | PDF, SVG, PNG       | Low          |
| `plotnine`        | Python    | Grammar of graphics      | Porting ggplot2 habits to Python                       | PDF, SVG, PNG       | Low          |
| `matplotlib`      | Python    | Artists on axes          | Full control, unusual layouts                          | PDF, SVG, PNG       | Low          |
| SciencePlots      | Python    | Style sheets             | Journal typography, LaTeX fonts, consistent sizing     | Inherits matplotlib | Low          |
| base R `graphics` | R         | Direct drawing           | Quick diagnostics, scripts with no dependencies        | PDF, SVG, PNG       | Low          |
| TikZ / PGFPlots   | LaTeX     | Declarative drawing      | Figures inside the manuscript source, exact typography | PDF                 | Low          |
| `ggraph`          | R         | Grammar of graphics      | Reproducible network figures                           | PDF, SVG, PNG       | Low          |
| `sf`              | R         | Geometry plus grammar    | Static maps and spatial joins                          | PDF, SVG, PNG       | Low          |
| `geopandas`       | Python    | Data frame plus geometry | Spatial joins and static maps                          | PDF, SVG, PNG       | Low          |
| Inkscape          | Desktop   | Vector editor            | Final assembly, fixing labels in a scripted figure     | PDF, SVG, PNG       | Medium       |

**Exploration: code**

| Tool            | Interface     | Model                         | Good for                                     | Static export         | Archive cost  |
| --------------- | ------------- | ----------------------------- | -------------------------------------------- | --------------------- | ------------- |
| `seaborn`       | Python        | Statistical API               | Quick distributions and group comparisons    | PDF, SVG, PNG         | Low           |
| Lets-Plot       | Python        | Grammar of graphics           | ggplot2-style API with interactive HTML      | HTML, PNG, SVG        | Low           |
| `plotly`        | R, Python, JS | Traces and layout             | Hover, zoom, linked views                    | HTML; PNG via Kaleido | Medium        |
| `Altair`        | Python        | Declarative (Vega-Lite)       | Grammar plus linked views, from a data frame | SVG, PNG, HTML        | Low to medium |
| Bokeh           | Python        | Widgets and linked selections | Linked brushing, server apps, big data       | HTML, PNG, SVG        | Medium        |
| Vega-Lite       | JSON          | Declarative spec              | Web publishing, reproducible interaction     | SVG, PNG, HTML        | Medium        |
| Observable Plot | JS            | Grammar of graphics           | Concise web charts                           | SVG, PNG, HTML        | Medium        |
| D3.js           | JS            | DOM plus data joins           | Bespoke marks and custom interaction         | SVG, PNG, HTML        | Low to medium |
| ECharts         | JS, R, Python | Option objects                | Polished dashboards, many series             | HTML, PNG             | Medium        |
| `leaflet`       | R, Python, JS | Widgets                       | Tiled, interactive maps                      | HTML                  | Medium        |

**Exploration: no-code and desktop**

| Tool               | Interface    | Model | Good for                             | Static export | Archive cost   |
| ------------------ | ------------ | ----- | ------------------------------------ | ------------- | -------------- |
| Datawrapper        | Browser      | GUI   | Fast, accessible charts for the web  | PNG, SVG, PDF | High           |
| RAWGraphs          | Browser      | GUI   | Unusual chart types from pasted data | SVG, PNG      | High           |
| Flourish           | Browser      | GUI   | Animated and scrollytelling graphics | PNG, HTML     | High           |
| Tableau / Power BI | Desktop, web | GUI   | Institutional dashboards             | PNG, PDF      | High           |
| Gephi              | Desktop      | GUI   | Exploring and laying out networks    | PDF, SVG, PNG | High           |
| QGIS               | Desktop      | GUI   | Maps, spatial joins, print layouts   | PDF, SVG, PNG | Medium to high |

**High-throughput**

| Tool               | Interface | Model                 | Good for                                  | Static export | Archive cost |
| ------------------ | --------- | --------------------- | ----------------------------------------- | ------------- | ------------ |
| Datashader         | Python    | Rasterisation         | Millions of points as a density image     | PNG, HTML     | Medium       |
| HoloViews + Panel  | Python    | Declarative plus apps | Linked exploration on top of Datashader   | HTML, PNG     | Medium       |
| `plotly-resampler` | Python    | Downsampling          | Long time series that stay interactive    | HTML          | Low          |
| `deck.gl`          | JS        | GPU layers            | Millions of spatial points in the browser | HTML          | Medium       |
| `scattermore`      | R         | Rasterisation         | Fast, honest scatters for large N         | PNG, PDF      | Low          |

"Archive cost" means the effort needed for someone else — or you in two
years — to rebuild the figure from the repository. It is not a quality
judgement: a Datawrapper chart can be the right answer for a press release
and the wrong answer for a journal figure. Nor is low archive cost the same
as low effort: a TikZ figure rebuilds exactly and is slow to write.

Out of scope, on purpose: actual 3D scenes (Three.js, `rayshader`), dashboard
frameworks (Shiny has its own workshop), and the commercial BI suites beyond
their one row. `deck.gl` and WebGPU appear here for large 2D point sets, not
for 3D. A 3D figure needs the archive rule more than a flat one does, not
less.

## What changes when the tool changes

**The grammar travels, the defaults do not.** `plotnine` accepts the same
`ggplot()` + `geom_*()` + `facet_*()` structure as `ggplot2`, but its default
theme, colour cycle, and font handling differ. A figure that looks finished
in one library can look unfinished in the other without a single line of
logic changing.

**Lets-Plot is the other grammar in Python.** JetBrains' library follows
`ggplot2`'s API closely (`ggplot() + geom_*()`), can emit interactive HTML as
well as static images, and is a reasonable choice when `plotnine`'s release
cycle or API does not fit. Pick one per project: mixing both in a pipeline
doubles the review.

**SciencePlots is a style, not a tool.** It is a set of matplotlib style
sheets (Nature, IEEE, APS) that changes fonts, sizes, and ticks. It does not
change the grammar or the statistics. Pin the style name and the package
version in the script, because a figure whose look depends on a global
`matplotlibrc` is not reproducible.

**Matplotlib makes you the layout engine.** There is no implicit statistical
layer: you compute the means and intervals, then draw them. That is more code
and more control, and it is the reason `matplotlib` can draw nearly anything.

**D3 is a toolkit, not a grammar.** D3 gives you scales, shape generators,
selections, and transitions, and leaves the chart to you. Observable Plot and
Vega-Lite exist to spare you that work, which is why most research figures
should use one of them. Reach for D3 when the mark you need does not exist: a
custom annotation layer, a bespoke small-multiple interaction, a diagram that
is more drawing than chart. Its authoring cost is high; its archive cost is
low, because the record is code. The trap is treating D3 as the default for
web figures and then maintaining a small application instead of a plot.

**Observable is two different things.** Observable Plot is a JavaScript
library: a grammar of graphics that produces a static SVG or an interactive
page, and that can live in a repository as one file. Observable notebooks and
Observable Framework are documents: convenient, collaborative, and dependent
on an account or a build step. Use Plot when the figure must rebuild from the
paper's repository; use a notebook when the analysis benefits from the
conversation, and export the figure and the data alongside it.

**High-level APIs hide decisions.** `seaborn`'s confidence intervals,
aggregation, and smoothing are choices made by the library. They are good
defaults for exploration and dangerous defaults for a paper. Read the
docstring for `errorbar`, `units`, and `estimator` before the figure goes into
a manuscript.

**Bokeh is for linked interaction.** Bokeh's strength is shared data sources
and linked selections across panels, and its natural partner is Datashader
when the data outgrow the browser. Bokeh's server is not a figure: if the
figure must be archived, export a static image or a self-contained HTML file.

**Interactivity is a claim about the reader.** Hover labels and zoom help a
reader explore; they do not help a reader who prints the page or reads a PDF.
Every interactive figure needs a static fallback, and the fallback is the one
that goes into the paper.

**GUI tools move the record from code to clicks.** Datawrapper, RAWGraphs,
Flourish, and Gephi can produce a better-looking figure in ten minutes than a
script can in an hour. What they do not produce is a text file that rebuilds
the figure. If you use one, archive the input data, the exported project or
settings, the tool version, and a screenshot of the configuration; describe
the mapping in the figure caption or methods.

**Institutional GUI tools are a licence decision.** Tableau and Power BI can
draw almost any chart, and the chart is rarely the constraint: the licence,
the extract, and the workbook are. If your lab already runs one, use it for
exploration and dashboards, then export the figure and archive the workbook,
the extract, and the connection details with the paper. A licence renewal
should never be the reason a published figure cannot be rebuilt.

**Export formats are part of the figure.** Vector formats (PDF, SVG) survive
zooming and typesetting; PNG needs enough resolution (300 dpi at final size);
interactive HTML must be self-contained or it will break when the folder
moves. Fonts, IPA glyphs, and colour profiles are the usual casualties.

## High-throughput figures

"High-throughput" here means more points than a browser or a PDF can draw well:
hundreds of thousands to millions, not "big data". Eye-tracking samples, pitch
tracks over a corpus, EEG, and spectrograms all qualify.

The rule is the same every time: **summarise first, then draw**.

- **Datashader** turns points into a grid of cells and colours each cell by how
  many points it contains; pair it with Bokeh, HoloViews, or Panel to explore.
- **`plotly-resampler`** downsamples long time series while keeping the plot
  interactive.
- **`scattermore` and `ggpointdensity`** do the same in R.
- **`deck.gl`** renders millions of spatial points on the GPU in the browser.
- **A spectrogram is already a picture of cells.** Praat, `seewave`, `tuneR`,
  `librosa`, and the `emuR`/`wrassp` stack compute and display them; the
  question is colour scale, the range from quiet to loud, and resolution, not
  mark count.

Two traps. First, the pixel grid is a choice: change the resolution and the
apparent pattern changes. Second, a rasterised density is not a scatter plot;
it answers "where are the points dense?" and cannot show a single outlier.
Report the bin size or resolution with the figure.

**WebGPU** lets a web page use the graphics card directly. `deck.gl` and
Three.js can use it, and it can also do the counting on the GPU. Browser support
still varies, so treat it as an exploration tool, not something to submit.
Nothing in this section belongs in a journal figure; it belongs in the analysis
that produces one.

## Quarto compatibility

Quarto is the container that makes the three modes one project. A single
`.qmd` can hold a `plotnine` figure, a `plotly` widget, and an OJS panel, and
render to HTML for the web and PDF for the paper. What survives the export
depends on the tool:

| Tool                          | HTML                   | PDF                           | Note                             |
| ----------------------------- | ---------------------- | ----------------------------- | -------------------------------- |
| matplotlib, seaborn, plotnine | static image           | static image                  | set size and dpi in the chunk    |
| Lets-Plot                     | static image or widget | static image                  | `LetsPlot.setup_html()` for HTML |
| `ggplot2`                     | static image           | static image                  | —                                |
| `plotly`                      | widget                 | static via Kaleido and Chrome | test the PDF build               |
| `Altair`                      | widget                 | static via `vl-convert`       | —                                |
| Bokeh                         | widget                 | static export needed          | Quarto does not convert it       |
| Observable Plot via OJS       | interactive            | not rendered                  | keep a static fallback           |
| Datawrapper, Flourish         | iframe                 | not rendered                  | HTML only                        |
| `deck.gl`, WebGPU             | interactive            | not rendered                  | screenshot for print             |

Rules that save time:

1. **One source, two outputs.** Write the static figure once; include the
   widget only for HTML, in a `content-visible` div with
   `when-format="html"`.
2. **OJS is HTML-only.** `{ojs}` cells give you `Plot`, `Inputs`,
   `FileAttachment`, and D3 via `require()`, and `ojs_define()` passes Python
   or R data to them. They do not render in PDF.
3. **Widgets need a static path.** Plotly needs Kaleido and Chrome, Altair
   needs `vl-convert`, Bokeh needs a PNG or SVG export. Install these in the
   environment that builds the PDF, or the build fails at the worst moment.
4. **Self-contained HTML.** `embed-resources: true` (as in the Workshop 30
   decks) keeps a page working when the folder moves.

## Hosting: where the figure or app runs

A static figure needs a file host. An interactive app needs a runtime, and
that is the decision that rules out most free options:

| Need                   | Options                                                                                                               |
| ---------------------- | --------------------------------------------------------------------------------------------------------------------- |
| Server-side Python app | Dash, Streamlit, Panel, Shiny for Python, Solara, NiceGUI, Gradio, Voila, FastAPI + HTMX                              |
| Server-side R app      | Shiny (Shiny Server or Posit Connect), `plumber`                                                                      |
| No server at all       | `shinylive`, `stlite`, marimo WASM, JupyterLite/Pyodide, Observable Framework, Quarto dashboards + OJS, Vega-Lite, D3 |
| Hosted for you         | Hugging Face Spaces, shinyapps.io, Posit Connect Cloud, Streamlit Community Cloud, Binder, Codespaces                 |
| University             | DCH hosting, ITCC webspace, JupyterHub.nrw, git.nrw Pages                                                             |

**At the University of Cologne** (verify before relying on any of these):

- **[ITCC web projects](https://itcc.uni-koeln.de/en/services/internet-access-web/web-projects)**
  — webspace with PHP and MariaDB. Good for static or PHP sites, not for a
  Shiny or Bokeh server.
- **[DCH resource support](https://dch.phil-fak.uni-koeln.de/fdm-services-uebersicht/ressourcenbetreuung)**
  — static and dynamic web hosting (Perl, PHP, **Python**, MySQL/MariaDB) and
  Compose-stack deployment for more complex applications. The DCH does not
  promise long-term maintenance after launch, and R/Shiny is not in the
  dynamic-hosting list; ask about a Compose stack.
- **[JupyterHub.nrw](https://jupyterhub.nrw/)** — multi-user notebooks for
  research and teaching. It is listed in the
  [C³RDM service catalogue](https://fdm.uni-koeln.de/en/rdm-services/service-catalogue).
  Cologne is not one of the consortium's founding universities, but the UoC hub
  (`uni-koeln.jupyterhub.nrw`) serves Uni-Kennungen, and login runs through the
  DFN-AAI WAYF, where any member institution can be selected (verified
  1 December 2026). Participants without an institutional account cannot use
  it, so keep a static or browser-only route alongside.
- **[git.nrw](https://git.nrw/)** — GitLab Ultimate with CI/CD and GitLab
  Pages (static only). Useful when the repository and the site should stay
  under a university account.
- **Sciebo and SoFS** — storage and sharing, not application hosting.

The CRC's own projects usually go through the DCH; the ITCC helpdesk is the
route for webspace and accounts. Ask early: hosting a live system is a
project decision, not an afternoon one.

**First trial (30 November 2026).** The UoC JupyterHub accepts a hub token for
the REST API: server status, kernels (`ir`, `python3`), and file upload work.
The kernel websocket redirects to the OIDC provider even with the token, so
notebooks have to be run in the browser. Participants need none of that: the
nbgitpuller link on this page logs them in with their own Kennung and clones the
repository into their own workspace, data included.
The Gradio app is deployed as a public Hugging Face Space
([jobsch/vis](https://huggingface.co/spaces/jobsch/vis)), live at
[jobsch-vis.hf.space](https://jobsch-vis.hf.space).

## Choosing a tool

1. **Will someone else rebuild this figure?** If yes, script it, and keep the
   script next to the data.
2. **Does the reader need to explore?** If yes, build the interactive version
   and a static fallback; if no, skip the interactivity.
3. **Is the figure a one-off for a slide or a press release?** A GUI tool is
   fine. Archive the project file and the data, and write down the settings.
4. **Is it going into a paper?** Prefer vector output and few dependencies.
   A figure that needs three packages to rebuild is easier to defend than one
   that needs thirteen.
5. **Is the data shape unusual?** Networks and maps have domain tools
   (`ggraph`, Gephi, `sf`, `geopandas`); a general chart library will fight
   you.
6. **Did the tool choose the statistic?** It chose the interval, the
   smoother, and the bin width. Check each one against the claim in the
   caption.

If two rules conflict, the archive wins. A prettier figure that cannot be
rebuilt is a liability in a replication package.

## Materials

- **Deck 1, static:** [`slides-static.html`](slides-static.html) — the Ohio
  vowel data in `ggplot2`, `plotnine`, and `matplotlib` with SciencePlots, plus
  the export checklist
- **Deck 2, exploration:** [`slides-exploration.html`](slides-exploration.html)
  — the lexical-decision data in `seaborn`, Lets-Plot, `plotly`, and Bokeh,
  with the unit-of-analysis problem
- **Deck 3, high-throughput:**
  [`slides-throughput.html`](slides-throughput.html) — 480,000 audio samples,
  Datashader rasters, spectrograms, and the resolution trade-offs
- **Widgets:** [`lexdec-plotly.html`](widgets/lexdec-plotly.html) and
  [`lexdec-bokeh.html`](widgets/lexdec-bokeh.html) — the interactive versions
  used in the exploration deck
- **Gradio app:** [`space/app.py`](space/app.py) - a server-side app with three
  tabs (vowel space, interval unit, high-throughput); live at
  [jobsch-vis.hf.space](https://jobsch-vis.hf.space), source at
  [jobsch/vis](https://huggingface.co/spaces/jobsch/vis)
- **JupyterHub notebook:** [`jupyterhub/lexdec-explorer.ipynb`](jupyterhub/lexdec-explorer.ipynb)
  - the two decisions as a notebook; the page links an nbgitpuller URL that
    copies it into your own hub workspace, data included
- **Live examples:** [`examples/`](examples/index.html) — the same data drawn
  with Observable Plot, D3, Vega-Lite, ECharts, Plotly, and Bokeh in the
  browser, plus a table of what a static host such as GitHub Pages can run
- **Demo script:** [`scripts/other-tools-demo.py`](scripts/other-tools-demo.py)
  — one figure in `matplotlib`, `seaborn`, and `plotnine`, with the two
  interval definitions
- **Data:** [`data/README.md`](data/README.md) — Ohio vowels, lexical decision,
  and a public-domain audio excerpt, with sources and licences
- **Figure scripts:** `scripts/make-static-figures.R`,
  `scripts/make-static-figures.py`, `scripts/make-exploration-figures.py`, and
  `scripts/make-throughput-figures.py`; `figures/` is generated, not committed
- **Setup:** Python 3.10 or newer with `pandas`, `matplotlib`, `seaborn`,
  `scipy`, `plotnine`, `lets-plot`, `plotly`, `bokeh`, `datashader`, and
  `soundfile`; R with `ggplot2`, `patchwork`, `svglite`, and `systemfonts` for
  the static deck

## Primary sources & further reading

**Grammar in another language**

- [plotnine documentation](https://plotnine.org/) — the grammar of graphics
  in Python
- [Altair](https://altair-viz.github.io/) — Vega-Lite from Python, including
  linked selections
- [Lets-Plot](https://lets-plot.org/) — a ggplot2-style API from JetBrains,
  with static and HTML output
- [matplotlib: Anatomy of a figure](https://matplotlib.org/stable/users/explain/quick_start.html)
  — the artist model explained from the parts
- [seaborn: Visualizing statistical relationships](https://seaborn.pydata.org/tutorial/relational.html)
  — estimators, units, and confidence intervals

**Interactive and declarative**

- [plotly for R](https://plotly.com/r/) and [plotly for Python](https://plotly.com/python/)
- [Bokeh](https://docs.bokeh.org/) — linked selections, widgets, and the
  Datashader integration
- [Observable Plot](https://github.com/observablehq/plot) — a concise grammar
  for web charts, with documentation and examples in the repository
- [Observable Framework](https://github.com/observablehq/framework) —
  documents and dashboards built from Markdown
- [Vega-Lite](https://vega.github.io/vega-lite/) — the declarative
  specification behind many web tools
- [D3.js](https://d3js.org/) — scales, shapes, selections, and transitions,
  with the chart left to you
- [D3 Graph Gallery](https://d3-graph-gallery.com/) — worked examples with
  source, organised by chart type
- [Apache ECharts](https://echarts.apache.org/) — polished web charts, with R
  and Python wrappers
- [Datawrapper Academy](https://academy.datawrapper.de/) — practical guidance
  on chart choice, colour, and accessibility

**High-throughput and phonetics**

- [Datashader](https://datashader.org/) — rasterise millions of points into a
  density image
- [HoloViews](https://holoviews.org/) and [Panel](https://panel.holoviz.org/)
  — the layers and apps around Datashader
- [plotly-resampler](https://github.com/predict-idlab/plotly-resampler) —
  downsample long time series without losing the plot
- [deck.gl](https://deck.gl/) — GPU layers for large spatial data
- [WebGPU on MDN](https://developer.mozilla.org/en-US/docs/Web/API/WebGPU_API)
  — the browser API behind the next round of rendering
- [scattermore](https://github.com/exaexa/scattermore) and
  [ggpointdensity](https://github.com/LKremer/ggpointdensity) — rasterised and
  density-coloured points in R
- [emuR](https://emuR.github.io/) — query and plot from speech databases
- [librosa](https://librosa.org/) and
  [seewave](https://cran.r-project.org/package=seewave) — spectrograms from
  audio in Python and R

**Networks and maps**

- [ggraph](https://ggraph.data-imaginist.com/) — network and tree layouts on
  top of `ggplot2`
- [Gephi](https://gephi.org/) — exploratory network analysis and layout
- [sf](https://r-spatial.github.io/sf/) and
  [leaflet for R](https://rstudio.github.io/leaflet/) — reproducible and
  interactive maps in R
- [geopandas](https://geopandas.org/) — spatial data frames in Python
- [QGIS](https://qgis.org/) — desktop GIS for maps, spatial joins, and print
  layouts

**Typesetting and post-processing**

- [SciencePlots](https://github.com/garrettj403/SciencePlots) — matplotlib
  style sheets for journals, including LaTeX fonts
- [PGFPlots](https://ctan.org/pkg/pgfplots) — plots written in LaTeX, with no
  export step and exact typography
- [Inkscape](https://inkscape.org/) — edit the SVG a script produced, then
  record what you changed

**Quarto**

- [Quarto guide](https://quarto.org/docs/guide/) — one source, many formats
- [Observable JS in Quarto](https://quarto.org/docs/interactive/ojs/) —
  `{ojs}` cells, `Plot`, `Inputs`, and file attachments
- [Jupyter widgets in Quarto](https://quarto.org/docs/interactive/widgets/jupyter.html)
  — what embeds, and what only works in HTML

**Choosing and designing figures**

- [Fundamentals of Data Visualization](https://clauswilke.com/dataviz/) —
  Wilke's guide to figure design and its failure modes
- [Data Visualization: A Practical Introduction](https://socviz.co/) —
  Healy's introduction, with R code throughout
- [From Data to Viz](https://www.data-to-viz.com/) — chart choice from the
  shape of the data
- Rougier, N. P., Droettboom, M., & Bourne, P. E. (2014). Ten simple rules
  for better figures. _PLOS Computational Biology_, 10(9), e1003833.
  [doi:10.1371/journal.pcbi.1003833](https://doi.org/10.1371/journal.pcbi.1003833)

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
