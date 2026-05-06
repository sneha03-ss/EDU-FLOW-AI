import sqlite3
import hashlib
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "users.db")


def _hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def init_users_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            email    TEXT    UNIQUE NOT NULL,
            password TEXT    NOT NULL,
            created_at TEXT  DEFAULT (datetime('now'))
        )
    """)
    conn.commit()
    conn.close()


def signup_user(email: str, password: str) -> tuple[bool, str]:
    """
    Register a new user.
    Returns (success, message).
    """
    init_users_db()
    email = email.strip().lower()
    if not email or "@" not in email:
        return False, "Please enter a valid email address."
    if len(password) < 6:
        return False, "Password must be at least 6 characters."

    hashed = _hash_password(password)
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("INSERT INTO users (email, password) VALUES (?, ?)", (email, hashed))
        conn.commit()
        conn.close()
        return True, "Account created successfully!"
    except sqlite3.IntegrityError:
        return False, "An account with this email already exists."
    finally:
        try:
            conn.close()
        except Exception:
            pass


def login_user(email: str, password: str) -> tuple[bool, str]:
    """
    Authenticate existing user.
    Returns (success, message).
    """
    init_users_db()
    email = email.strip().lower()
    hashed = _hash_password(password)

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id FROM users WHERE email = ? AND password = ?", (email, hashed))
    row = c.fetchone()
    conn.close()

    if row:
        return True, "Login successful!"
    return False, "Invalid email or password."
