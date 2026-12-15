import json
import os
import tempfile
from pathlib import Path

import pytest

from prompts_data import get_all_prompts, get_all_tags


@pytest.fixture()
def client(tmp_path, monkeypatch):
    db_path = tmp_path / "test.db"
    monkeypatch.setenv("PROMPT_STAR_DB", str(db_path))
    monkeypatch.setenv("PROMPT_STAR_SECRET_KEY", "test-secret")
    import importlib
    import db as dbmod
    import app as appmod
    importlib.reload(dbmod)
    dbmod.DB_PATH = db_path
    dbmod.init_db()
    importlib.reload(appmod)
    appmod.app.config["TESTING"] = True
    return appmod.app.test_client()


def _register(client, email="admin@example.com", password="password123"):
    # first user becomes admin
    r = client.get("/register")
    assert r.status_code == 200
    # extract csrf token from page
    html = r.get_data(as_text=True)
    import re
    m = re.search(r'name="csrf_token" value="([^"]+)"', html)
    token = m.group(1) if m else ""
    return client.post("/register", data={"email": email, "password": password, "password2": password, "csrf_token": token}, follow_redirects=True)


def test_catalog_expanded_and_quality_fields():
    prompts = get_all_prompts()
    assert len(prompts) >= 25
    cats = {p.category for p in prompts}
    for needed in ['Data Analysis', 'HR', 'Sales', 'Support', 'Education']:
        assert needed in cats
    for p in prompts:
        assert p.difficulty in {'Beginner', 'Intermediate', 'Advanced'}
        assert p.when_to_use
        assert p.when_not_to_use
        assert p.expected_output_format


def test_filters_tag_and_difficulty_and_sort(client):
    r = client.get('/?tag=sql')
    assert r.status_code == 200
    assert b'Natural Language to SQL Query' in r.data
    r = client.get('/?difficulty=Intermediate')
    assert r.status_code == 200
    assert b'Decision Matrix for a Tough Choice' in r.data
    r = client.get('/?sort=az')
    assert r.status_code == 200


def test_builder_collections_favorites_pages(client):
    assert client.get('/builder').status_code == 200
    assert client.get('/builder?prompt=blog-post-draft').status_code == 200
    assert client.get('/collections').status_code == 200
    assert client.get('/collections/launch-a-blog-post').status_code == 200
    assert client.get('/favorites').status_code == 200
    r = client.get('/generator')
    assert r.status_code == 200
    assert b'Universal Prompt Generator' in r.data
    r = client.get('/generator?prompt=blog-post-draft')
    assert r.status_code == 200
    assert b'Remixing from:' in r.data
    r = client.get('/api/master-prompt')
    assert r.status_code == 200
    assert b'Copy-Ready Prompt Template' in r.data
    r = client.get('/stats')
    assert r.status_code == 200
    assert b'Usage & library stats' in r.data
    # collections API/export
    r = client.get('/api/collections')
    assert r.status_code == 200
    assert r.get_json()['count'] >= 3
    r = client.get('/api/collections/launch-a-blog-post')
    assert r.status_code == 200
    assert r.get_json()['id'] == 'launch-a-blog-post'
    r = client.get('/api/collections/launch-a-blog-post/export.json')
    assert r.status_code == 200
    r = client.get('/api/collections/launch-a-blog-post/export.md')
    assert r.status_code == 200


def test_submission_flow_and_moderation(client):
    # register admin (first user)
    r = _register(client)
    assert r.status_code == 200
    # get csrf for submit
    page = client.get('/submit').get_data(as_text=True)
    import re
    token = re.search(r'name="csrf_token" value="([^"]+)"', page).group(1)
    resp = client.post('/submit', data={
        'csrf_token': token,
        'title':'Test Prompt','category':'Writing','goal':'g','prompt_template':'do {x}',
        'sample_input':'x: hi','sample_output':'ok','tips':'t1','tags':'test','author_name':'me','tested_engines':'ChatGPT'
    })
    assert resp.status_code == 200
    assert b'Submission received' in resp.data
    # moderation requires admin (logged in)
    resp = client.get('/submissions')
    assert resp.status_code == 200
    assert b'Test Prompt' in resp.data
    # approve
    page = resp.get_data(as_text=True)
    token = re.search(r'name="csrf_token" value="([^"]+)"', page).group(1)
    sid = re.search(r'/submissions/([^/]+)/status', page).group(1)
    resp = client.post(f'/submissions/{sid}/status', data={'status':'approved', 'csrf_token': token}, follow_redirects=True)
    assert resp.status_code == 200
    assert b'approved' in resp.data.lower()


def test_api_feedback_rating_export_lint_stats(client):
    pid = get_all_prompts()[0].id

    r = client.post('/api/feedback', json={'prompt_id': pid, 'helpful': True, 'comment': 'nice'})
    assert r.status_code == 200 and r.get_json()['ok'] is True

    r = client.post('/api/ratings', json={'prompt_id': pid, 'rating': 5, 'comment': 'great'})
    assert r.status_code == 200 and r.get_json()['ok'] is True

    r = client.get('/api/prompts')
    assert r.status_code == 200
    assert r.get_json()['count'] >= 25

    r = client.get(f'/api/prompts/{pid}')
    assert r.status_code == 200
    assert r.get_json()['id'] == pid

    r = client.get(f'/api/prompts/{pid}/export.json')
    assert r.status_code == 200
    assert 'prompt_template' in r.get_data(as_text=True)

    r = client.get(f'/api/prompts/{pid}/export.md')
    assert r.status_code == 200
    assert '# ' in r.get_data(as_text=True)

    r = client.get('/api/export.json')
    assert r.status_code == 200

    r = client.get(f'/api/lint/{pid}')
    assert r.status_code == 200
    body = r.get_json()
    assert 'quality' in body and 'issues' in body

    r = client.get('/api/stats')
    assert r.status_code == 200
    stats = r.get_json()
    assert stats['prompts'] >= 25
    assert stats['feedback_count'] == 1
    assert stats['ratings_count'] == 1


def test_tags_present():
    tags = get_all_tags()
    assert 'sql' in tags
    assert len(tags) >= 20


def test_api_index_and_prompt_copy_fields(client):
    r = client.get('/api')
    assert r.status_code == 200
    data = r.get_json()
    assert data['name'] == 'AI Prompt Star API'
    paths = [e['path'] for e in data['endpoints']]
    assert '/api/prompts' in paths
    assert '/api/master-prompt' in paths
    assert '/healthz' in paths

    r = client.get('/healthz')
    assert r.status_code == 200
    assert r.get_json()['ok'] is True

    r = client.get('/master-prompt')
    assert r.status_code == 200
    assert b'Universal Prompt Generation Engine' in r.data
    r = client.get('/api/system-prompt')
    assert r.status_code == 200
    assert b'AI Prompt Star' in r.data


def test_stack_option_on_prompt_page(client):
    r = client.get('/prompts/code-explain-debug?stack=python-fastapi')
    assert r.status_code == 200
    assert b'Stack preference' in r.data
    assert b'FastAPI' in r.data
