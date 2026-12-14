from app import app
from prompts_data import get_all_prompts, get_prompt_by_id, build_engine_links


def test_index_returns_200():
    client = app.test_client()
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"AI Prompt Star" in resp.data


def test_index_lists_prompts():
    client = app.test_client()
    resp = client.get("/")
    # Check that each prompt detail link is present (robust to HTML escaping)
    for p in get_all_prompts():
        assert f'/prompts/{p.id}'.encode() in resp.data


def test_category_filter():
    client = app.test_client()
    resp = client.get("/?category=Writing")
    assert resp.status_code == 200
    assert b"Blog Post Draft from Notes" in resp.data
    # A coding prompt should not appear when filtered to Writing
    assert b"Natural Language to SQL Query" not in resp.data


def test_search_filter():
    client = app.test_client()
    resp = client.get("/?q=sql")
    assert resp.status_code == 200
    assert b"Natural Language to SQL Query" in resp.data


def test_prompt_detail():
    client = app.test_client()
    resp = client.get("/prompts/blog-post-draft")
    assert resp.status_code == 200
    assert b"Blog Post Draft from Notes" in resp.data
    assert b"Sample input" in resp.data
    assert b"Test this prompt" in resp.data


def test_prompt_detail_404():
    client = app.test_client()
    resp = client.get("/prompts/does-not-exist")
    assert resp.status_code == 404


def test_roadmap():
    client = app.test_client()
    resp = client.get("/roadmap")
    assert resp.status_code == 200
    assert b"Roadmap" in resp.data


def test_health():
    client = app.test_client()
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ok"


def test_build_engine_links():
    links = build_engine_links("hello world")
    names = [l["name"] for l in links]
    assert "ChatGPT" in names
    assert "Claude" in names
    assert "Gemini" in names
    assert all("hello" in l["url"] for l in links)


def test_prompt_data_integrity():
    prompts = get_all_prompts()
    assert len(prompts) >= 10
    ids = [p.id for p in prompts]
    assert len(ids) == len(set(ids)), "prompt ids must be unique"
    for p in prompts:
        assert p.id
        assert p.title
        assert p.category
        assert p.prompt_template
        assert p.sample_input
        assert p.sample_output
        assert get_prompt_by_id(p.id) == p
