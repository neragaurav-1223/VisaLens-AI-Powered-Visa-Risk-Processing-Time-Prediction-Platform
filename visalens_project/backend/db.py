"""
Simple SQLite data layer for VisaLens.
No ORM is used on purpose -- this keeps the project easy to read and
easy to explain in a college mini-project viva.
"""
import sqlite3
import os
import json
import time

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "visalens.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at REAL NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            full_name TEXT,
            destination_country TEXT,
            visa_type TEXT,
            status TEXT DEFAULT 'draft',
            risk_score INTEGER,
            success_probability INTEGER,
            data TEXT NOT NULL DEFAULT '{}',
            created_at REAL NOT NULL,
            updated_at REAL NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    conn.commit()
    conn.close()


# ---------- Users ----------

def create_user(name, email, password_hash):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO users (name, email, password_hash, created_at) VALUES (?, ?, ?, ?)",
        (name, email, password_hash, time.time()),
    )
    conn.commit()
    user_id = cur.lastrowid
    conn.close()
    return user_id


def get_user_by_email(email):
    conn = get_conn()
    row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_user_by_id(user_id):
    conn = get_conn()
    row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


# ---------- Applications ----------

def create_application(user_id, payload):
    conn = get_conn()
    cur = conn.cursor()
    now = time.time()
    cur.execute(
        """INSERT INTO applications
           (user_id, full_name, destination_country, visa_type, status,
            risk_score, success_probability, data, created_at, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            user_id,
            payload.get("full_name"),
            payload.get("destination_country"),
            payload.get("visa_type"),
            payload.get("status", "draft"),
            payload.get("risk_score"),
            payload.get("success_probability"),
            json.dumps(payload),
            now,
            now,
        ),
    )
    conn.commit()
    app_id = cur.lastrowid
    conn.close()
    return app_id


def update_application(app_id, user_id, payload):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """UPDATE applications SET
             full_name=?, destination_country=?, visa_type=?, status=?,
             risk_score=?, success_probability=?, data=?, updated_at=?
           WHERE id=? AND user_id=?""",
        (
            payload.get("full_name"),
            payload.get("destination_country"),
            payload.get("visa_type"),
            payload.get("status", "draft"),
            payload.get("risk_score"),
            payload.get("success_probability"),
            json.dumps(payload),
            time.time(),
            app_id,
            user_id,
        ),
    )
    conn.commit()
    changed = cur.rowcount
    conn.close()
    return changed > 0


def get_application(app_id, user_id):
    conn = get_conn()
    row = conn.execute(
        "SELECT * FROM applications WHERE id = ? AND user_id = ?", (app_id, user_id)
    ).fetchone()
    conn.close()
    if not row:
        return None
    result = dict(row)
    result["data"] = json.loads(result["data"])
    return result


def list_applications(user_id):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM applications WHERE user_id = ? ORDER BY updated_at DESC",
        (user_id,),
    ).fetchall()
    conn.close()
    out = []
    for row in rows:
        d = dict(row)
        d["data"] = json.loads(d["data"])
        out.append(d)
    return out


def delete_application(app_id, user_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM applications WHERE id = ? AND user_id = ?", (app_id, user_id))
    conn.commit()
    changed = cur.rowcount
    conn.close()
    return changed > 0
