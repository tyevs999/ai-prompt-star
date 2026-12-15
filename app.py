from __future__ import annotations

import json
import os
import re
import secrets
import uuid
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote_plus

from flask import Flask, abort, jsonify, render_template, request, redirect, url_for, Response, session, g

import db

from prompts_data import (
    AI_ENGINES,
    build_engine_links,
    get_categories,
    get_prompt_by_id,
    get_all_prompts,
    get_all_tags,
    get_prompts_by_ids,
)

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("PROMPT_STAR_SECRET_KEY", "dev-insecure-change-me")
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = os.environ.get("PROMPT_STAR_SECURE_COOKIES", "").lower() in {"1", "true", "yes"}
app.config["MAX_CONTENT_LENGTH"] = int(os.environ.get("PROMPT_STAR_MAX_CONTENT_LENGTH", str(256 * 1024)))  # 256KB default
app.config["RATELIMIT_WINDOW_SECONDS"] = int(os.environ.get("PROMPT_STAR_RATELIMIT_WINDOW", "60"))
app.config["RATELIMIT_MAX_REQUESTS"] = int(os.environ.get("PROMPT_STAR_RATELIMIT_MAX", "120"))

# Ensure DB exists for both tests and local runs.
db.init_db()

# --- Simple in-memory rate limit (per IP). Suitable for single-process deploy; use Redis/WAF for multi-process. ---
_RATE_BUCKETS: dict[str, list[float]] = {}


def _rate_limit_ok(key: str) -> bool:
    import time
    now = time.time()
    window = app.config["RATELIMIT_WINDOW_SECONDS"]
    max_req = app.config["RATELIMIT_MAX_REQUESTS"]
    bucket = [t for t in _RATE_BUCKETS.get(key, []) if now - t < window]
    if len(bucket) >= max_req:
        _RATE_BUCKETS[key] = bucket
        return False
    bucket.append(now)
    _RATE_BUCKETS[key] = bucket
    # opportunistic cleanup
    if len(_RATE_BUCKETS) > 5000:
        stale = [k for k, v in _RATE_BUCKETS.items() if not v or now - v[-1] > window]
        for k in stale[:2000]:
            _RATE_BUCKETS.pop(k, None)
    return True


@app.before_request
def _security_and_limits():
    # Basic rate limiting for all requests (tighter for POSTs).
    ip = request.headers.get('X-Forwarded-For', request.remote_addr or 'unknown').split(',')[0].strip()
    key = f"{ip}:{'POST' if request.method == 'POST' else 'GET'}"
    limit = 30 if request.method == 'POST' else app.config["RATELIMIT_MAX_REQUESTS"]
    # inline check with custom limit
    import time
    now = time.time()
    window = app.config["RATELIMIT_WINDOW_SECONDS"]
    bucket = [t for t in _RATE_BUCKETS.get(key, []) if now - t < window]
    if len(bucket) >= limit:
        _RATE_BUCKETS[key] = bucket
        abort(429, description='Too many requests. Please slow down and try again.')
    bucket.append(now)
    _RATE_BUCKETS[key] = bucket


@app.after_request
def _security_headers(resp):
    resp.headers.setdefault('X-Content-Type-Options', 'nosniff')
    resp.headers.setdefault('X-Frame-Options', 'DENY')
    resp.headers.setdefault('Referrer-Policy', 'strict-origin-when-cross-origin')
    resp.headers.setdefault('Permissions-Policy', 'camera=(), microphone=(), geolocation=()')
    # CSP: allow self + inline scripts/styles used by current templates (kept pragmatic).
    resp.headers.setdefault('Content-Security-Policy', "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'")
    if request.is_secure or app.config.get('SESSION_COOKIE_SECURE'):
        resp.headers.setdefault('Strict-Transport-Security', 'max-age=31536000; includeSubDomains')
    return resp


def _log_event(kind: str, payload: dict):
    try:
        user = getattr(g, 'current_user', None)
        enriched = dict(payload)
        if user:
            enriched.setdefault('user_id', user['id'])
        db.log_event(kind, enriched)
    except Exception:
        # Never break the request because of analytics logging.
        pass


@app.before_request
def _load_current_user():
    token = session.get('session_token')
    g.current_user = db.get_session_user(token)


