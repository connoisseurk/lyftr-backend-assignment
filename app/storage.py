# app/storage.py
import sqlite3
from datetime import datetime
from app.models import get_db

def insert_message(data):
    conn = get_db()
    try:
        conn.execute("""
        INSERT INTO messages VALUES (?,?,?,?,?,?)
        """, (
            data["message_id"],
            data["from"],
            data["to"],
            data["ts"],
            data.get("text"),
            datetime.utcnow().isoformat() + "Z"
        ))
        conn.commit()
        return "created"
    except sqlite3.IntegrityError:
        return "duplicate"
    finally:
        conn.close()

def fetch_messages(limit, offset, from_, since, q):
    conn = get_db()
    query = "SELECT * FROM messages WHERE 1=1"
    params = []

    if from_:
        query += " AND from_msisdn=?"
        params.append(from_)
    if since:
        query += " AND ts>=?"
        params.append(since)
    if q:
        query += " AND text LIKE ?"
        params.append(f"%{q}%")

    total = conn.execute(query.replace("*", "COUNT(*)"), params).fetchone()[0]

    query += " ORDER BY ts ASC, message_id ASC LIMIT ? OFFSET ?"
    params.extend([limit, offset])

    rows = conn.execute(query, params).fetchall()
    conn.close()
    return rows, total

def stats():
    conn = get_db()
    total = conn.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
    senders = conn.execute("""
        SELECT from_msisdn, COUNT(*) as c
        FROM messages
        GROUP BY from_msisdn
        ORDER BY c DESC
        LIMIT 10
    """).fetchall()
    first = conn.execute("SELECT MIN(ts) FROM messages").fetchone()[0]
    last = conn.execute("SELECT MAX(ts) FROM messages").fetchone()[0]
    conn.close()

    return total, senders, first, last
