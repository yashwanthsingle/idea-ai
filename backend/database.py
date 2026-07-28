import sqlite3
import json
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), 'database.sqlite')

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS search_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            query TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS datasets (
            ref TEXT PRIMARY KEY,
            title TEXT,
            size TEXT,
            creator TEXT,
            rating REAL,
            votes INTEGER,
            url TEXT,
            description TEXT,
            created_at TEXT NOT NULL,
            preview_json TEXT
        )
    ''')
    try:
        c.execute('ALTER TABLE datasets ADD COLUMN preview_json TEXT')
    except sqlite3.OperationalError:
        pass # Column already exists
    c.execute('''
        CREATE TABLE IF NOT EXISTS blueprints (
            id TEXT PRIMARY KEY,
            dataset_ref TEXT NOT NULL,
            summary TEXT,
            ideas TEXT,
            roadmap TEXT,
            visualizations TEXT,
            resume TEXT,
            research TEXT,
            patents TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY(dataset_ref) REFERENCES datasets(ref)
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS usage_stats (
            key TEXT PRIMARY KEY,
            value INTEGER NOT NULL DEFAULT 0
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            message TEXT,
            created_at TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

def store_search_history(query):
    if not query:
        return
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('INSERT INTO search_history (query, created_at) VALUES (?, ?)', 
              (query, datetime.utcnow().isoformat()))
    c.execute('SELECT id FROM search_history ORDER BY id DESC LIMIT 20')
    ids = [row[0] for row in c.fetchall()]
    if ids:
        c.execute(f'DELETE FROM search_history WHERE id < ?', (min(ids),))
    conn.commit()
    conn.close()

def get_search_history():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT id, query, created_at FROM search_history ORDER BY id DESC LIMIT 20')
    rows = c.fetchall()
    conn.close()
    return [{"id": r[0], "query": r[1], "createdAt": r[2]} for r in rows]


def clear_search_history():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('DELETE FROM search_history')
    conn.commit()
    conn.close()


def store_feedback(name: str, email: str, message: str):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        'INSERT INTO feedback (name, email, message, created_at) VALUES (?, ?, ?, ?)',
        (name, email, message, datetime.utcnow().isoformat())
    )
    conn.commit()
    conn.close()


def increment_usage(key: str = 'visitors', amount: int = 1):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        INSERT INTO usage_stats (key, value)
        VALUES (?, ?)
        ON CONFLICT(key) DO UPDATE SET value = usage_stats.value + excluded.value
    ''', (key, amount))
    conn.commit()
    conn.close()


def get_usage_stats():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT key, value FROM usage_stats')
    rows = c.fetchall()
    conn.close()
    return {r[0]: r[1] for r in rows}


def store_dataset(d):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        INSERT INTO datasets (ref, title, size, creator, rating, votes, url, description, created_at, preview_json)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(ref) DO UPDATE SET
            title=excluded.title,
            size=excluded.size,
            creator=excluded.creator,
            rating=excluded.rating,
            votes=excluded.votes,
            url=excluded.url,
            description=excluded.description,
            preview_json=COALESCE(excluded.preview_json, datasets.preview_json)
    ''', (d['ref'], d.get('title'), d.get('size'), d.get('creator'), d.get('rating'), d.get('votes'), d.get('url'), d.get('description'), datetime.utcnow().isoformat(), d.get('preview_json')))
    conn.commit()
    conn.close()

def get_dataset(ref):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT * FROM datasets WHERE ref = ?', (ref,))
    row = c.fetchone()
    conn.close()
    if not row:
        return None
    return {
        "ref": row[0], "title": row[1], "size": row[2], "creator": row[3],
        "rating": row[4], "votes": row[5], "url": row[6], "description": row[7],
        "createdAt": row[8], "preview_json": row[9]
    }

def get_existing_blueprint(dataset_ref):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT * FROM blueprints WHERE dataset_ref = ? ORDER BY created_at DESC LIMIT 1', (dataset_ref,))
    row = c.fetchone()
    conn.close()
    if not row:
        return None
    return {
        "id": row[0], "datasetRef": row[1], "summary": row[2], "ideas": row[3],
        "roadmap": row[4], "visualizations": row[5], "resume": row[6], "research": row[7],
        "patents": row[8], "createdAt": row[9]
    }

def store_blueprint(b):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        INSERT INTO blueprints (id, dataset_ref, summary, ideas, roadmap, visualizations, resume, research, patents, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (b['id'], b['datasetRef'], json.dumps(b['summary']), json.dumps(b['ideas']),
          json.dumps(b['roadmap']), json.dumps(b['visualizations']), json.dumps(b['resume']),
          json.dumps(b['research']), json.dumps(b['patents']), b.get('createdAt', datetime.utcnow().isoformat())))
    conn.commit()
    conn.close()

def get_all_blueprints():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT * FROM blueprints ORDER BY created_at DESC')
    rows = c.fetchall()
    
    results = []
    for row in rows:
        c.execute('SELECT * FROM datasets WHERE ref = ?', (row[1],))
        d_row = c.fetchone()
        dataset = None
        if d_row:
            dataset = {
                "ref": d_row[0], "title": d_row[1], "size": d_row[2], "creator": d_row[3],
                "rating": d_row[4], "votes": d_row[5], "url": d_row[6], "description": d_row[7],
                "createdAt": d_row[8], "preview_json": d_row[9]
            }
        
        results.append({
            "id": row[0], "dataset": dataset, "summary": json.loads(row[2]), "ideas": json.loads(row[3]),
            "roadmap": json.loads(row[4]), "visualizations": json.loads(row[5]), "resume": json.loads(row[6]),
            "research": json.loads(row[7]), "patents": json.loads(row[8]), "createdAt": row[9]
        })
    conn.close()
    return results

def get_blueprint_by_id(id_val):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT * FROM blueprints WHERE id = ?', (id_val,))
    row = c.fetchone()
    if not row:
        conn.close()
        return None
        
    c.execute('SELECT * FROM datasets WHERE ref = ?', (row[1],))
    d_row = c.fetchone()
    dataset = None
    if d_row:
        dataset = {
            "ref": d_row[0], "title": d_row[1], "size": d_row[2], "creator": d_row[3],
            "rating": d_row[4], "votes": d_row[5], "url": d_row[6], "description": d_row[7],
            "createdAt": d_row[8], "preview_json": d_row[9]
        }
    conn.close()
    
    return {
        "id": row[0], "dataset": dataset, "summary": json.loads(row[2]), "ideas": json.loads(row[3]),
        "roadmap": json.loads(row[4]), "visualizations": json.loads(row[5]), "resume": json.loads(row[6]),
        "research": json.loads(row[7]), "patents": json.loads(row[8]), "createdAt": row[9]
    }
