# AI Prompt Star

A small Flask app for discovering **ready-to-use AI prompt templates** with sample data and one-click links to major AI engines.

## What it includes

- **25 curated prompts** across 11 categories (Writing, Coding, Analysis, Marketing, Learning, Productivity, Data Analysis, HR, Sales, Support, Education).
- Each prompt includes:
  - a clear goal
  - a copy-ready prompt template (with `{placeholders}`)
  - sample input data
  - an example of what good output looks like
  - tips, variations, "when to use / not use", expected output format
  - difficulty + tags + model notes
  - a prompt quality checklist
- **Search & filters**: category, tag, difficulty, sorting.
- **One-click test links** to ChatGPT, Claude, Gemini, Microsoft Copilot, Perplexity (template-only and template+sample).
- **Prompt builder**: fill placeholders and generate a ready-to-run prompt.
- **Favorites**: save prompts in your browser (localStorage) and export them.
- **Collections**: curated workflow playlists.
- **Community (local demo)**: submit prompts, moderation queue, ratings and feedback.
- **Power features**: JSON API, prompt lint endpoint, Markdown/JSON export, local privacy-respecting event log.
- **Universal Prompt Generator**: master prompt (`master_prompt.md`) turned into a web generator + API (`/generator`, `/api/master-prompt`).
- Roadmap page documenting shipped phases.

## Quick start

```bash
cd "ai prompt star"
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:5000.

## Run tests

```bash
.venv/bin/pytest -q
```

## Key pages

- `/` — prompt library (search/filter/sort)
- `/prompts/<id>` — prompt detail (copy, test links, builder link, feedback/rating, export)
- `/builder` — fill `{placeholders}` to generate a prompt
- `/generator` — universal master-prompt generator (prefill from an existing prompt via `?prompt=<id>`)
- `/master-prompt` — view/copy master + system prompt
- `/favorites` — localStorage favorites
- `/collections` — workflow prompt collections
- `/submit` — submit a prompt (local demo)
- `/submissions` — moderation queue (local demo)
- `/roadmap` — roadmap (Phases 0–4 shipped, MVP scope)

## API

- `GET /api/prompts` — list prompts (`?q=&category=&tag=`)
- `GET /api/prompts/<id>` — prompt JSON
- `GET /api/prompts/<id>/export.md` — Markdown export
- `GET /api/prompts/<id>/export.json` — JSON export
- `GET /api/export.json` — export all prompts
- `GET /api/lint/<id>` — prompt quality/lint check
- `GET /api/master-prompt` — master prompt (Markdown)
- `GET /api/system-prompt` — system prompt (Markdown)
- `GET /api` — API index
- `GET /api/stats` — local stats
- `POST /api/feedback` — helpful/not-helpful feedback
- `POST /api/ratings` — 1-5 rating

## Project structure

```
ai-prompt-star/
├── app.py              # Flask app, routes, API, local demo storage
├── prompts_data.py     # Prompt catalog (25 prompts + metadata)
├── templates/          # Jinja2 templates
├── static/             # CSS
├── tests/              # Pytest tests
├── data/               # Local runtime data (gitignored)
├── ROADMAP.md          # Product roadmap
└── requirements.txt
```

## Notes

- Community/moderation/analytics are **local demo** features (JSON files in `data/`, gitignored). Production use would add auth + a database.
- AI outputs need review before use in production.

## License

MIT — see [LICENSE](LICENSE).
