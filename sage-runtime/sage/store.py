"""Local-only event store and optional historical FTS index."""
import sqlite3, json, re, uuid
from pathlib import Path
from .policy import State

SCHEMA = '''
CREATE TABLE IF NOT EXISTS sessions (id TEXT PRIMARY KEY, state TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS turns (id INTEGER PRIMARY KEY, session TEXT NOT NULL, input TEXT NOT NULL, answer TEXT NOT NULL, trace TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, text TEXT NOT NULL UNIQUE);
CREATE VIRTUAL TABLE IF NOT EXISTS history USING fts5(ref UNINDEXED, title, body, tokenize='unicode61');
CREATE TABLE IF NOT EXISTS history_ids (ref TEXT PRIMARY KEY);
'''
class Store:
    def __init__(self, path):
        self.path = str(path)
        if self.path != ':memory:':
            p = Path(path).expanduser(); p.parent.mkdir(parents=True, exist_ok=True)
            self.path = str(p)
        self.db = sqlite3.connect(self.path)
        self.db.executescript(SCHEMA)
        if self.path != ':memory:':
            try: Path(self.path).chmod(0o600)
            except OSError: pass
    def new_session(self): return uuid.uuid4().hex[:12]
    def load(self, session):
        row = self.db.execute('SELECT state FROM sessions WHERE id=?',(session,)).fetchone()
        return State.load(json.loads(row[0])) if row else State()
    def recent(self, session, limit=6):
        rows=self.db.execute('SELECT input,answer FROM turns WHERE session=? ORDER BY id DESC LIMIT ?', (session,limit)).fetchall()
        return [{'user':u[:2000],'assistant':a[:2500]} for u,a in reversed(rows)]
    def remember(self, text):
        with self.db: self.db.execute('INSERT OR IGNORE INTO notes(text) VALUES (?)',(text,))
    def notes(self): return [r[0] for r in self.db.execute('SELECT text FROM notes ORDER BY id DESC LIMIT 20')]
    def log(self, session, state, stimulus, answer, trace):
        with self.db:
            self.db.execute('INSERT INTO turns(session,input,answer,trace) VALUES (?,?,?,?)',(session,stimulus,answer,json.dumps(trace,ensure_ascii=False)))
            self.db.execute('INSERT INTO sessions(id,state) VALUES (?,?) ON CONFLICT(id) DO UPDATE SET state=excluded.state',(session,json.dumps(state.dump())))
    def history_add(self, ref, title, body):
        cur=self.db.execute('INSERT OR IGNORE INTO history_ids VALUES (?)',(ref,))
        if cur.rowcount: self.db.execute('INSERT INTO history VALUES (?,?,?)',(ref,title,body))
        return bool(cur.rowcount)
    def retrieve(self, query, limit=4):
        stop={'sage','what','that','this','with','have','about','from','your','please','come','back','would','could','should','there','where','when','just','look','into'}
        terms=list(dict.fromkeys(w.lower() for w in re.findall(r'\b[a-zA-Z]{4,}\b',query) if w.lower() not in stop))[:10]
        if not terms: return []
        q=' OR '.join('"'+w+'"' for w in terms)
        rows=self.db.execute('SELECT ref,title,snippet(history,2,\'[\',\']\',\' … \',90) FROM history WHERE history MATCH ? ORDER BY bm25(history) LIMIT ?', (q,limit)).fetchall()
        return [{'ref':r,'title':t[:160],'excerpt':b[:1400]} for r,t,b in rows]