@app.context_processor
def _inject_globals():
    return {
        'current_user': getattr(g, 'current_user', None),
        'csrf_token': session.get('csrf_token', ''),
    }


def _ensure_csrf_token() -> str:
    token = session.get('csrf_token')
    if not token:
        token = secrets.token_urlsafe(32)
        session['csrf_token'] = token
    return token


def _csrf_ok() -> bool:
    sent = request.form.get('csrf_token') or request.headers.get('X-CSRF-Token') or ''
    token = session.get('csrf_token') or ''
    return bool(token) and secrets.compare_digest(sent, token)


def _require_login():
    if not getattr(g, 'current_user', None):
        return redirect(url_for('login', next=request.path))
    return None


def _require_admin():
    user = getattr(g, 'current_user', None)
    if not user:
        return redirect(url_for('login', next=request.path))
    if user.get('role') != 'admin':
        abort(403)
    return None


def _prompt_quality(prompt) -> dict:
    checks = {
        "has_role_or_context": bool(re.search(r"\b(you are|act as|role)\b", prompt.prompt_template, re.I)) or bool(prompt.goal),
        "has_clear_task": len(prompt.prompt_template.strip()) > 40,
        "has_constraints_or_format": bool(re.search(r"\b(requirements|constraints|format|include|output)\b", prompt.prompt_template, re.I)),
        "has_sample_input": bool(prompt.sample_input.strip()),
        "has_example_output": bool(prompt.sample_output.strip()),
        "has_placeholders_or_inputs": bool(re.search(r"\{[a-zA-Z_]+\}", prompt.prompt_template)) or ("{" in prompt.prompt_template),
    }
    passed = sum(1 for v in checks.values() if v)
    total = len(checks)
    return {"checks": checks, "passed": passed, "total": total, "score": round(passed * 100 / total)}


def _all_collections():
    # Simple curated collections (Phase 2). Built from existing prompt IDs.
    return [
        {
            "id": "launch-a-blog-post",
            "title": "Launch a blog post",
            "description": "From rough notes to a publish-ready draft and promotion angles.",
            "prompt_ids": ["blog-post-draft", "marketing-angles", "landing-page-outline"],
        },
        {
            "id": "weekly-reset",
            "title": "Weekly reset",
            "description": "Plan your week and make decisions with clarity.",
            "prompt_ids": ["weekly-plan", "decision-matrix", "summarize-meeting"],
        },
        {
            "id": "support-triage",
            "title": "Support triage",
            "description": "Reply to customers and escalate issues cleanly.",
            "prompt_ids": ["support-reply-troubleshooting", "support-escalation-summary", "feedback-themes"],
        },
    ]


def _get_collection(collection_id: str):
    for c in _all_collections():
        if c["id"] == collection_id:
            return c
    return None

def _load_master_prompt() -> str:
    # Prefer master_prompt.md; fall back to system_prompt.md.
    for name in ["master_prompt.md", "system_prompt.md"]:
        p = Path(__file__).parent / name
        if p.exists():
            return p.read_text()
    return "Master prompt file not found."



def _prompt_of_the_day():
    prompts = get_all_prompts()
    if not prompts:
        return None
    day = datetime.now(timezone.utc).strftime('%Y-%m-%d')
    # stable daily pick
    idx = sum(ord(c) for c in day) % len(prompts)
    return prompts[idx]


@app.get("/")
def index():
    q = (request.args.get("q") or "").strip().lower()
    category = (request.args.get("category") or "").strip()
    tag = (request.args.get("tag") or "").strip().lower()
    difficulty = (request.args.get("difficulty") or "").strip()
    sort = (request.args.get("sort") or "recommended").strip()

    prompts = get_all_prompts()
    if category:
        prompts = [p for p in prompts if p.category == category]
    if tag:
        prompts = [p for p in prompts if any(tag == t.lower() for t in p.tags)]
    if difficulty:
        prompts = [p for p in prompts if p.difficulty.lower() == difficulty.lower()]
    if q:
        def hay(p):
            return " ".join([
                p.title, p.goal, p.category, " ".join(p.tags), p.prompt_template,
                p.when_to_use, p.expected_output_format, p.difficulty,
            ]).lower()
        prompts = [p for p in prompts if q in hay(p)]

    if sort == "az":
        prompts = sorted(prompts, key=lambda p: p.title.lower())
    elif sort == "za":
        prompts = sorted(prompts, key=lambda p: p.title.lower(), reverse=True)
    elif sort == "category":
        prompts = sorted(prompts, key=lambda p: (p.category.lower(), p.title.lower()))
    elif sort == "difficulty":
        order = {"beginner": 0, "intermediate": 1, "advanced": 2}
        prompts = sorted(prompts, key=lambda p: (order.get(p.difficulty.lower(), 9), p.title.lower()))
    # recommended = original order

    return render_template(
        "index.html",
        prompts=prompts,
        categories=get_categories(),
        tags=get_all_tags(),
        active_category=category,
        active_tag=tag,
        active_difficulty=difficulty,
        active_sort=sort,
        q=q,
        total_count=len(get_all_prompts()),
        result_count=len(prompts),
        featured=_prompt_of_the_day(),
    )


