---
title: Two visualization decisions
emoji: 📊
colorFrom: blue
colorTo: gray
sdk: gradio
sdk_version: 5.50.0
app_file: app.py
pinned: false
license: cc-by-4.0
short_description: Flip a decision and watch the figure change
---

# Two visualization decisions

A small Gradio app for Workshop 31. Each tab lets the reader flip one decision
and see the figure change:

- **Vowel space** — toggle raw formants and Lobanov normalisation. Raw, the two
  speakers occupy different regions (93 Hz in F1, 329 Hz in F2). Normalised,
  the ellipses coincide.
- **Interval unit** — toggle a trial-level and a subject-level interval for the
  frequency effect. The estimate stays at about −83 ms; the interval is ±16 ms
  over trials and ±28 ms over subjects.
- **High-throughput** — 1.2 million resampled points through Datashader with a
  resolution slider, and a speech spectrogram with a short or long window.

That is the contrast with `../examples/`: a static page ships the data to the
browser; this app keeps it on the server and sends back a PNG.

**Status:** live at <https://jobsch-vis.hf.space>, source at
<https://huggingface.co/spaces/jobsch/vis>. It runs on a ZeroGPU Space; the
dummy `@spaces.GPU` function only satisfies the ZeroGPU startup check, the app
itself is CPU-only. Gradio's SSR/Node layer is disabled in `launch()`.

## Data

- `ohiovowels.csv` — `vowels::ohiovowels`, 447 tokens, 2 speakers
- `lexdec.csv` — `languageR::lexdec`, 1,659 trials, 21 subjects

## Run and deploy

```sh
pip install -r requirements.txt
python app.py
```

`python deploy.py [repo_id]` uploads the folder to an existing or new Space.
The token is read from `HF_TOKEN` or `%TEMP%/hf-token.txt`.
