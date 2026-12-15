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
- **Prompt builder**: fill placeholders and generate a ready-to-run prompt, with a **tech-stack selector** (Generic, Python/FastAPI, Node/Next.js TS, Go/Fiber, Java/Spring Boot, .NET/ASP.NET Core) to convert prompts to a target stack.
- **Favorites**: save prompts in your browser (localStorage) and export them.
- **Collections**: curated workflow playlists.
- **Community (SQLite-backed, local-first)**: submit prompts, auth + admin moderation queue, ratings and feedback.
- **Power features**: JSON API, prompt lint endpoint, Markdown/JSON export, local privacy-respecting event log (SQLite).
- **Universal Prompt Generator**: master prompt (`master_prompt.md`) turned into a web generator + API (`/generator`, `/api/master-prompt`), including stack conversion option.
- Roadmap page documenting shipped phases.

## Quick start

```bash
cd "ai prompt star"
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

### First-time setup (auth/moderation)
1. Open `/register` and create an account.
2. The **first registered account becomes admin** (local demo convenience).
3. Admins can review submissions at `/submissions` (also linked in nav when logged in as admin).

### Configuration (env vars)
- `PROMPT_STAR_SECRET_KEY` — Flask session secret (set a real value for any non-local deployment).
- `PROMPT_STAR_DB` — path to SQLite DB (default: `data/app.db`).
- `PROMPT_STAR_DATA_DIR` — data directory (default: `./data`).

> **Local-first demo.** The DB is stored locally and gitignored. For public deployment add hardened hosting, HTTPS, rate limiting/WAF, backup, and a fuller admin/user model.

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
- `/submit` — submit a prompt (stored in SQLite; CSRF-protected)
- `/submissions` — admin moderation queue (login + admin role required)
- `/register`, `/login`, `/account` — auth
- `/roadmap` — roadmap (Phases 0–4 shipped, MVP scope)

## Stack conversion

Prompts can be converted to a target tech stack in two places:
- Prompt detail: `/prompts/<id>?stack=python-fastapi` (dropdown)
- Builder: `/builder?prompt=<id>&stack=node-nextjs` (dropdown)

Supported stack options: `generic`, `python-fastapi`, `node-nextjs`, `go-fiber`, `java-spring`, `dotnet-aspnet`. The selected stack appends a clear “Stack preference” instruction to the prompt so the AI adapts examples, commands, libraries, and code.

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
- `POST /api/feedback` — helpful/not-helpful feedback (JSON)
- `POST /api/ratings` — 1-5 rating (JSON)

## Project structure

```
ai-prompt-star/
├── app.py              # Flask app, routes, auth, API, error handling
├── db.py               # SQLite schema + data access (users/sessions/submissions/feedback/ratings/events)
├── prompts_data.py     # Prompt catalog (25 prompts + metadata)
├── templates/          # Jinja2 templates
├── static/             # CSS
├── tests/              # Pytest tests
├── docs/               # Product/process docs + real-world test reports
├── data/               # Local runtime data (gitignored, SQLite DB)
├── ROADMAP.md          # Product roadmap
└── requirements.txt
```

## Notes / security & hardening

- **Auth + SQLite:** users/sessions/submissions/feedback/ratings/events are stored in local SQLite (`data/app.db`). Passwords are hashed (Werkzeug). Sessions use signed cookies + server-side session tokens.
- **CSRF:** form POSTs are CSRF-protected. JSON API endpoints accept JSON (no browser-cookie form POST).
- **Moderation:** `/submissions` and status changes require an admin account.
- **Validation:** basic input length limits on submissions; prompt/stack ids validated.
- **Error handling:** friendly 400/401/403/404/500 pages; JSON errors for `/api/*`.
- **Still recommended for public production:** HTTPS + secure cookie settings, rate limiting/WAF, email verification/password reset, audit logging, backups, PII policy, and a managed DB.
- AI outputs need review before use in production.

## License

MIT — see [LICENSE](LICENSE).
