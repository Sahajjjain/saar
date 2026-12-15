import os
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

url = os.environ.get('DATABASE_URL') or 'sqlite:///' + str(Path(__file__).with_name('quotes.db'))
if url.startswith('postgres://'):
    url = 'postgresql://' + url[len('postgres://'):]
engine = create_engine(url, pool_pre_ping=True, **({'connect_args': {'check_same_thread': False}} if url.startswith('sqlite') else {}))
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)
class Base(DeclarativeBase): pass

def get_db():
    with SessionLocal() as db:
        yield db
