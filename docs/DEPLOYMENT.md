# Deployment (production)

This app is a small Flask + SQLite product. It can run as a single-process service for small teams, or be deployed behind a proper production stack.

## Quick production run (single host)
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export PROMPT_STAR_SECRET_KEY='replace-with-a-long-random-secret'
export PROMPT_STAR_DB=/var/lib/ai-prompt-star/app.db
export PROMPT_STAR_SECURE_COOKIES=1   # behind HTTPS
gunicorn -b 0.0.0.0:8000 --workers 2 --threads 4 --timeout 60 app:app
```

## Docker
```bash
docker build -t ai-prompt-star .
docker run -p 8000:8000   -e PROMPT_STAR_SECRET_KEY='replace-with-a-long-random-secret'   -e PROMPT_STAR_DB=/app/data/app.db   -v $(pwd)/data:/app/data   ai-prompt-star
```

## Production checklist
- Set a strong `PROMPT_STAR_SECRET_KEY`.
- Run behind HTTPS; set `PROMPT_STAR_SECURE_COOKIES=1`.
- Put behind a reverse proxy (nginx/Caddy) and enable real rate limiting/WAF.
- Back up the SQLite DB (`data/app.db`) regularly.
- Use a managed DB (Postgres) for multi-instance/high concurrency.
- Add monitoring/log aggregation and error reporting.
- Add email verification / password reset if exposed publicly.
- Review content moderation/spam controls before opening submissions publicly.

## Health check
- `GET /healthz` returns `{ "ok": true, "db": true, "version": 2 }` when healthy.