STACK_OPTIONS = [
    {"id": "generic", "label": "Generic / no stack", "instruction": ""},
    {"id": "python-fastapi", "label": "Python / FastAPI", "instruction": "Target stack: Python 3.12+, FastAPI, Pydantic v2, SQLAlchemy 2.0, pytest, Ruff. Prefer type hints and modern async patterns."},
    {"id": "node-nextjs", "label": "Node.js / Next.js (TypeScript)", "instruction": "Target stack: Node.js 22+, Next.js App Router, TypeScript, React, Tailwind CSS, Prisma, Vitest/Playwright. Prefer server components and modern ESM."},
    {"id": "go-fiber", "label": "Go / Fiber", "instruction": "Target stack: Go 1.23+, Fiber, sqlc or GORM, PostgreSQL, Go test. Prefer idiomatic Go, context handling, and clear error returns."},
    {"id": "java-spring", "label": "Java / Spring Boot", "instruction": "Target stack: Java 21, Spring Boot 3, Spring Web, JPA/Hibernate, Maven/Gradle, JUnit 5. Prefer records, modern Java features, and layered architecture."},
    {"id": "dotnet-aspnet", "label": ".NET / ASP.NET Core", "instruction": "Target stack: .NET 8/9, ASP.NET Core Minimal APIs, Entity Framework Core, C#, xUnit. Prefer async/await, dependency injection, and modern C# patterns."},
]


def _apply_stack(text: str, stack_id: str) -> str:
    stack = next((s for s in STACK_OPTIONS if s["id"] == stack_id), None)
    if not stack or not stack["instruction"] or stack_id == "generic":
        return text
    return text.rstrip() + "\n\n---\nStack preference:\n" + stack["instruction"] + "\nAdapt examples, commands, libraries, and code to this stack when relevant."


@app.get("/prompts/<prompt_id>")
def prompt_detail(prompt_id: str):
    prompt = get_prompt_by_id(prompt_id)
    if prompt is None:
        abort(404)
    stack_id = (request.args.get('stack') or 'generic').strip()
    prompt_text = _apply_stack(prompt.prompt_template, stack_id)
    filled_prompt = _apply_stack(prompt.prompt_template + "\n\n---\nHere is my input:\n" + prompt.sample_input, stack_id)
    engine_links = build_engine_links(prompt_text)
    engine_links_filled = build_engine_links(filled_prompt)
    avg_rating, rating_count = db.get_rating_summary(prompt_id)
    _log_event("view_prompt", {"prompt_id": prompt_id, "stack": stack_id})
    return render_template(
        "prompt_detail.html",
        prompt=prompt,
        prompt_text=prompt_text,
        engine_links=engine_links,
        engine_links_filled=engine_links_filled,
        engines=AI_ENGINES,
        quality=_prompt_quality(prompt),
        avg_rating=avg_rating,
        rating_count=rating_count,
        stack_options=STACK_OPTIONS,
        active_stack=stack_id,
    )


@app.get("/roadmap")
def roadmap():
    return render_template("roadmap.html")


