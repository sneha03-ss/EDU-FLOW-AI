import sqlite3
from datetime import datetime


DB_PATH = "eduflow_leads.db"


def init_db():
    """Initialize the SQLite database and create tables."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            course_interest TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            notes TEXT
        )
    """)
    conn.commit()
    conn.close()


def save_lead(name: str, phone: str, course_interest: str, notes: str = ""):
    """Save a lead to the database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute(
        "INSERT INTO leads (name, phone, course_interest, timestamp, notes) VALUES (?, ?, ?, ?, ?)",
        (name, phone, course_interest, timestamp, notes)
    )
    conn.commit()
    conn.close()
    return True


def get_all_leads():
    """Retrieve all leads from the database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, phone, course_interest, timestamp, notes FROM leads ORDER BY timestamp DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_lead_count():
    """Get total number of leads."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM leads")
    count = cursor.fetchone()[0]
    conn.close()
    return count


def delete_lead(lead_id: int):
    """Delete a specific lead by ID."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM leads WHERE id = ?", (lead_id,))
    conn.commit()
    conn.close()





