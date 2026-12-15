# Build process log (how this was built)

This document records the implementation process for the requested improvements (auth + SQLite, stack conversion, docs, tests, hardening).

## Starting point
- Flask app with file-based JSON storage (`data/*.json`) for submissions/feedback/ratings/events.
- 25-prompt catalog, generator/builder, collections, basic API, pytest suite.

## Improvements applied (logical order)

1. **Storage foundation (SQLite)**
   - Added `db.py` with SQLite schema and helpers (WAL mode, foreign keys).
   - Tables: users, sessions, submissions, feedback, ratings, events.
   - Replaced JSON read/write usage for those features with DB calls.

2. **Auth + roles**
   - Added register/login/logout/account routes.
   - Passwords hashed via Werkzeug; server-side session tokens stored in SQLite; signed cookie holds token.
   - First registered user becomes `admin` (local-demo convenience).
   - Moderation routes (`/submissions`, status updates) require admin.

3. **CSRF + input validation**
   - Added CSRF token to session and CSRF hidden fields to POST forms (submit/moderation/login/register/logout).
   - Added basic server-side length limits for submission fields.
   - API JSON endpoints validate payloads.

4. **Stack conversion option (4–6 stacks)**
   - Added 6 stack options (Generic + 5 modern stacks): Python/FastAPI, Node/Next.js TS, Go/Fiber, Java/Spring Boot, .NET/ASP.NET Core.
   - Prompt detail and Builder accept `?stack=` and append a “Stack preference” instruction to the prompt.
   - Generator UI includes a stack selector that injects the stack preference into the generated prompt.

5. **Error handling**
   - Added friendly HTML error pages for 400/401/403/404/500.
   - API returns JSON errors for `/api/*` paths.

6. **Docs**
   - Updated README (auth setup, env vars, stack conversion, security notes).
   - Added `docs/PRODUCT.md`, `docs/PROCESS.md`, and `docs/REAL_WORLD_TESTS.md`.

7. **Tests & verification**
   - Updated pytest suite to run against a temp SQLite DB and cover auth+CSRF+moderation+stack option.
   - Ran `pytest` and manual route smoke checks.

## How to verify
```bash
.venv/bin/pytest -q
# manual smoke
.venv/bin/python - <<'PY'
from app import app
c=app.test_client()
print(c.get('/').status_code, c.get('/prompts/code-explain-debug?stack=python-fastapi').status_code)
PY
```

## Files changed/added (key)
- Added: `db.py`, `templates/login.html`, `templates/register.html`, `templates/account.html`, `templates/error.html`, `docs/*`
- Updated: `app.py`, `templates/base.html`, `templates/prompt_detail.html`, `templates/builder.html`, `templates/generator.html`, `templates/submit.html`, `templates/submissions.html`, `README.md`, `tests/test_phase1_4.py`
