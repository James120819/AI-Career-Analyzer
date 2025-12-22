import os
import json
import sqlite3
DB_NAME = os.environ.get("DB_NAME", "career_analyzer.db")
def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn
def initialize_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS analysis_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT NOT NULL,
            user_skills TEXT NOT NULL,
            match_score INTEGER NOT NULL,
            missing_skills TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()
    conn.close()
def get_recent_history(limit=10):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT id, role, user_skills, match_score, missing_skills, created_at
        FROM analysis_runs
        ORDER BY created_at DESC
        LIMIT ?
        """,
        (limit,),
    )
    rows = cur.fetchall()
    conn.close()
    history = []
    for r in rows:
        # missing_skills stored as JSON text in DB
        try:
            missing = json.loads(r["missing_skills"]) if r["missing_skills"] else []
        except Exception:
            missing = []
        history.append(
            {
                "id": r["id"],
                "role": r["role"],
                "user_skills": r["user_skills"],
                "match_score": r["match_score"],
                "missing_skills": missing,
                "created_at": r["created_at"],
            }
        )
    return history

def clear_history():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM analysis_runs")
    conn.commit()
    conn.close()