@app.get("/generator")
def generator():
    master = _load_master_prompt()
    fields = [
        ("topic", "Topic / task", "e.g., Write a product launch announcement", 2),
        ("goal", "Goal", "What outcome do you want?", 2),
        ("target_audience", "Target audience", "Who will use or receive this?", 2),
        ("context", "Context / constraints", "Background, facts, limits, do/don'ts...", 4),
        ("industry", "Industry / domain", "e.g., SaaS, healthcare, education", 1),
        ("preferred_format", "Preferred output format", "e.g., table, bullets, JSON, email", 2),
        ("tone", "Tone", "e.g., clear, friendly, formal", 1),
        ("tools_or_platforms", "Tools / platforms", "e.g., ChatGPT, Claude, Slack, Python", 1),
        ("extra", "Extra requirements", "Anything else the prompt must include", 3),
    ]
    example_values = {
        "topic": "Trial-to-paid onboarding email sequence",
        "goal": "Help small-business users send their first invoice and understand the paid plan",
        "target_audience": "Owners of US-based service businesses with 1–10 employees",
        "context": "A bookkeeping SaaS offers a 14-day trial. Features: invoice creation, payment reminders, basic revenue reports. Avoid unsupported claims.",
        "industry": "B2B SaaS (bookkeeping)",
        "preferred_format": "Three emails with subject, send timing, and one primary CTA each",
        "tone": "Helpful, concise, non-pushy",
        "tools_or_platforms": "ChatGPT, Claude, Gemini, Copilot, Perplexity",
        "extra": "Keep emails under 130 words; flag assumptions.",
    }
    # Allow prefill via query params (used by "Remix in Generator").
    prefill = {}
    for name, *_ in fields:
        v = (request.args.get(name) or "").strip()
        if v:
            prefill[name] = v
    # Convenience: ?prompt=<id> prefills based on an existing prompt.
    source_prompt = None
    prompt_id = (request.args.get("prompt") or "").strip()
    if prompt_id:
        source_prompt = get_prompt_by_id(prompt_id)
        if source_prompt and not prefill:
            prefill = {
                "topic": source_prompt.title,
                "goal": source_prompt.goal,
                "target_audience": "People who need help with " + source_prompt.category.lower(),
                "context": f"Category: {source_prompt.category}. Existing prompt template for reference:\n{source_prompt.prompt_template}\n\nSample input:\n{source_prompt.sample_input}",
                "preferred_format": source_prompt.expected_output_format or "A clear, structured response",
                "tone": "Clear, practical, and professional",
                "tools_or_platforms": "ChatGPT, Claude, Gemini, Copilot, Perplexity",
                "extra": "Keep the core prompt portable across major AI engines. Include clear {placeholders}.",
            }
    return render_template("generator.html", master_prompt=master, fields=fields, example_values=example_values, engines=AI_ENGINES, prefill=prefill, source_prompt=source_prompt)


def _load_text_file(name: str) -> str:
    p = Path(__file__).parent / name
    if p.exists():
        return p.read_text()
    return ""


@app.get("/api/master-prompt")
def api_master_prompt():
    return Response(_load_master_prompt(), mimetype="text/markdown")


@app.get("/api/system-prompt")
def api_system_prompt():
    text = _load_text_file('system_prompt.md') or _load_master_prompt()
    return Response(text, mimetype="text/markdown")


@app.get("/master-prompt")
def master_prompt_page():
    master = _load_text_file('master_prompt.md') or _load_master_prompt()
    system = _load_text_file('system_prompt.md')
    return render_template('master_prompt.html', master_prompt=master, system_prompt=system)


@app.get("/healthz")
def healthz():
    try:
        db.get_stats()
        db_ok = True
    except Exception:
        db_ok = False
    return jsonify({"ok": db_ok, "db": db_ok, "version": 2})


