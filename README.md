# Research Data and Methods Workshop Series

Workshop series of CRC 1252 *Prominence in Language*, University of Cologne.
Ninety-minute sessions on research data, methods, and research software,
every second Wednesday at 14:00 in the House of Prominence.

[![Site](https://img.shields.io/badge/site-online-blue)](https://sfb1252.github.io/talks)
[![Schedule](https://img.shields.io/badge/schedule-Winter_2026--27-blueviolet)](docs/agenda/winter-2026-27-schedule.md)
[![Workshops](https://img.shields.io/badge/workshops-33-orange)](https://sfb1252.github.io/talks/workshops/)

## Current series

**Winter 2026-27** — 26 SMLP recap · 27 lme4 model criticism · 28 data
management plans · 29 backups · 30 ggplot2 · 31 other visualization tools ·
32 data protection · 33 open debugging.

Dates, speakers, and materials: [`docs/agenda/winter-2026-27-schedule.md`](docs/agenda/winter-2026-27-schedule.md).
All sessions: <https://sfb1252.github.io/talks/workshops/>.

## Repository

- `docs/` — site source (MkDocs Material), one folder per workshop
- `docs/workshops/` — slides, scripts, data, and examples
- `mkdocs.yml`, `requirements.txt` — build configuration
- `site/` — generated output, not edited by hand

## Build

```sh
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
mkdocs serve                      # http://127.0.0.1:8000
```

`mkdocs build` writes `site/`. A push to `main` deploys through GitHub Actions
to <https://sfb1252.github.io/talks>.

## Contributing and licence

Presenters: see [`docs/resources/presenter-resources/README.md`](docs/resources/presenter-resources/README.md).
Contributions: see [`docs/about/contributing.md`](docs/about/contributing.md).
AI-assisted changes are declared on the page and recorded in the
[AI usage log](docs/about/ai-usage-log.md).

Text and workshop materials are CC BY 4.0 ([`LICENSE`](LICENSE)); code is MIT
([`LICENSE-CODE`](LICENSE-CODE)).

Contact: jschepen@uni-koeln.de · Project S, CRC 1252.
