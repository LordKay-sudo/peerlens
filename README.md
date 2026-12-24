# PeerLens

**Open infrastructure for transparent research quality signals.**

PeerLens helps researchers, reviewers, and institutions assess papers with **explainable automated checks** — not a single opaque score. It fetches metadata from open sources (Crossref, arXiv), runs pluggable quality signal checkers, and returns a structured report you can inspect, extend, and fork.

[![CI](https://github.com/LordKay-sudo/peerlens/actions/workflows/ci.yml/badge.svg)](https://github.com/LordKay-sudo/peerlens/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Portfolio](https://img.shields.io/badge/portfolio-portfolio.lordkay.com-38bdf8)](https://portfolio.lordkay.com)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-3776ab?logo=python&logoColor=white)](pyproject.toml)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white)](src/peerlens)
[![Next.js](https://img.shields.io/badge/Next.js-16-black?logo=next.js&logoColor=white)](web/package.json)
[![RAG](https://img.shields.io/badge/RAG-cited_Q&A-412991)](src/peerlens)
[![Crossref](https://img.shields.io/badge/Crossref-metadata-0077C8)](src/peerlens/services/ingestion)
[![arXiv](https://img.shields.io/badge/arXiv-ingest-B31B1B)](src/peerlens/services/ingestion)

> Decision support for science, not a proprietary credit rating.

## Preview

![PeerLens hero](docs/assets/hero.png)

![PeerLens analyze flow](docs/assets/demo.gif)

![Quality report view](docs/assets/report.png)

## What it does today (v0.3)

- Ingest papers by **DOI** or **arXiv ID** (URL formats supported)
- **Auto-fetch arXiv PDFs** and extract section headings (methods, results, etc.)
- **Upload PDFs** for full-text artifact and section analysis
- Run automated **quality signals**: metadata completeness, **Crossref retraction checks**, **code/data artifact links**
- **RAG Q&A** — ask questions about a paper with cited excerpts (`POST /api/v1/papers/ask`)
- Expose a **FastAPI** service, **CLI**, and **web UI**

## Quick start

### Requirements

- Python 3.11+
- pip (or [uv](https://github.com/astral-sh/uv))

### Install

```bash
git clone https://github.com/LordKay-sudo/peerlens.git
cd peerlens
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

pip install -e ".[dev]"
cp .env.example .env
```

### Run the API

```bash
peerlens serve --reload
```

Open [http://localhost:8000/docs](http://localhost:8000/docs) for interactive API docs.

### Run the web UI

In a second terminal:

```bash
cd web
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000). The frontend proxies `/api/*` to the FastAPI backend on port 8000.

### Analyze a paper (CLI)

```bash
peerlens analyze 10.1038/nature12373
peerlens analyze 2301.07041
```

### Ask a question (HTTP)

Requires `OPENAI_API_KEY` in `.env`.

```bash
curl -X POST http://localhost:8000/api/v1/papers/ask \
  -H "Content-Type: application/json" \
  -d '{"identifier": "2301.07041", "question": "What methods does this paper use?"}'
```

After analyzing a paper in the web UI, use the **Ask this paper** panel below the report.

## Architecture

```
peerlens/
├── src/peerlens/     # FastAPI backend
│   ├── api/              # FastAPI routes
│   ├── services/
│   │   ├── ingestion/    # DOI (Crossref), arXiv metadata fetchers
│   │   ├── signals/      # Pluggable quality checkers
│   │   └── reports.py    # Orchestrates ingest → signals → report
│   └── models/           # Pydantic schemas
└── web/              # Next.js frontend (React, Tailwind, Framer Motion)
```

**Signal checkers** implement a small interface (`SignalChecker`) and return structured `QualitySignal` objects — each with an ID, severity (`info` / `warning` / `concern`), message, and optional evidence span.

## Roadmap

Shipped in v0.3:

- [x] PDF ingestion and section-aware extraction
- [x] Cited RAG Q&A over the analyzed paper
- [x] arXiv abs, pdf, and html links as identifiers
- [x] Crossref retraction, retraction-notice, and expression-of-concern signals

Still open:

- [ ] RAG over the paper's reference list
- [ ] LLM-assisted claim / method extraction (opt-in, traced)
- [ ] Human review rubric API (blinded expert scores)
- [ ] Evaluation harness on known retractions / replication failures
- [ ] Plugins for Zotero, OpenReview, institutional repos

## Limitations

PeerLens v0.3 combines **metadata checks** with optional **PDF section extraction** and **cited RAG Q&A** — but it is still decision support, not a verdict on paper quality. Absence of a warning is not endorsement. Automated signals are heuristics; always pair with expert judgment for high-stakes decisions.

## Contributing

Issues and PRs welcome. See [GitHub Issues](https://github.com/LordKay-sudo/peerlens/issues) for planned work.

## License

MIT — see [LICENSE](LICENSE).

## Author

Built by [LordKay](https://github.com/LordKay-sudo).
