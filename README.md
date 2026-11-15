# Flame Ledger

*Space fire evidence, ranked for Moon-base air.*

**Live:** https://flame-freefall-psi.vercel.app · **Code:** https://github.com/heeloxworld89/flame-ledger · **30-second film:** https://flame-freefall-psi.vercel.app/?tour=demo (desktop, 1240 px or wider)

NASA Space Apps Challenge 2026, "Flame in Freefall". Team **OXIEDO** (Dhaka): Rokib Al Dhin Raadh (team owner) and Tanha Mahazabin.
Independent student project; not affiliated with or endorsed by NASA.

A Moon base will likely breathe 30% or more oxygen, and PSI holds no partial-gravity combustion data yet. Flame Ledger
**summarizes** 24 NASA PSI combustion investigations, **ranks** them against a mission atmosphere, and **interprets** them
with a Claude assistant that cites every sentence or refuses ("Not in the PSI dataset or indexed NASA reports.").
Underneath, it rebuilds the BASS-II ISS flame tests run by run from the PSI table, the NASA test report appendix
(NASA/TM-20210011385) and the fan calibration. Every number on screen opens a receipt: the file, its SHA-256, the
locator and the verbatim quote.

**Validation, shown in the product:** scored blind on a 30-run reference set: 99 of 110 fields correct (Wilson 95%
interval 83–94%), against a rules-only baseline of 88 of 110. 126 of 129 PSI-table runs are matched to the report appendix. The cleaned BASS-II dataset is a candidate contribution pending
expert review.

The full write-up, with sources and limits, is in [`docs/submission/PROJECT_PAGE.md`](docs/submission/PROJECT_PAGE.md).

## Run it

```bash
python3 -m pip install -r requirements.txt   # Python 3.11+
python3 -m pipeline.run                      # rebuilds app/public/data/*.json from data/raw (hash-checked)
npm install && npm --prefix app install
npm run dev                                  # http://localhost:5173
npm test                                     # pytest + vitest + narration tests
npm run build && (cd app && npx vite preview --port 4179)   # then, in a second terminal:
npm run test:tour                            # plays the film at 12x in Chrome and checks every click and tag
```

The site works with no API key: cached answers and card summaries ship as JSON. To run the live Interpreter, set
`ANTHROPIC_API_KEY` in the server environment (on Vercel, as a secret). It is read only on the server, never sent to the
browser, and never committed.

## Layout

- `pipeline/`: offline Python. It runs the hash-checked source registry, the BASS-II parse, calibration, join and
  reconcile steps, the cards, ranker, sensitivity routes, passage index and gold-30 scoring.
- `data/raw/`: the NASA files as downloaded, each listed in a `MANIFEST.csv` with its URL and SHA-256.
- `app/`: React + Vite + TypeScript + Tailwind + Plotly. It reads only `app/public/data/*.json`.
- `api/interpret.ts`: the one serverless function (the live Interpreter, with quote verification, guardrails and
  spend caps).
- `scripts/narration/`, `app/src/tour/`, `scripts/film/`: the film, which the site plays through its real controls.
- `schemas/`: JSON schemas generated from `pipeline/models.py`.
- `docs/`: the guardrails, the claims ledger, the discovery notes and the submission pack. Internal planning notes
  (`docs/plan/`, referenced in some code comments) are not part of the public copy.

## Product AI and SI disclosure

Claude writes the Interpreter's answers (Claude Sonnet 5.5 live; each cached answer names its model) and the 24 card
summaries (Claude Opus 5.5). In the pipeline, Claude Opus 5.5 handles only the BASS-II rows the rules cannot resolve. A
value or sentence survives only if every quote it cites is found verbatim in its source.

SI disclosure: code written with AI coding assistance; the 30-run reference labels were drafted by AI from source
text and reviewed by the author; the film's narration voice is AI-generated (ElevenLabs).

## Prior work by the author

The hash-chained provenance log (`pipeline/provenance/chain.py`) is derived from the author's own
[ormas-monitor](NOTICE) (Apache-2.0; modification notice in the file header and in `NOTICE`). The config, the "never
guess" facts rule and the honest-limits list follow ormas-monitor patterns, rewritten. The validator, retry and
JSON-recovery shapes follow patterns from the author's OXIMO project, rewritten; no code was copied. No keys, `.env` files or model defaults were carried over.

## Credits

- **Data:** NASA Physical Sciences Informatics (psi.nasa.gov) and NASA Technical Reports Server papers, listed in
  `docs/submission/PROJECT_PAGE.md` and cited on screen where they are used.
- **Open source:** React, Vite, Tailwind CSS, Plotly.js and MiniSearch (MIT); IBM Plex (SIL OFL 1.1); the Anthropic
  SDKs (Apache-2.0); pydantic, jsonschema, pdfplumber, openpyxl, python-docx and pytest; Playwright (Apache-2.0) and
  ffmpeg, used only for the film.
- **Third-party notices:** `NOTICE` and `LICENSES/`.

## Rules

`docs/GUARDRAILS.md` is binding on every string. Briefly: no Moon prediction, margin or certification; every number
traces to a source; what the sources cannot answer is refused.
