# Product documentation — AI Prompt Star

## Purpose
AI Prompt Star is a local-first prompt library that makes prompts immediately usable: each prompt includes a clear goal, a copy-ready template with placeholders, sample input/output, and one-click links to test in major AI engines.

## Core user flows
1. **Discover**: browse `/` and filter by category/tag/difficulty, sort, and search.
2. **Use a prompt**: open `/prompts/<id>`, copy template, optionally apply a tech stack, open in an AI engine, or copy template+sample.
3. **Customize**: use `/builder` to fill `{placeholders}` (and apply a stack) to produce a ready-to-run prompt.
4. **Generate new prompt**: use `/generator` (master prompt) to produce a new prompt template; remix from an existing prompt via `?prompt=<id>`.
5. **Save**: favorite prompts in-browser (localStorage) or use curated collections.
6. **Contribute**: submit a prompt via `/submit` (stored in SQLite). Admin reviews in `/submissions`.
7. **Integrate/export**: use JSON/Markdown export and the `/api/*` endpoints.

## Features (current)
- 25 curated prompts, 11 categories, tags, difficulty, quality checklist/lint.
- Prompt detail: template + sample I/O + tips/variations/when-to-use/not-use/model notes.
- Tech stack conversion (dropdown): Generic, Python/FastAPI, Node/Next.js (TS), Go/Fiber, Java/Spring Boot, .NET/ASP.NET Core.
- Builder with placeholder filling + stack option.
- Universal generator + master/system prompt pages and API.
- Favorites (localStorage) and curated collections + collection exports.
- Auth (register/login/logout), server-side sessions (SQLite), hashed passwords.
- Admin-only moderation queue for submissions (first registered user becomes admin).
- Feedback (helpful/not helpful) + 1-5 ratings stored in SQLite.
- Local event log + stats page/API.
- JSON API + exports + lint endpoint.
- Friendly error pages and JSON API errors.

## Data model (SQLite)
DB: `data/app.db` (configurable via `PROMPT_STAR_DB`).
Tables:
- `users(id,email,password_hash,role,created_at)` — role `admin|user`.
- `sessions(token,user_id,created_at,expires_at)` — server-side sessions.
- `submissions(...)` — community prompt submissions + moderation status.
- `feedback(prompt_id,helpful,comment,ts,user_id?)`
- `ratings(prompt_id,rating,comment,ts,user_id?)`
- `events(ts,kind,payload_json)` — local usage events (view/copy/feedback/rating/etc.).

## Security & privacy notes
- Intended for local/trusted use. No external analytics.
- CSRF protection on form POSTs. Passwords hashed. Session token stored in signed cookie.
- Submissions/feedback include user-provided text; treat as untrusted input (escaped in templates).
- Before public deployment: HTTPS, secure cookies, rate limiting/WAF, abuse/spam controls, backups, monitoring, and a proper admin model.

## API summary
See `/api` for the live index. Main endpoints: `/api/prompts`, `/api/prompts/<id>`, exports, `/api/lint/<id>`, `/api/collections*`, `/api/master-prompt`, `/api/system-prompt`, `/api/stats`, `/api/feedback`, `/api/ratings`.
