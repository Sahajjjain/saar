import os, tempfile, sys, types
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
_temp=tempfile.TemporaryDirectory()
os.environ['DATABASE_URL']='sqlite:///'+str(Path(_temp.name)/'test.db')
from backend.main import app, voice_for, narration_text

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

def test_crud_likes_validation(client,monkeypatch):
    monkeypatch.setenv("SAAR_EDITOR_TOKEN","local-test-secret")
    headers={"X-Editor-Token":"local-test-secret"}
    data={'text':'زندگی ایک سفر ہے','author':'Test','category':'Urdu Shayari'}
    r=client.post('/api/quotes',json=data); assert r.status_code==201
    q=r.json(); i=q['id']; assert q['text']==data['text'] and q['likes']==0
    assert client.post(f'/api/quotes/{i}/like').json()['likes']==1
    r=client.put(f'/quotes/{i}',json={'text':'नई कविता।'},headers=headers); assert r.status_code==200 and r.json()['likes']==1
    assert client.put(f'/quotes/{i}',json={'text':None},headers=headers).status_code==422
    assert client.post('/quotes',json={'text':'  '}).status_code==422
    assert client.post('/quotes',json={'text':'Valid quote','likes':999}).status_code==422
    assert client.get(f'/quotes/{i}').json()['text']=='नई कविता।'
    assert client.delete(f'/quotes/{i}',headers=headers).status_code==200
    assert client.get(f'/quotes/{i}').status_code==404
    assert client.post(f'/quotes/{i}/like').status_code==404

def test_persistence(client,monkeypatch):
    monkeypatch.setenv("SAAR_EDITOR_TOKEN","local-test-secret")
    q=client.post('/quotes',json={'text':'Persistent quote','author':'Test','category':'Life'}).json()
    with TestClient(app) as second:
        assert second.get(f'/quotes/{q["id"]}').json()['text']=='Persistent quote'
    client.delete(f'/quotes/{q["id"]}',headers={"X-Editor-Token":"local-test-secret"})

def test_script_and_tts_missing(client,monkeypatch):
    assert voice_for('नमस्ते')=='hi-IN-MadhurNeural'
    assert voice_for('زندگی')=='ur-PK-AsadNeural'
    assert voice_for('Hello')=='en-IN-PrabhatNeural'
    monkeypatch.setitem(sys.modules,'edge_tts',None)
    assert client.get('/quotes/2/tts').status_code==503
    assert client.get('/quotes/999999/tts').status_code==404


def test_public(client,monkeypatch):
    monkeypatch.setenv('SAAR_EDITOR_TOKEN','test-secret')
    payload={'text':'A new community verse','author':'Community Author','category':'Life'}
    r=client.post('/api/quotes',json=payload); assert r.status_code==201,r.text
    i=r.json()['id']; assert client.get(f'/api/quotes/{i}').json()['author']==payload['author']
    assert client.post('/api/quotes',json=payload).status_code==409
    assert client.post('/api/quotes',json={'text':' '}).status_code==422
    assert client.put(f'/api/quotes/{i}',json={'text':'Cannot edit'}).status_code==403
    assert client.delete(f'/api/quotes/{i}').status_code==403
    assert client.put(f'/api/quotes/{i}',json={'text':'Admin edit'},headers={'X-Editor-Token':'test-secret'}).status_code==200
    assert client.delete(f'/api/quotes/{i}',headers={'X-Editor-Token':'test-secret'}).status_code==200

def test_no_key_configured(client,monkeypatch):
    monkeypatch.delenv('SAAR_EDITOR_TOKEN',raising=False)
    q=client.post('/api/quotes',json={'text':'Another new verse'}).json(); i=q['id']
    assert client.delete(f'/api/quotes/{i}').status_code==403
    assert client.put(f'/api/quotes/{i}',json={'text':'No editing'}).status_code==403
    assert client.get('/api/health').json()['public_contributions'] is True
    assert client.post(f'/api/quotes/{i}/like').json()['likes']==1

def test_voices(client,monkeypatch):
    for text,m,f in [('Hello','en-IN-PrabhatNeural','en-IN-NeerjaNeural'),('नमस्ते','hi-IN-MadhurNeural','hi-IN-SwaraNeural'),('زندگی','ur-PK-AsadNeural','ur-PK-UzmaNeural')]:
        assert voice_for(text,'male')==m and voice_for(text,'female')==f
    assert narration_text('Hello','Author')=='Hello.\n\nBy Author'
    assert 'रचना: कबीर' in narration_text('नमस्ते','कबीर')
    calls=[]
    class Speech:
        def __init__(self,text,voice,**kw): calls.append((text,voice,kw))
        async def stream(self): yield {'type':'audio','data':b'test-audio'}
    monkeypatch.setitem(sys.modules,'edge_tts',types.SimpleNamespace(Communicate=Speech))
    q=client.post('/api/quotes',json={'text':'Speak this aloud','author':'Jane'}).json(); i=q['id']
    for gender,voice in [('female','en-IN-NeerjaNeural'),('male','en-IN-PrabhatNeural')]:
        r=client.get(f'/api/quotes/{i}/tts',params={'voice':gender});assert r.status_code==200 and r.headers['x-voice']==voice and r.content==b'test-audio'
    assert calls[0][0]=='Speak this aloud.\n\nBy Jane';assert calls[0][2]['pitch']=='+2Hz'
    assert client.get(f'/api/quotes/{i}/tts?voice=other').status_code==422
