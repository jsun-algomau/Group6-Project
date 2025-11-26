import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Any

from config import SQLITE_DB_PATH

os.makedirs(os.path.dirname(SQLITE_DB_PATH), exist_ok=True)


def get_connection():
    conn = sqlite3.connect(SQLITE_DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender TEXT NOT NULL,
            content TEXT NOT NULL,
            ts TEXT NOT NULL
        )"""
    )

    cur.execute(
        """CREATE TABLE IF NOT EXISTS presence (
            username TEXT PRIMARY KEY,
            status TEXT NOT NULL,
            last_seen TEXT NOT NULL
        )"""
    )

    cur.execute(
        """CREATE TABLE IF NOT EXISTS file_chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            transfer_id TEXT NOT NULL,
            sender TEXT NOT NULL,
            filename TEXT NOT NULL,
            chunk_index INTEGER NOT NULL,
            total_chunks INTEGER NOT NULL,
            data_b64 TEXT NOT NULL,
            ts TEXT NOT NULL
        )"""
    )

    conn.commit()
    conn.close()


def insert_message(sender: str, content: str, ts: str = None):
    if ts is None:
        ts = datetime.utcnow().isoformat()
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO messages(sender, content, ts) VALUES (?, ?, ?)",
        (sender, content, ts),
    )
    conn.commit()
    conn.close()


def get_recent_messages(limit: int = 50) -> List[Dict[str, Any]]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT sender, content, ts FROM messages ORDER BY id DESC LIMIT ?",
        (limit,),
    )
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows][::-1]


def update_presence(username: str, status: str):
    ts = datetime.utcnow().isoformat()
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO presence(username, status, last_seen)
               VALUES (?, ?, ?)
               ON CONFLICT(username) DO UPDATE SET
                 status = excluded.status,
                 last_seen = excluded.last_seen""",
        (username, status, ts),
    )
    conn.commit()
    conn.close()


def get_online_users() -> List[Dict[str, Any]]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT username, status, last_seen FROM presence WHERE status = 'online'"
    )
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def insert_file_chunk(
    transfer_id: str,
    sender: str,
    filename: str,
    chunk_index: int,
    total_chunks: int,
    data_b64: str,
    ts: str = None,
):
    if ts is None:
        ts = datetime.utcnow().isoformat()
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO file_chunks(
                transfer_id, sender, filename,
                chunk_index, total_chunks, data_b64, ts
            ) VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (transfer_id, sender, filename, chunk_index, total_chunks, data_b64, ts),
    )
    conn.commit()
    conn.close()


def get_file_chunks(transfer_id: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """SELECT sender, filename, chunk_index, total_chunks, data_b64, ts
               FROM file_chunks
               WHERE transfer_id = ?
               ORDER BY chunk_index ASC""",
        (transfer_id,),
    )
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]
