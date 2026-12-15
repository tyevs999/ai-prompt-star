from __future__ import annotations

import json
import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote_plus

from flask import Flask, abort, jsonify, render_template, request, redirect, url_for, Response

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

DATA_DIR = Path(os.environ.get("PROMPT_STAR_DATA_DIR", Path(__file__).parent / "data"))
DATA_DIR.mkdir(parents=True, exist_ok=True)
SUBMISSIONS_FILE = DATA_DIR / "submissions.json"
FEEDBACK_FILE = DATA_DIR / "feedback.json"
RATINGS_FILE = DATA_DIR / "ratings.json"
EVENTS_FILE = DATA_DIR / "events.json"


def _read_json(path: Path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text())
    except Exception:
        return default


def _write_json(path: Path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False))


def _log_event(kind: str, payload: dict):
    events = _read_json(EVENTS_FILE, [])
    events.append({"ts": datetime.now(timezone.utc).isoformat(), "kind": kind, "payload": payload})
    # keep last 500
    _write_json(EVENTS_FILE, events[-500:])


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


@app.get("/prompts/<prompt_id>")
def prompt_detail(prompt_id: str):
    prompt = get_prompt_by_id(prompt_id)
    if prompt is None:
        abort(404)
    engine_links = build_engine_links(prompt.prompt_template)
    filled_prompt = prompt.prompt_template + "\n\n---\nHere is my input:\n" + prompt.sample_input
    engine_links_filled = build_engine_links(filled_prompt)
    ratings = _read_json(RATINGS_FILE, {})
    prompt_ratings = ratings.get(prompt_id, [])
    avg_rating = round(sum(r["rating"] for r in prompt_ratings) / len(prompt_ratings), 2) if prompt_ratings else None
    _log_event("view_prompt", {"prompt_id": prompt_id})
    return render_template(
        "prompt_detail.html",
        prompt=prompt,
        engine_links=engine_links,
        engine_links_filled=engine_links_filled,
        engines=AI_ENGINES,
        quality=_prompt_quality(prompt),
        avg_rating=avg_rating,
        rating_count=len(prompt_ratings),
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
    placeholders = []
    if selected:
        placeholders = sorted(set(re.findall(r"\{([a-zA-Z0-9_]+)\}", selected.prompt_template)))
    return render_template("builder.html", prompts=prompts, selected=selected, placeholders=placeholders)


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
    return render_template("submit.html", categories=get_categories())


@app.post("/submit")
def submit_prompt_post():
    submission = {
        "id": str(uuid.uuid4()),
        "status": "pending",
        "submitted_at": datetime.now(timezone.utc).isoformat(),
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
    errors = []
    for field in ["title", "category", "goal", "prompt_template", "sample_input", "sample_output"]:
        if not submission[field]:
            errors.append(f"{field} is required")
    if errors:
        return render_template("submit.html", categories=get_categories(), errors=errors, form=submission), 400
    subs = _read_json(SUBMISSIONS_FILE, [])
    subs.append(submission)
    _write_json(SUBMISSIONS_FILE, subs)
    _log_event("submission", {"id": submission["id"], "title": submission["title"]})
    return render_template("submit.html", categories=get_categories(), success=True, submission_id=submission["id"])


@app.get("/submissions")
def submissions():
    # Simple local moderation view. Not authenticated (local tool).
    subs = _read_json(SUBMISSIONS_FILE, [])
    subs = list(reversed(subs))
    return render_template("submissions.html", submissions=subs)


@app.post("/submissions/<submission_id>/status")
def submission_status(submission_id: str):
    status = (request.form.get("status") or "").strip()
    if status not in {"pending", "approved", "rejected"}:
        abort(400)
    subs = _read_json(SUBMISSIONS_FILE, [])
    found = False
    for s in subs:
        if s.get("id") == submission_id:
            s["status"] = status
            s["reviewed_at"] = datetime.now(timezone.utc).isoformat()
            found = True
            break
    if not found:
        abort(404)
    _write_json(SUBMISSIONS_FILE, subs)
    return redirect(url_for("submissions"))


@app.post("/api/feedback")
def api_feedback():
    data = request.get_json(silent=True) or {}
    prompt_id = (data.get("prompt_id") or "").strip()
    helpful = data.get("helpful")
    comment = (data.get("comment") or "").strip()
    if not get_prompt_by_id(prompt_id):
        return jsonify({"error": "unknown prompt_id"}), 400
    if helpful not in [True, False]:
        return jsonify({"error": "helpful must be boolean"}), 400
    fb = _read_json(FEEDBACK_FILE, [])
    fb.append({
        "id": str(uuid.uuid4()),
        "prompt_id": prompt_id,
        "helpful": helpful,
        "comment": comment[:1000],
        "ts": datetime.now(timezone.utc).isoformat(),
    })
    _write_json(FEEDBACK_FILE, fb[-1000:])
    _log_event("feedback", {"prompt_id": prompt_id, "helpful": helpful})
    return jsonify({"ok": True})


@app.post("/api/ratings")
def api_ratings():
    data = request.get_json(silent=True) or {}
    prompt_id = (data.get("prompt_id") or "").strip()
    rating = data.get("rating")
    comment = (data.get("comment") or "").strip()
    if not get_prompt_by_id(prompt_id):
        return jsonify({"error": "unknown prompt_id"}), 400
    if not isinstance(rating, int) or rating < 1 or rating > 5:
        return jsonify({"error": "rating must be 1-5 integer"}), 400
    ratings = _read_json(RATINGS_FILE, {})
    ratings.setdefault(prompt_id, []).append({
        "rating": rating, "comment": comment[:1000], "ts": datetime.now(timezone.utc).isoformat()
    })
    _write_json(RATINGS_FILE, ratings)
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
    ratings = _read_json(RATINGS_FILE, {})
    feedback = _read_json(FEEDBACK_FILE, [])
    subs = _read_json(SUBMISSIONS_FILE, [])
    events = _read_json(EVENTS_FILE, [])
    return jsonify({
        "prompts": len(prompts),
        "categories": len(get_categories()),
        "tags": len(get_all_tags()),
        "ratings_count": sum(len(v) for v in ratings.values()),
        "feedback_count": len(feedback),
        "submissions_count": len(subs),
        "events_count": len(events),
    })


@app.get("/stats")
def stats_page():
    prompts = get_all_prompts()
    ratings = _read_json(RATINGS_FILE, {})
    feedback = _read_json(FEEDBACK_FILE, [])
    subs = _read_json(SUBMISSIONS_FILE, [])
    events = _read_json(EVENTS_FILE, [])
    # top viewed
    view_counts = {}
    for e in events:
        if e.get('kind') == 'view_prompt':
            pid = (e.get('payload') or {}).get('prompt_id')
            if pid:
                view_counts[pid] = view_counts.get(pid, 0) + 1
    top = sorted(view_counts.items(), key=lambda x: x[1], reverse=True)[:10]
    top_views = []
    for pid, count in top:
        p = get_prompt_by_id(pid)
        top_views.append({"prompt_id": pid, "count": count, "title": p.title if p else pid})
    recent_events = list(reversed(events[-20:]))
    stats = {
        "prompts": len(prompts),
        "categories": len(get_categories()),
        "tags": len(get_all_tags()),
        "ratings_count": sum(len(v) for v in ratings.values()),
        "feedback_count": len(feedback),
        "submissions_count": len(subs),
        "events_count": len(events),
    }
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


if __name__ == "__main__":
    app.run(debug=True)
