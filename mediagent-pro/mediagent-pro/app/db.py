import sqlite3
from pathlib import Path
from datetime import datetime, timezone
from app.config import DATABASE_PATH

def connect():
    Path(DATABASE_PATH).parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DATABASE_PATH)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    with connect() as db:
        db.executescript('''
        CREATE TABLE IF NOT EXISTS note_drafts (
          id INTEGER PRIMARY KEY AUTOINCREMENT, note_type TEXT NOT NULL,
          draft_json TEXT NOT NULL, created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS policy_documents (
          id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL,
          filename TEXT NOT NULL, region TEXT NOT NULL, source_url TEXT,
          published_date TEXT, effective_date TEXT, content TEXT NOT NULL,
          imported_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS audit_events (
          id INTEGER PRIMARY KEY AUTOINCREMENT, event_type TEXT NOT NULL,
          detail TEXT NOT NULL, created_at TEXT NOT NULL);
        ''')
        db.commit()

def now_iso():
    return datetime.now(timezone.utc).isoformat()

def audit(kind, detail):
    with connect() as db:
        db.execute("INSERT INTO audit_events(event_type,detail,created_at) VALUES(?,?,?)",
                   (kind, detail[:2000], now_iso()))
        db.commit()

def save_note(kind, payload):
    with connect() as db:
        cur = db.execute("INSERT INTO note_drafts(note_type,draft_json,created_at) VALUES(?,?,?)",
                         (kind, payload, now_iso()))
        db.commit()
        return cur.lastrowid

def save_policy_doc(d):
    with connect() as db:
        db.execute('''INSERT INTO policy_documents
        (title,filename,region,source_url,published_date,effective_date,content,imported_at)
        VALUES(?,?,?,?,?,?,?,?)''',
        (d["title"],d["filename"],d["region"],d.get("source_url"),d.get("published_date"),
         d.get("effective_date"),d["content"],now_iso()))
        db.commit()

def get_policy_docs():
    with connect() as db:
        return [dict(x) for x in db.execute("SELECT * FROM policy_documents ORDER BY imported_at DESC")]
