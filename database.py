import sqlite3
from pathlib import Path

DB_NAME = Path(__file__).with_name("resume.db")

def init_db():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS analysis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT,
            resume_score REAL,
            ats_score REAL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def save_analysis(role, resume_score, ats_score):
    conn = sqlite3.connect(DB_NAME)
    conn.execute("""
        INSERT INTO analysis
        (role, resume_score, ats_score)
        VALUES (?, ?, ?)
    """, (role, resume_score, ats_score))
    conn.commit()
    conn.close()

def get_history():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("""
        SELECT * FROM analysis
        ORDER BY id DESC
    """).fetchall()
    conn.close()
    return rows