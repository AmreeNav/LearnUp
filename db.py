import sqlite3, os
from flask import g

DB_PATH = os.path.join(os.path.dirname(__file__), 'learnup.db')

def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db

def init_db():
    db = sqlite3.connect(DB_PATH)
    with open(os.path.join(os.path.dirname(__file__),'schema.sql'),'r',encoding='utf-8') as f:
        db.executescript(f.read())
    with open(os.path.join(os.path.dirname(__file__),'seeds.sql'),'r',encoding='utf-8') as f:
        db.executescript(f.read())
    db.commit()
    db.close()
