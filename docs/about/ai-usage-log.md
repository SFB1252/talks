# AI Usage Log

This page records where and how AI tools were used in the development of this
website. It exists to make our AI use transparent and auditable, in line with
the [AI-Assisted Development Guidelines](ai-assisted-development.md) and the
University of Cologne KI-Richtlinie (§9.2 marking, §12.4 documentation).

## How to read this log

Each entry lists the page that was worked on, what the AI tool actually did,
what a human did afterwards, and who reviewed the result. Where the underlying
language model of a tool could not be confirmed, we say so instead of guessing.

## Log

### 9 September 2026 — Front page (`docs/index.md`)

- **Tool:** Cline (AI coding assistant running in VS Code). The assistant
  could not confirm which underlying language model it was running on, so no
  model name is given.
- **What the AI did:** The organizers supplied the mailing-list text and the
  Zoom meeting details as plain text. The assistant placed that text into two
  new sections on the front page ("Mailing List for Participants not in the
  SFB" and "Hybrid Participation - Join via Zoom"), added the headings,
  bullet lists, and links around that text, and formatted it as Markdown.
- **What a human did:** The organizers wrote the source text themselves,
  reviewed the finished sections, and corrected the wording of the
  mailing-list section before it was saved.
- **Verification:** Links were checked; the page was read in full before
  saving. The Zoom credentials and mailing-list URL were taken verbatim from
  the organizers' input.
- **Reviewed by:** JS.

### 17 November 2026 — Workshop 30, Data Visualization with ggplot2

- **Pages:** `docs/workshops/30-data-visualization-ggplot2/index.md`,
  `slides.qmd`, and `slides-advanced.qmd`.
- **Tool:** DeepSeek v4.1 Flash (model ID `deepseek-v4.1-flash-1017`), accessed
  through [SAIA](https://saia.gwdg.de) on AcademicCloud.
- **What the AI did:** Drafted almost all of the prose and structure of the
  workshop index page and both slide decks, including section headings,
  explanatory text, and the narrative that connects the code examples.
- **What a human did:** The author is the named speaker and is responsible for
  the published material. <!-- TODO: describe the review and the substantive
  edits actually made (for example, corrections to the ggplot2 code, reordering
  of slides, or rewrites of specific sections). -->
- **Verification:** Not yet recorded. <!-- TODO: record what was checked and
  how (for example, running the R scripts, checking the cited sources, and
  testing the rendered decks). -->
- **Declaration:** `ai-assistance: heavy` — see
  [AI Assistance Levels](ai-assistance-levels.md).
- **Reviewed by:** JS.

### 30 November 2026 — Workshop 31, Data Visualization with Other Tools

- **Pages:** `README.md`;
  `docs/workshops/31-data-visualization-other-tools/index.md`;
  `slides-static.qmd`, `slides-exploration.qmd`, `slides-throughput.qmd` and
  their rendered HTML; the scripts in `scripts/` (the data preparation, audio
  excerpt, three figure generators, and `other-tools-demo.py`); `data/README.md`
  and the files in `data/`; the two files in `widgets/`; `examples/index.html`
  and the vendored libraries in `examples/vendor/`; the Gradio app and
  deployment helper in `space/`; the JupyterHub client, notebook, and uploader
  in `jupyterhub/`; the shared
  `docs/stylesheets/slides.css`; the `css:` line in the three Workshop 30
  decks that now use it; the workshop numbering in
  `docs/agenda/winter-2026-27-schedule.md`; `.lychee.toml`; and the link fixes
  in `docs/resources/repositories/repo.md`, `docs/resources/additional-links/additional-links.md`,
  `docs/workshops/02-research-data-management/index.md`,
  `docs/workshops/10-coding-python-vscode-llms/index.md`, and
  `docs/workshops/30-data-visualization-ggplot2/slides-advanced.qmd`.
- **Tool:** DeepSeek v4.1 Flash (model ID `deepseek-v4.1-flash-1017`), accessed
  through [SAIA](https://saia.gwdg.de) on AcademicCloud.
- **What the AI did:** Drafted the session description, learning objectives,
  run-of-show, tool map, and reading list; wrote the Python demo script that
  draws the same figure in `matplotlib`, `seaborn`, and `plotnine`; and
  corrected the workshop numbers in the schedule, which had drifted from the
  folders and the calendar. Follow-up rounds added D3.js and the other missing
  tools (base R graphics, Altair, ECharts, QGIS, TikZ/PGFPlots, Inkscape,
  Tableau/Power BI), restructured the session around static, exploration, and
  high-throughput modes, added Bokeh, Lets-Plot, SciencePlots, Datashader, and
  `deck.gl` to the tool map, and added the Quarto compatibility table, the
  high-throughput section, and the WebGPU note. It then drafted the three
  reveal.js decks (`slides-static.qmd`, `slides-exploration.qmd`,
  `slides-throughput.qmd`), the helper scripts that prepare the open datasets
  (Ohio vowels, English lexical decision, a public-domain LibriVox excerpt)
  and generate every figure, the `data/README.md` provenance page, and the
  standalone Plotly and Bokeh widgets. A later pass simplified the data README
  (one intro, a compact file table, per-file sections, and a commented rebuild
  block) and moved the duplicated deck CSS into the shared
  `docs/stylesheets/slides.css`, updating the `css:` line in the Workshop 30
  and Workshop 31 decks. It also built a static-hosted examples page
  (`examples/index.html`) that draws the lexical-decision data with Observable
  Plot, D3, Vega-Lite, and ECharts, embeds the Plotly and Bokeh widgets, and
  vendors the browser libraries for offline use. It also added a hosting
  section to the workshop page and a "Where the app runs" slide to the
  exploration deck, summarising static, WASM, and server deployment and the
  University of Cologne services (ITCC, DCH, JupyterHub.nrw, git.nrw). It then
  built a Gradio app, deployed it to the `jobsch/vis` Space, uploaded the
  analysis notebook to the UoC JupyterHub, and checked the public
  JupyterHub.nrw access list (the University of Cologne runs its own
  `uni-koeln.jupyterhub.nrw` instance and hub token). It also rewrote the root
  README for the current series, added a high-throughput tab to the Space
  (Datashader resolution slider and spectrogram window), added live-demo slides
  to the exploration and high-throughput decks, and simplified the language in
  all three decks. Finally it fixed the link-check failures: generated deck
  figures are excluded from lychee, the dead Sciebo, DataStorage, GitLab, and
  GO FAIR URLs were replaced, a GitHub blob link that kept returning 503 was
  changed to its raw URL, and the public deck/notebook/Space links were checked.
- **What a human did:** The author is the named speaker and is responsible for
  the published material. <!-- TODO: describe the review and the substantive
  edits actually made (for example, reordering the session plan, changing the
  running example, or cutting a tool from the table). -->
- **Verification:** The demo script was run against
  `30-data-visualization-ggplot2/data/prominence_trials.csv` and all three
  output figures were inspected, the plotnine panel with plotnine 0.15.9; the
  interval widths quoted on the page (±2.4 Hz and ±11.7 Hz) were computed from
  that run. The three decks were rendered with Quarto 1.8.25, their figures
  inspected, and the quoted numbers (93/329 Hz, 570 ms, ±16.1/±27.5 ms,
  480,000 samples, 1.2 million resampled points) recomputed from the helper
  scripts. Each deck was checked for embedded images and fonts (no external
  figure or font URLs) and every figure carries alt text; the widget files open
  standalone. After the CSS move, the three Workshop 31 decks were re-rendered
  and still embedded all five local font faces; the Workshop 30 decks were not
  re-rendered because their R chunks need packages that are not installed
  here. The examples page was served locally and checked with Playwright:
  1,659 Plot dots, 7 D3 bars, 2 canvases, 2 iframes, and no console or request
  errors. All three decks were re-rendered after the language pass, and the two
  "Try it live" slides were screenshotted in the browser. The University of Cologne hosting statements were checked on
  30 November 2026 against the ITCC web-projects page, the DCH
  resource-support page, JupyterHub.nrw, git.nrw, and the C³RDM service
  catalogue; availability and terms should be reconfirmed before the session.
  The Gradio app was served locally, deployed to `jobsch/vis`, and checked at
  <https://jobsch-vis.hf.space> (Space stage RUNNING, public URL 200, live page
  screenshotted; selecting "plant" reduced the table to 735 trials; the
  high-throughput tab was tested at 1,200 × 900 pixels, 1.1 points per pixel,
  and with the 1,024-sample spectrogram window). On
  JupyterHub.nrw the hub API, server status, kernels, and file upload were
  verified with a hub token; the kernel websocket redirects to OIDC, so remote
  execution was not possible, but the notebook was uploaded. The public
  JupyterHub.nrw access list covers nine NRW universities; the UoC subdomain is
  a separate instance and does work with a UoC hub token for the REST API. No
  browser-based layout check of the reveal.js decks was possible in this
  environment, so the author should open each deck once before the session. Quarto export
  behaviour was checked against the Quarto documentation (Observable JS,
  Jupyter widgets, and the absence of general interactivity in PDF). Each
  external link was requested once on 30 November 2026 and returned 200. A full
  lychee 0.24.2 run over `docs/**/*.md` reports 635 links, 0 errors; a copy of
  the three deck sources with the generated `figures/` folder removed also
  reports 0 errors. The CI link checker remains the authoritative check.
  <!-- TODO: confirm the links after the first CI run. -->
- **Caveat:** The decks use openly licensed datasets from phonetics and
  psycholinguistics (Ohio vowels, English lexical decision, a public-domain
  LibriVox excerpt); they are not CRC 1252 project data. The high-throughput
  deck's 1.2-million-point cloud is a bootstrap resample of the lexical-decision
  data, not new observations. The deck and `data/README.md` label it as a
  rendering stress test.
- **Declaration:** `ai-assistance: heavy` — see
  [AI Assistance Levels](ai-assistance-levels.md).
- **Reviewed by:** pending.

## Earlier site development

This website was developed with the assistance of AI tools (including GitHub
Copilot and AI coding agents) before this log was introduced. That use is
described in general terms on the
[Contributing page](contributing.md). Older pages are not listed individually
here; new AI-assisted changes will be added to this log as they happen.

## For contributors

If you use AI tools when contributing, please add an entry to this log
describing what the tool did and how you verified the result. See the
[Contributing guide](contributing.md) for the expectations around AI
assistance.
