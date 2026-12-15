import json
from pathlib import Path
from sqlalchemy import select
from .models import Quote

def seed_database(db):
    if db.scalar(select(Quote.id).limit(1)) is not None: return
    for row in json.loads(Path(__file__).with_name('seed.json').read_text(encoding='utf-8')):
        db.add(Quote(**{k:row[k] for k in ('text','author','category','likes')}))
    db.commit()