@app.get("/api")
def api_index():
    return jsonify({
        "name": "AI Prompt Star API",
        "version": 1,
        "endpoints": [
            {"method": "GET", "path": "/api/prompts", "description": "List prompts. Filters: q, category, tag"},
            {"method": "GET", "path": "/api/prompts/<id>", "description": "Get one prompt as JSON"},
            {"method": "GET", "path": "/api/prompts/<id>/export.md", "description": "Download prompt as Markdown"},
            {"method": "GET", "path": "/api/prompts/<id>/export.json", "description": "Download prompt as JSON"},
            {"method": "GET", "path": "/api/export.json", "description": "Export all prompts as JSON"},
            {"method": "GET", "path": "/api/collections", "description": "List collections"},
            {"method": "GET", "path": "/api/collections/<id>", "description": "Get collection with prompts"},
            {"method": "GET", "path": "/api/collections/<id>/export.json", "description": "Export collection as JSON"},
            {"method": "GET", "path": "/api/collections/<id>/export.md", "description": "Export collection as Markdown"},
            {"method": "GET", "path": "/api/lint/<id>", "description": "Prompt quality/lint check"},
            {"method": "GET", "path": "/api/master-prompt", "description": "Universal master prompt (Markdown)"},
            {"method": "GET", "path": "/api/system-prompt", "description": "System prompt version (Markdown)"},
            {"method": "GET", "path": "/api/stats", "description": "Local stats"},
            {"method": "GET", "path": "/healthz", "description": "Health check"},
            {"method": "POST", "path": "/api/feedback", "description": "Submit helpful/not-helpful feedback"},
            {"method": "POST", "path": "/api/ratings", "description": "Submit 1-5 rating"},
        ]
    })


@app.get("/builder")
def builder():
    # Builder page: pick a prompt and fill placeholders.
    prompts = get_all_prompts()
    selected_id = (request.args.get("prompt") or (prompts[0].id if prompts else "")).strip()
    selected = get_prompt_by_id(selected_id) or (prompts[0] if prompts else None)
    stack_id = (request.args.get('stack') or 'generic').strip()
    placeholders = []
    template_text = ''
    if selected:
        template_text = _apply_stack(selected.prompt_template, stack_id)
        placeholders = sorted(set(re.findall(r"\{([a-zA-Z0-9_]+)\}", template_text)))
    return render_template("builder.html", prompts=prompts, selected=selected, placeholders=placeholders, stack_options=STACK_OPTIONS, active_stack=stack_id, template_text=template_text)


@app.get("/favorites")
def favorites():
    prompts = get_all_prompts()
    return render_template("favorites.html", prompts=prompts)


@app.get("/collections")
def collections():
    cols = []
    for c in _all_collections():
        cols.append({**c, "prompts": get_prompts_by_ids(c["prompt_ids"])})
    return render_template("collections.html", collections=cols)


@app.get("/collections/<collection_id>")
def collection_detail(collection_id: str):
    c = _get_collection(collection_id)
    if not c:
        abort(404)
    prompts = get_prompts_by_ids(c["prompt_ids"])
    return render_template("collection_detail.html", collection=c, prompts=prompts)


@app.get("/api/collections")
def api_collections():
    cols = []
    for c in _all_collections():
        cols.append({
            "id": c["id"],
            "title": c["title"],
            "description": c["description"],
            "prompt_ids": c["prompt_ids"],
            "count": len(c["prompt_ids"]),
        })
    return jsonify({"count": len(cols), "collections": cols})


@app.get("/api/collections/<collection_id>")
def api_collection(collection_id: str):
    c = _get_collection(collection_id)
    if not c:
        return jsonify({"error": "not found"}), 404
    prompts = [prompt_to_dict(p) for p in get_prompts_by_ids(c["prompt_ids"])]
    return jsonify({**c, "count": len(prompts), "prompts": prompts})


@app.get("/api/collections/<collection_id>/export.json")
def export_collection_json(collection_id: str):
    c = _get_collection(collection_id)
    if not c:
        abort(404)
    prompts = [prompt_to_dict(p) for p in get_prompts_by_ids(c["prompt_ids"])]
    payload = {"id": c["id"], "title": c["title"], "description": c["description"], "count": len(prompts), "prompts": prompts}
    return Response(json.dumps(payload, indent=2, ensure_ascii=False), mimetype="application/json",
                    headers={"Content-Disposition": f"attachment; filename=collection-{c['id']}.json"})


@app.get("/api/collections/<collection_id>/export.md")
def export_collection_md(collection_id: str):
    c = _get_collection(collection_id)
    if not c:
        abort(404)
    prompts = get_prompts_by_ids(c["prompt_ids"])
    lines = [f"# {c['title']}", "", c['description'], ""]
    for p in prompts:
        lines += [f"## {p.title}", f"- Category: {p.category}", f"- Goal: {p.goal}", "", "### Prompt template", "```text", p.prompt_template, "```", "", "### Sample input", "```text", p.sample_input, "```", ""]
    md = "\n".join(lines)
    return Response(md, mimetype="text/markdown", headers={"Content-Disposition": f"attachment; filename=collection-{c['id']}.md"})


