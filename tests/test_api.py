import os, tempfile, sys
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
_temp=tempfile.TemporaryDirectory()
os.environ['DATABASE_URL']='sqlite:///'+str(Path(_temp.name)/'test.db')
from backend.main import app, voice_for

@pytest.fixture(scope='module')
def client():
    with TestClient(app) as c: yield c

def test_seed_health(client):
    assert client.get('/',follow_redirects=False).status_code==307
    assert client.get('/api/health').json()['database']=='sqlite'
    assert len(client.get('/api/quotes').json())==48
    assert client.get('/studio/').status_code==200
    assert client.get('/studio/src/app.js').status_code==200
    assert client.get('/docs').status_code==200

def test_random_filter_popular(client):
    assert client.get('/quotes/random?exclude=2').json()['id']!=2
    rows=client.get('/quotes',params={'category':'हिंदी दोहे','sort_by':'likes'}).json()
    assert len(rows)==6 and rows[0]['likes']>=rows[1]['likes']
    assert len(client.get('/quotes/popular?limit=3').json())==3
    assert client.get('/quotes/popular?limit=-1').status_code==422
    assert client.get('/quotes',params={'search':'कबीर'}).json()

def test_crud_likes_validation(client):
    data={'text':'زندگی ایک سفر ہے','author':'Test','category':'Urdu Shayari'}
    r=client.post('/api/quotes',json=data); assert r.status_code==201
    q=r.json(); i=q['id']; assert q['text']==data['text'] and q['likes']==0
    assert client.post(f'/api/quotes/{i}/like').json()['likes']==1
    r=client.put(f'/quotes/{i}',json={'text':'नई कविता।'}); assert r.status_code==200 and r.json()['likes']==1
    assert client.put(f'/quotes/{i}',json={'text':None}).status_code==422
    assert client.post('/quotes',json={'text':'  '}).status_code==422
    assert client.post('/quotes',json={'text':'Valid quote','likes':999}).status_code==422
    assert client.get(f'/quotes/{i}').json()['text']=='नई कविता।'
    assert client.delete(f'/quotes/{i}').status_code==200
    assert client.get(f'/quotes/{i}').status_code==404
    assert client.post(f'/quotes/{i}/like').status_code==404

def test_persistence(client):
    q=client.post('/quotes',json={'text':'Persistent quote','author':'Test','category':'Life'}).json()
    with TestClient(app) as second:
        assert second.get(f'/quotes/{q["id"]}').json()['text']=='Persistent quote'
    client.delete(f'/quotes/{q["id"]}')

def test_script_and_tts_missing(client,monkeypatch):
    assert voice_for('नमस्ते')=='hi-IN-MadhurNeural'
    assert voice_for('زندگی')=='ur-PK-AsadNeural'
    assert voice_for('Hello')=='en-IN-PrabhatNeural'
    monkeypatch.setitem(sys.modules,'edge_tts',None)
    assert client.get('/quotes/2/tts').status_code==503
    assert client.get('/quotes/999999/tts').status_code==404


def test_editor_key(client,monkeypatch):
    monkeypatch.setenv('SAAR_EDITOR_TOKEN','local-test-secret')
    assert client.get('/api/health').json()['editor_required'] is True
    payload={'text':'Protected edit test','author':'Test','category':'Life'}
    assert client.post('/api/quotes',json=payload).status_code==403
    headers={'X-Editor-Token':'local-test-secret'}
    q=client.post('/api/quotes',json=payload,headers=headers).json()
    i=q['id']
    assert client.put(f'/api/quotes/{i}',json={'text':'New protected text'}).status_code==403
    assert client.delete(f'/api/quotes/{i}').status_code==403
    assert client.delete(f'/api/quotes/{i}',headers=headers).status_code==200
