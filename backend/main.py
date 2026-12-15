import asyncio, os, re, hashlib, importlib.util, secrets
from collections import OrderedDict
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal
from fastapi import FastAPI, Depends, HTTPException, Query, APIRouter, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response, RedirectResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import select, update, func, inspect, text
from sqlalchemy.orm import Session
from .database import Base, engine, get_db, SessionLocal
from .models import Quote
from .schemas import QuoteCreate, QuoteUpdate, QuoteResponse
from .seed import seed_database

@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(engine)
    with engine.begin() as conn:
        cols = {c['name'] for c in inspect(conn).get_columns('quotes')}
        if 'likes' not in cols: conn.execute(text('ALTER TABLE quotes ADD COLUMN likes INTEGER NOT NULL DEFAULT 0'))
        if 'created_at' not in cols: conn.execute(text('ALTER TABLE quotes ADD COLUMN created_at TIMESTAMP'))
    # Startup repair only, under table lock; never reset a healthy sequence on each insert.
    if engine.dialect.name == 'postgresql':
        with engine.begin() as conn:
            conn.execute(text('LOCK TABLE quotes IN SHARE ROW EXCLUSIVE MODE'))
            seq = conn.scalar(text("SELECT pg_get_serial_sequence('quotes','id')"))
            if seq:
                maximum = conn.scalar(text('SELECT COALESCE(MAX(id),0) FROM quotes'))
                next_id = conn.scalar(text('SELECT nextval(CAST(:seq AS regclass))'), {'seq':seq})
                if maximum >= next_id: conn.execute(text('SELECT setval(CAST(:seq AS regclass), :maximum, true)'), {'seq':seq,'maximum':maximum})
    with SessionLocal() as db: seed_database(db)
    yield

app = FastAPI(title='SAAR • Literary Wisdom API', version='4.1.0', lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=[s.strip() for s in os.getenv('CORS_ORIGINS','http://localhost:5173,http://127.0.0.1:5173').split(',') if s.strip()], allow_methods=['GET','POST','PUT','DELETE'], allow_headers=['Content-Type','X-Editor-Token'])
router = APIRouter()

def require_editor(x_editor_token: str | None = Header(default=None)):
    expected=os.getenv('SAAR_EDITOR_TOKEN','')
    if not expected or not secrets.compare_digest((x_editor_token or '').encode(), expected.encode()):
        raise HTTPException(403, 'Only a configured administrator can edit or delete shared quotes')

def get_quote(db, quote_id):
    q = db.get(Quote, quote_id)
    if not q: raise HTTPException(404, 'Quote not found')
    return q

@router.get('/health')
def health(db: Session=Depends(get_db)):
    db.execute(text('SELECT 1'))
    return {'status':'online','editor_required':True,'public_contributions':True,'admin_enabled':bool(os.getenv('SAAR_EDITOR_TOKEN','')),'database':engine.dialect.name,'quotes':db.scalar(select(func.count()).select_from(Quote)), 'tts':'edge-tts' if importlib.util.find_spec('edge_tts') else 'browser fallback'}

@router.get('/quotes', response_model=list[QuoteResponse])
def quotes(category: str | None=None, search: str | None=None, sort_by: Literal['newest','likes']='newest', db: Session=Depends(get_db)):
    stmt=select(Quote)
    if category and category.lower()!='all': stmt=stmt.where(Quote.category==category)
    if search:
        from sqlalchemy import or_
        stmt=stmt.where(or_(Quote.text.contains(search,autoescape=True),Quote.author.contains(search,autoescape=True),Quote.category.contains(search,autoescape=True)))
    return list(db.scalars(stmt.order_by(*([Quote.likes.desc()] if sort_by=='likes' else []),Quote.created_at.desc(),Quote.id.desc())))

@router.get('/quotes/random',response_model=QuoteResponse)
def random_quote(exclude: int | None=None, db:Session=Depends(get_db)):
    stmt=select(Quote)
    if exclude is not None: stmt=stmt.where(Quote.id!=exclude)
    q=db.scalar(stmt.order_by(func.random()).limit(1)) or db.scalar(select(Quote).limit(1))
    if not q: raise HTTPException(404,'No quotes available')
    return q

@router.get('/quotes/popular',response_model=list[QuoteResponse])
def popular(limit:int=Query(5,ge=1,le=100),db:Session=Depends(get_db)):
    return list(db.scalars(select(Quote).order_by(Quote.likes.desc(),Quote.id.desc()).limit(limit)))