@app.get("/submit")
def submit_prompt():
    _ensure_csrf_token()
    return render_template("submit.html", categories=get_categories())


@app.post("/submit")
def submit_prompt_post():
    _ensure_csrf_token()
    if not _csrf_ok():
        abort(400, description='Invalid CSRF token')
    submission = {
        "id": str(uuid.uuid4()),
        "status": "pending",
        "submitted_at": datetime.now(timezone.utc).isoformat(),
        "reviewed_at": None,
        "user_id": (g.current_user["id"] if getattr(g, 'current_user', None) else None),
        "title": (request.form.get("title") or "").strip(),
        "category": (request.form.get("category") or "").strip(),
        "goal": (request.form.get("goal") or "").strip(),
        "prompt_template": (request.form.get("prompt_template") or "").strip(),
        "sample_input": (request.form.get("sample_input") or "").strip(),
        "sample_output": (request.form.get("sample_output") or "").strip(),
        "tips": (request.form.get("tips") or "").strip(),
        "tags": (request.form.get("tags") or "").strip(),
        "author_name": (request.form.get("author_name") or "").strip(),
        "tested_engines": (request.form.get("tested_engines") or "").strip(),
    }
    limits = {"title": 160, "category": 60, "goal": 400, "prompt_template": 12000, "sample_input": 8000, "sample_output": 8000, "tips": 2000, "tags": 400, "author_name": 120, "tested_engines": 200}
    errors = []
    for field in ["title", "category", "goal", "prompt_template", "sample_input", "sample_output"]:
        if not submission[field]:
            errors.append(f"{field} is required")
    for field, limit in limits.items():
        if len(submission[field]) > limit:
            errors.append(f"{field} is too long (max {limit} chars)")
    if errors:
        return render_template("submit.html", categories=get_categories(), errors=errors, form=submission), 400
    db.create_submission(submission)
    _log_event("submission", {"id": submission["id"], "title": submission["title"]})
    return render_template("submit.html", categories=get_categories(), success=True, submission_id=submission["id"])


@app.get("/submissions")
def submissions():
    guard = _require_admin()
    if guard:
        return guard
    _ensure_csrf_token()
    subs = db.list_submissions()
    return render_template("submissions.html", submissions=subs)


@app.post("/submissions/<submission_id>/status")
def submission_status(submission_id: str):
    guard = _require_admin()
    if guard:
        return guard
    if not _csrf_ok():
        abort(400, description='Invalid CSRF token')
    status = (request.form.get("status") or "").strip()
    if status not in {"pending", "approved", "rejected"}:
        abort(400)
    if not db.update_submission_status(submission_id, status):
        abort(404)
    _log_event("moderation", {"submission_id": submission_id, "status": status})
    return redirect(url_for("submissions"))


@app.post("/api/feedback")
def api_feedback():
    data = request.get_json(silent=True) or {}
    prompt_id = (data.get("prompt_id") or "").strip()
    helpful = data.get("helpful")
    comment = ((data.get("comment") or "").strip())[:1000]
    if not get_prompt_by_id(prompt_id):
        return jsonify({"error": "unknown prompt_id"}), 400
    if helpful not in [True, False]:
        return jsonify({"error": "helpful must be boolean"}), 400
    db.add_feedback(prompt_id, bool(helpful), comment, g.current_user["id"] if getattr(g, 'current_user', None) else None)
    _log_event("feedback", {"prompt_id": prompt_id, "helpful": helpful})
    return jsonify({"ok": True})


@app.post("/api/ratings")
def api_ratings():
    data = request.get_json(silent=True) or {}
    prompt_id = (data.get("prompt_id") or "").strip()
    rating = data.get("rating")
    comment = ((data.get("comment") or "").strip())[:1000]
    if not get_prompt_by_id(prompt_id):
        return jsonify({"error": "unknown prompt_id"}), 400
    if not isinstance(rating, int) or rating < 1 or rating > 5:
        return jsonify({"error": "rating must be 1-5 integer"}), 400
    db.add_rating(prompt_id, rating, comment, g.current_user["id"] if getattr(g, 'current_user', None) else None)
    _log_event("rating", {"prompt_id": prompt_id, "rating": rating})
    return jsonify({"ok": True})


