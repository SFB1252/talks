---
title: Sketch a figure, keep the script
emoji: 🧭
colorFrom: blue
colorTo: gray
sdk: gradio
sdk_version: 5.50.0
app_file: app.py
pinned: false
license: cc-by-4.0
short_description: Point at data, get the figure and the code
---

# Sketch a figure, keep the script

An **esquisse** for Workshop 31. You bring a table — one of the bundled
examples or your own CSV — map the columns, choose an engine. The server draws
the figure and writes the script that reproduces it: Python for the engine you
picked, and **ggplot2** for the reader who will rebuild it. The plotted rows
download with it.

This is the argument the workshop makes about no-code tools, executed rather
than asserted: a GUI is only a dead end when it keeps the result to itself.

## The three tabs

- **Build** — dataset or upload, `x` / `y` / colour / facet, a row filter, an
  optional z-score within group (Lobanov normalisation when the groups are
  speakers). Engines: seaborn, plotnine, plotly. Geoms: points, box, violin,
  mean ± 95% CI, density, points + fit. Figure left, script right, downloads
  for `.py`, `.R` and the plotted rows.
- **Audit** — what the figure decided for you. The same group means with the
  interval computed over **rows** (trials) and over the **sampling unit**
  (subjects, speakers, items), with the one-line fix. On `lexdec` the estimate
  is unchanged and the interval goes from ±11 ms to ±48 ms.
- **Scale** — the current two numeric columns through Datashader with a
  raster-width slider, plus a spectrogram whose window trades time against
  frequency.

## Why it needs a server

It parses a file you bring, runs pandas, seaborn, plotnine, plotly and
Datashader, and returns a runnable script. A static page can only ship figures
that were already made; that is the whole difference between the `examples/`
page and this Space.

## Data

| File | Source | Rows |
| --- | --- | --- |
| `lexdec-rt.csv` | `languageR::lexdec`, plus `RT_ms = exp(RT)` | 1,659 trials, 21 subjects |
| `ohiovowels.csv` | `vowels::ohiovowels` | 447 tokens, 2 speakers |
| `prominence_trials.csv` | Workshop 30 simulated prominence data | 1,728 trials, 24 speakers |
| `wonderland_excerpt.wav` | public-domain audiobook excerpt | 30 s |

`lexdec-rt.csv` is a derived copy: the workshop's canonical file stays
`../data/lexdec.csv`, and the script this app emits reads `RT_ms` from the copy
it ships with.

## Run and deploy

```sh
pip install -r requirements.txt
python app.py
```

`python deploy.py [repo_id]` uploads the folder to an existing or new Space.
The token comes from `HF_TOKEN`, `%TEMP%/hf-token.txt`, or an unlocked
Bitwarden CLI vault — an item named like `huggingface`, overridable with
`HF_BW_ITEM`. The uploader needs only `huggingface_hub`; if your interpreter
lacks it, the script re-runs itself through `uv` (or tells you which
interpreter to install it into).

**Status:** live at <https://jobsch-vis.hf.space>, source at
<https://huggingface.co/spaces/jobsch/vis>. It runs on a ZeroGPU Space; the
dummy `@spaces.GPU` function only satisfies the ZeroGPU startup check, the app
itself is CPU-only. Gradio's SSR/Node layer is disabled in `launch()`.

## Limits

- Uploads are capped at 200,000 rows by the reader; larger tables belong in
  the Scale tab, not in a scatter with a legend.
- A density in plotly is a density-scaled histogram: plotly has no 1-D KDE, and
  the app says so instead of pretending otherwise.
- The ggplot2 column is the equivalent figure, not a byte-for-byte port. It is
  there so the reader can see which parts of the specification travel.
