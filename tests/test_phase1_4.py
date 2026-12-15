import json
from app import app
from prompts_data import get_all_prompts, get_all_tags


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


def test_filters_tag_and_difficulty_and_sort():
    client = app.test_client()
    r = client.get('/?tag=sql')
    assert r.status_code == 200
    assert b'Natural Language to SQL Query' in r.data
    r = client.get('/?difficulty=Intermediate')
    assert r.status_code == 200
    assert b'Decision Matrix for a Tough Choice' in r.data
    r = client.get('/?sort=az')
    assert r.status_code == 200


def test_builder_collections_favorites_pages():
    client = app.test_client()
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


def test_submission_flow_and_moderation(tmp_path, monkeypatch):
    # isolate data dir
    import app as appmod
    monkeypatch.setattr(appmod, 'DATA_DIR', tmp_path)
    monkeypatch.setattr(appmod, 'SUBMISSIONS_FILE', tmp_path / 'submissions.json')
    monkeypatch.setattr(appmod, 'FEEDBACK_FILE', tmp_path / 'feedback.json')
    monkeypatch.setattr(appmod, 'RATINGS_FILE', tmp_path / 'ratings.json')
    monkeypatch.setattr(appmod, 'EVENTS_FILE', tmp_path / 'events.json')
    client = app.test_client()
    # submit
    resp = client.post('/submit', data={
        'title':'Test Prompt','category':'Writing','goal':'g','prompt_template':'do {x}',
        'sample_input':'x: hi','sample_output':'ok','tips':'t1','tags':'test','author_name':'me','tested_engines':'ChatGPT'
    })
    assert resp.status_code == 200
    assert b'Submission received' in resp.data
    # list
    resp = client.get('/submissions')
    assert b'Test Prompt' in resp.data
    subs = json.loads((tmp_path / 'submissions.json').read_text())
    assert subs[0]['status'] == 'pending'
    sid = subs[0]['id']
    # moderate
    resp = client.post(f'/submissions/{sid}/status', data={'status':'approved'}, follow_redirects=True)
    assert resp.status_code == 200
    subs = json.loads((tmp_path / 'submissions.json').read_text())
    assert subs[0]['status'] == 'approved'


def test_api_feedback_rating_export_lint_stats(tmp_path, monkeypatch):
    import app as appmod
    monkeypatch.setattr(appmod, 'DATA_DIR', tmp_path)
    monkeypatch.setattr(appmod, 'SUBMISSIONS_FILE', tmp_path / 'submissions.json')
    monkeypatch.setattr(appmod, 'FEEDBACK_FILE', tmp_path / 'feedback.json')
    monkeypatch.setattr(appmod, 'RATINGS_FILE', tmp_path / 'ratings.json')
    monkeypatch.setattr(appmod, 'EVENTS_FILE', tmp_path / 'events.json')
    client = app.test_client()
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


def test_api_index_and_prompt_copy_fields():
    client = app.test_client()
    r = client.get('/api')
    assert r.status_code == 200
    data = r.get_json()
    assert data['name'] == 'AI Prompt Star API'
    paths = [e['path'] for e in data['endpoints']]
    assert '/api/prompts' in paths
    assert '/api/master-prompt' in paths

    r = client.get('/master-prompt')
    assert r.status_code == 200
    assert b'Universal Prompt Generation Engine' in r.data
    r = client.get('/api/system-prompt')
    assert r.status_code == 200
    assert b'AI Prompt Star' in r.data