@app.get("/api/prompts")
def api_prompts():
    prompts = get_all_prompts()
    q = (request.args.get("q") or "").strip().lower()
    category = (request.args.get("category") or "").strip()
    tag = (request.args.get("tag") or "").strip().lower()
    if category:
        prompts = [p for p in prompts if p.category == category]
    if tag:
        prompts = [p for p in prompts if any(tag == t.lower() for t in p.tags)]
    if q:
        prompts = [p for p in prompts if q in (p.title + " " + p.goal + " " + " ".join(p.tags)).lower()]
    return jsonify({"count": len(prompts), "prompts": [prompt_to_dict(p) for p in prompts]})


@app.get("/api/prompts/<prompt_id>")
def api_prompt(prompt_id: str):
    p = get_prompt_by_id(prompt_id)
    if not p:
        return jsonify({"error": "not found"}), 404
    return jsonify(prompt_to_dict(p))


@app.get("/api/prompts/<prompt_id>/export.md")
def export_prompt_md(prompt_id: str):
    p = get_prompt_by_id(prompt_id)
    if not p:
        abort(404)
    md = f"""# {p.title}

- Category: {p.category}
- Difficulty: {p.difficulty}
- Tags: {', '.join(p.tags)}
- Goal: {p.goal}

## Prompt template
```text
{p.prompt_template}
```

## Sample input
```text
{p.sample_input}
```

## Example output
```text
{p.sample_output}
```

## Tips
{os.linesep.join('- ' + t for t in p.tips)}

## When to use
{p.when_to_use}

## When not to use
{p.when_not_to_use}
"""
    return Response(md, mimetype="text/markdown", headers={"Content-Disposition": f"attachment; filename={p.id}.md"})


@app.get("/api/prompts/<prompt_id>/export.json")
def export_prompt_json(prompt_id: str):
    p = get_prompt_by_id(prompt_id)
    if not p:
        abort(404)
    return Response(json.dumps(prompt_to_dict(p), indent=2, ensure_ascii=False), mimetype="application/json",
                    headers={"Content-Disposition": f"attachment; filename={p.id}.json"})


@app.get("/api/export.json")
def export_all_json():
    prompts = [prompt_to_dict(p) for p in get_all_prompts()]
    return Response(json.dumps({"count": len(prompts), "prompts": prompts}, indent=2, ensure_ascii=False),
                    mimetype="application/json", headers={"Content-Disposition": "attachment; filename=ai-prompt-star-prompts.json"})


@app.get("/api/lint/<prompt_id>")
def api_lint(prompt_id: str):
    p = get_prompt_by_id(prompt_id)
    if not p:
        return jsonify({"error": "not found"}), 404
    quality = _prompt_quality(p)
    issues = []
    if not re.search(r"\{[a-zA-Z0-9_]+\}", p.prompt_template):
        issues.append("No {placeholders} found; consider making the prompt customizable.")
    if len(p.tips) < 2:
        issues.append("Add at least 2 tips.")
    if not p.when_to_use:
        issues.append("Missing 'when_to_use'.")
    if not p.sample_output.strip():
        issues.append("Missing sample output.")
    return jsonify({"prompt_id": p.id, "quality": quality, "issues": issues, "ok": len(issues) == 0})


@app.get("/api/stats")
def api_stats():
    prompts = get_all_prompts()
    stats = db.get_stats()
    stats.update({
        "prompts": len(prompts),
        "categories": len(get_categories()),
        "tags": len(get_all_tags()),
    })
    return jsonify(stats)


@app.get("/stats")
def stats_page():
    prompts = get_all_prompts()
    stats = db.get_stats()
    stats.update({
        "prompts": len(prompts),
        "categories": len(get_categories()),
        "tags": len(get_all_tags()),
    })
    top_views = []
    for item in db.get_top_views(10):
        p = get_prompt_by_id(item['prompt_id'])
        top_views.append({"prompt_id": item['prompt_id'], "count": item['count'], "title": p.title if p else item['prompt_id']})
    recent_events = db.get_recent_events(20)
    return render_template("stats.html", stats=stats, top_views=top_views, recent_events=recent_events)


@app.get("/health")
def health():
    return {"status": "ok"}