@router.get('/quotes/{quote_id}',response_model=QuoteResponse)
def single(quote_id:int,db:Session=Depends(get_db)): return get_quote(db,quote_id)

@router.post('/quotes',response_model=QuoteResponse,status_code=201)
def create(payload:QuoteCreate,db:Session=Depends(get_db)):
    if db.scalar(select(Quote.id).where(Quote.text==payload.text, Quote.author==payload.author).limit(1)) is not None:
        raise HTTPException(409, 'This quote is already in the library.')
    q=Quote(**payload.model_dump()); db.add(q); db.commit(); db.refresh(q); return q

@router.put('/quotes/{quote_id}',response_model=QuoteResponse,dependencies=[Depends(require_editor)])
def edit(quote_id:int,payload:QuoteUpdate,db:Session=Depends(get_db)):
    q=get_quote(db,quote_id)
    for k,v in payload.model_dump(exclude_unset=True).items(): setattr(q,k,v)
    db.commit(); db.refresh(q); return q

@router.delete('/quotes/{quote_id}',dependencies=[Depends(require_editor)])
def delete(quote_id:int,db:Session=Depends(get_db)):
    db.delete(get_quote(db,quote_id)); db.commit(); return {'deleted':quote_id}

@router.post('/quotes/{quote_id}/like',response_model=QuoteResponse)
def like(quote_id:int,db:Session=Depends(get_db)):
    result=db.execute(update(Quote).where(Quote.id==quote_id).values(likes=Quote.likes+1))
    if result.rowcount==0: raise HTTPException(404,'Quote not found')
    db.commit(); return get_quote(db,quote_id)

def voice_for(s, gender: Literal['male', 'female']='male'):
    female = gender == 'female'
    if re.search(r'[\u0900-\u097f]', s):
        return 'hi-IN-SwaraNeural' if female else 'hi-IN-MadhurNeural'
    if re.search(r'[\u0600-\u06ff]', s):
        return 'ur-PK-UzmaNeural' if female else 'ur-PK-AsadNeural'
    return 'en-IN-NeerjaNeural' if female else 'en-IN-PrabhatNeural'

def narration_text(quote, author):
    quote = quote.strip()
    author = (author or '').strip()
    if not author:
        return quote
    prefix = ('रचना: ' if re.search(r'[\u0900-\u097f]', quote) else
              'کلام: ' if re.search(r'[\u0600-\u06ff]', quote) else 'By ')
    pause = '' if quote.endswith(('.', '!', '?', '।', '॥', '۔', '؟', '…')) else '.'
    return quote + pause + '\n\n' + prefix + author

cache=OrderedDict(); gate=asyncio.Semaphore(3)
@router.get('/quotes/{quote_id}/tts')
async def tts(quote_id:int,voice:Literal['male','female']='male',db:Session=Depends(get_db)):
    q=get_quote(db,quote_id)
    phrase=narration_text(q.text,q.author)
    gender=voice
    voice=voice_for(q.text,gender)
    db.close()
    pitch='+2Hz' if gender=='female' else '-10Hz'
    rate='-8%' if gender=='female' else '-12%'
    key=hashlib.sha256((voice+'|'+pitch+'|'+rate+'|'+phrase).encode()).hexdigest()
    if key not in cache:
        try:
            import edge_tts
            async def synth():
                async with gate:
                    data=bytearray()
                    async for chunk in edge_tts.Communicate(phrase,voice,rate=rate,pitch=pitch).stream():
                        if chunk['type']=='audio': data.extend(chunk['data'])
                    if not data: raise ValueError('No audio')
                    return bytes(data)
            audio=await asyncio.wait_for(synth(),timeout=12)
            cache[key]=audio
            while len(cache)>12: cache.popitem(last=False)
        except Exception as exc:
            raise HTTPException(503,'Neural voice unavailable; use browser narration') from exc
    return Response(cache[key],media_type='audio/mpeg',headers={'Cache-Control':'private, max-age=3600','X-Voice':voice})

app.include_router(router,prefix='/api')
app.include_router(router,include_in_schema=False)
@app.get('/')
def root(): return RedirectResponse('/studio/',status_code=307)
frontend=Path(__file__).resolve().parent.parent/'frontend'
app.mount('/studio',StaticFiles(directory=frontend,html=True),name='studio')
