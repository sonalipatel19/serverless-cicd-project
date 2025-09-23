from app import app

def test_root_json():
    client = app.test_client()
    r = client.get('/')
    assert r.status_code == 200
    assert r.json == {"message": "hello world"}

def test_ui_html():
    client = app.test_client()
    r = client.get('/ui')
    assert r.status_code == 200
    assert b"Welcome to Serverless Azure Functions" in r.data