def prompt_to_dict(p):
    return {
        "id": p.id,
        "title": p.title,
        "category": p.category,
        "goal": p.goal,
        "prompt_template": p.prompt_template,
        "sample_input": p.sample_input,
        "sample_output": p.sample_output,
        "tips": list(p.tips),
        "tags": list(p.tags),
        "difficulty": p.difficulty,
        "when_to_use": p.when_to_use,
        "when_not_to_use": p.when_not_to_use,
        "model_notes": p.model_notes,
        "expected_output_format": p.expected_output_format,
        "variations": list(p.variations),
    }


# --- Auth ---

@app.get('/register')
def register():
    _ensure_csrf_token()
    return render_template('register.html', error=None)


@app.post('/register')
def register_post():
    _ensure_csrf_token()
    if not _csrf_ok():
        abort(400, description='Invalid CSRF token')
    email = (request.form.get('email') or '').strip().lower()
    password = request.form.get('password') or ''
    password2 = request.form.get('password2') or ''
    if not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', email):
        return render_template('register.html', error='Please enter a valid email.'), 400
    if len(password) < 8:
        return render_template('register.html', error='Password must be at least 8 characters.'), 400
    if password != password2:
        return render_template('register.html', error='Passwords do not match.'), 400
    if db.get_user_by_email(email):
        return render_template('register.html', error='An account with that email already exists.'), 400
    user = db.create_user(email, password)
    session['session_token'] = db.create_session(user['id'])
    _log_event('register', {'user_id': user['id'], 'email': email})
    return redirect(url_for('index'))


@app.get('/login')
def login():
    _ensure_csrf_token()
    return render_template('login.html', error=None, next=request.args.get('next', ''))


@app.post('/login')
def login_post():
    _ensure_csrf_token()
    if not _csrf_ok():
        abort(400, description='Invalid CSRF token')
    email = (request.form.get('email') or '').strip().lower()
    password = request.form.get('password') or ''
    nxt = request.form.get('next') or ''
    user = db.verify_user(email, password)
    if not user:
        return render_template('login.html', error='Invalid email or password.', next=nxt), 401
    session['session_token'] = db.create_session(user['id'])
    _log_event('login', {'user_id': user['id']})
    if nxt.startswith('/'):
        return redirect(nxt)
    return redirect(url_for('index'))


@app.post('/logout')
def logout():
    if not _csrf_ok():
        abort(400, description='Invalid CSRF token')
    token = session.get('session_token')
    db.delete_session(token)
    session.pop('session_token', None)
    return redirect(url_for('index'))


@app.get('/account')
def account():
    guard = _require_login()
    if guard:
        return guard
    return render_template('account.html')



@app.errorhandler(400)
def bad_request(e):
    msg = getattr(e, 'description', 'Bad request')
    if request.path.startswith('/api/'):
        return jsonify({"error": "bad_request", "message": str(msg)}), 400
    return render_template('error.html', code=400, title='Bad request', message=str(msg)), 400


@app.errorhandler(401)
def unauthorized(e):
    if request.path.startswith('/api/'):
        return jsonify({"error": "unauthorized"}), 401
    return render_template('error.html', code=401, title='Unauthorized', message='Please log in to continue.'), 401


@app.errorhandler(403)
def forbidden(e):
    if request.path.startswith('/api/'):
        return jsonify({"error": "forbidden"}), 403
    return render_template('error.html', code=403, title='Forbidden', message='You do not have permission to access this resource.'), 403


@app.errorhandler(404)
def not_found(e):
    if request.path.startswith('/api/'):
        return jsonify({"error": "not_found"}), 404
    return render_template('error.html', code=404, title='Not found', message='The page or resource you requested was not found.'), 404


@app.errorhandler(429)
def too_many_requests(e):
    msg = getattr(e, 'description', 'Too many requests')
    if request.path.startswith('/api/'):
        return jsonify({"error": "rate_limited", "message": str(msg)}), 429
    return render_template('error.html', code=429, title='Too many requests', message=str(msg)), 429


@app.errorhandler(500)
def server_error(e):
    if request.path.startswith('/api/'):
        return jsonify({"error": "server_error"}), 500
    return render_template('error.html', code=500, title='Something went wrong', message='An unexpected error occurred. Please try again.'), 500


if __name__ == "__main__":
    app.run(debug=True)
