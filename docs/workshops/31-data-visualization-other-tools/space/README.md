---
title: Lexical decision explorer
emoji: 📊
colorFrom: blue
colorTo: gray
sdk: gradio
sdk_version: 5.50.0
app_file: app.py
pinned: false
license: cc-by-4.0
short_description: Filter the open lexical-decision data and redraw the figure
---

# Lexical decision explorer

A small Gradio app for the Workshop 31 session on data visualization with other
tools. It runs a Python process on Hugging Face Spaces: the reader moves a
frequency slider, the server filters 1,659 trials, and matplotlib redraws the
figure.

**Status:** deployed as <https://huggingface.co/spaces/jobsch/vis>, running at
<https://jobsch-vis.hf.space>. It is a ZeroGPU Space; the dummy `@spaces.GPU`
function at the top of `app.py` only satisfies the ZeroGPU startup check, the
app itself is CPU-only. Gradio's SSR/Node layer is disabled in `launch()`.

That is the contrast with the static examples in `../examples/`: a static page
ships the data to the browser and draws it there; this app keeps the data on
the server and sends back a PNG.

## Data

`languageR::lexdec` (Baayen), 1,659 trials from 21 subjects and 79 words. The
CSV is the same file used in `../data/lexdec.csv`. Reaction time is log
milliseconds; the app converts to milliseconds.

## Run locally

```sh
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

## Deploy to Spaces

This folder is a complete Space. Create a Space with the Gradio SDK, then
upload `app.py`, `requirements.txt`, `README.md`, and `lexdec.csv` — or push
the folder with `huggingface_hub`:

```python
from huggingface_hub import HfApi

api = HfApi()
api.create_repo("viz-lexdec", repo_type="space", space_sdk="gradio")
api.upload_folder(
    folder_path="space",
    repo_id="<user>/viz-lexdec",
    repo_type="space",
)
```

The Space builds on CPU basic hardware; no GPU or secrets are needed.
