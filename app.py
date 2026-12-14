from __future__ import annotations

from flask import Flask, abort, render_template, request

from prompts_data import AI_ENGINES, build_engine_links, get_categories, get_prompt_by_id, get_all_prompts

app = Flask(__name__)


@app.get("/")
def index():
    q = (request.args.get("q") or "").strip().lower()
    category = (request.args.get("category") or "").strip()

    prompts = get_all_prompts()
    if category:
        prompts = [p for p in prompts if p.category == category]
    if q:
        prompts = [
            p
            for p in prompts
            if q in p.title.lower()
            or q in p.goal.lower()
            or q in p.category.lower()
            or any(q in t.lower() for t in p.tags)
        ]

    return render_template(
        "index.html",
        prompts=prompts,
        categories=get_categories(),
        active_category=category,
        q=q,
        total_count=len(get_all_prompts()),
    )


@app.get("/prompts/<prompt_id>")
def prompt_detail(prompt_id: str):
    prompt = get_prompt_by_id(prompt_id)
    if prompt is None:
        abort(404)
    engine_links = build_engine_links(prompt.prompt_template)
    # A version with sample input appended, ready to test.
    filled_prompt = (
        prompt.prompt_template
        + "\n\n---\nHere is my input:\n"
        + prompt.sample_input
    )
    engine_links_filled = build_engine_links(filled_prompt)
    return render_template(
        "prompt_detail.html",
        prompt=prompt,
        engine_links=engine_links,
        engine_links_filled=engine_links_filled,
        engines=AI_ENGINES,
    )


@app.get("/roadmap")
def roadmap():
    return render_template("roadmap.html")


@app.get("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    app.run(debug=True)
