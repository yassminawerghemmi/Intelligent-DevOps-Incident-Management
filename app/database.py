import sqlite3,json,hashlib,hmac,os
from uuid import uuid4
from datetime import datetime,timezone
from app.config import settings

def connect():
    settings.database_path.parent.mkdir(parents=True,exist_ok=True)
    c=sqlite3.connect(settings.database_path); c.row_factory=sqlite3.Row; return c

def init_db():
    with connect() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS incidents (
        id TEXT PRIMARY KEY, created_at TEXT, service TEXT, environment TEXT,
        logs TEXT, result_json TEXT, approval TEXT DEFAULT 'pending', approval_comment TEXT DEFAULT '')""")
        # Table nécessaire à l'inscription et à l'authentification.
        c.execute("""CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY,
        email TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        created_at TEXT NOT NULL
        )""")

def convert(row):
    if not row: return None
    d=dict(row); d["result"]=json.loads(d.pop("result_json")); return d

def create(service,environment,logs,result):
    ident=str(uuid4()); date=datetime.now(timezone.utc).isoformat()
    with connect() as c:
        c.execute("INSERT INTO incidents(id,created_at,service,environment,logs,result_json) VALUES(?,?,?,?,?,?)",
                  (ident,date,service,environment,logs,json.dumps(result,ensure_ascii=False)))
    return get(ident)

def get(ident):
    with connect() as c: return convert(c.execute("SELECT * FROM incidents WHERE id=?",(ident,)).fetchone())

def all_items():
    with connect() as c: rows=c.execute("SELECT * FROM incidents ORDER BY created_at DESC LIMIT 50").fetchall()
    return [convert(x) for x in rows]

def decide(ident,decision,comment):
    with connect() as c:
        cur=c.execute("UPDATE incidents SET approval=?,approval_comment=? WHERE id=?",(decision,comment,ident))
        if cur.rowcount==0: return None
    return get(ident)


def _hash_password(password, salt=None):
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 310000)
    return salt.hex() + "$" + digest.hex()

def verify_password(password, stored):
    try:
        salt_hex, digest_hex = stored.split("$", 1)
        candidate = _hash_password(password, bytes.fromhex(salt_hex)).split("$", 1)[1]
        return hmac.compare_digest(candidate, digest_hex)
    except (ValueError, TypeError):
        return False

def create_user(email, password):
    ident = str(uuid4())
    with connect() as c:
        c.execute("INSERT INTO users(id,email,password_hash,created_at) VALUES(?,?,?,?)",
                  (ident, email.lower().strip(), _hash_password(password), datetime.now(timezone.utc).isoformat()))
    return {"id": ident, "email": email.lower().strip()}

def get_user_by_email(email):
    with connect() as c:
        row = c.execute("SELECT * FROM users WHERE email=?", (email.lower().strip(),)).fetchone()
    return dict(row) if row else None

def get_user(ident):
    with connect() as c:
        row = c.execute("SELECT id,email,created_at FROM users WHERE id=?", (ident,)).fetchone()
    return dict(row) if row else None
