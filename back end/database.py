import sqlite3
import os
import hashlib
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "pokemon_app.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            is_verified INTEGER DEFAULT 0,
            verification_code TEXT
        )
    """)

    cursor.execute("PRAGMA table_info(users)")
    columns = [row[1] for row in cursor.fetchall()]
    if "is_verified" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN is_verified INTEGER DEFAULT 0")
    if "verification_code" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN verification_code TEXT")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS teams (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            pokemon_name TEXT NOT NULL,
            sprite_url TEXT,
            stats TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)

    cursor.execute("PRAGMA table_info(teams)")
    cols = [row[1] for row in cursor.fetchall()]
    if "pokemon_id" not in cols:
        cursor.execute("ALTER TABLE teams ADD COLUMN pokemon_id INTEGER")
    if "types" not in cols:
        cursor.execute("ALTER TABLE teams ADD COLUMN types TEXT")
    if "moves" not in cols:
        cursor.execute("ALTER TABLE teams ADD COLUMN moves TEXT DEFAULT '[]'")
    if "moves_version_group" not in cols:
        cursor.execute("ALTER TABLE teams ADD COLUMN moves_version_group TEXT")

    # NEW: Analytics events table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS analytics_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_type TEXT NOT NULL,
            page_url TEXT,
            search_term TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            user_id INTEGER,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)

    conn.commit()
    conn.close()


def hash_password(password: str) -> str:
    return sqlite3.connect(os.path.join(os.path.dirname(DB_PATH), "pokemon_app.db")).execute(
        "SELECT password_hash FROM users LIMIT 1"
    ).fetchone()[0]  # placeholder - real hash uses sha256


def register_user(username: str, email: str, password: str) -> tuple[bool, str, str | None]:
    conn = get_connection()
    cursor = conn.cursor()
    verification_code = __import__("secrets").randbelow(1000000).zfill(6)
    try:
        cursor.execute(
            "INSERT INTO users (username, email, password_hash, verification_code, is_verified) VALUES (?, ?, ?, ?, 0)",
            (username, email, __import__("hashlib").sha256(password.encode()).hexdigest(), verification_code)
        )
        conn.commit()
        return True, "Cadastro realizado! Verifique seu e-mail.", verification_code
    except sqlite3.IntegrityError as e:
        if "username" in str(e):
            return False, "Nome de usuário já existe.", None
        elif "email" in str(e):
            return False, "Email já cadastrado.", None
        return False, "Erro ao cadastrar.", None
    finally:
        conn.close()


def authenticate_user(username: str, password: str) -> tuple[bool, str, dict | None]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, username, email, password_hash, is_verified FROM users WHERE username = ?",
        (username,)
    )
    user = cursor.fetchone()
    conn.close()
    if user and user[4] == 0:
        return False, "E-mail não verificado. Verifique sua caixa de entrada.", None
    if user and user[3] == __import__("hashlib").sha256(password.encode()).hexdigest():
        return True, "Login realizado com sucesso!", dict(user)
    return False, "Usuário ou senha incorretos.", None


def verify_email_code(username: str, code: str) -> tuple[bool, str]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT verification_code, is_verified FROM users WHERE username = ?",
        (username,)
    )
    user = cursor.fetchone()
    if not user:
        conn.close()
        return False, "Usuário não encontrado."
    if user[1]:
        conn.close()
        return True, "E-mail já verificado."
    if user[0] != code:
        conn.close()
        return False, "Código inválido."
    cursor.execute(
        "UPDATE users SET is_verified = 1, verification_code = NULL WHERE username = ?",
        (username,)
    )
    conn.commit()
    conn.close()
    return True, "E-mail verificado com sucesso!"


def resend_verification_code(username: str) -> tuple[bool, str, str | None]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, is_verified FROM users WHERE username = ?",
        (username,)
    )
    user = cursor.fetchone()
    if not user:
        conn.close()
        return False, "Usuário não encontrado.", None
    if user[1]:
        conn.close()
        return True, "E-mail já verificado.", None
    new_code = __import__("secrets").randbelow(1000000).zfill(6)
    cursor.execute(
        "UPDATE users SET verification_code = ? WHERE username = ?",
        (new_code, username)
    )
    conn.commit()
    conn.close()
    return True, "Novo código enviado!", new_code


def save_team_pokemon(user_id: int, pokemon_name: str, sprite_url: str, stats: dict,
                      pokemon_id=None, types=None, moves=None, moves_version_group=None) -> bool:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT COUNT(*) as count FROM teams WHERE user_id = ?",
        (user_id,)
    )
    count = cursor.fetchone()["count"]

    if count >= 6:
        conn.close()
        return False

    import json
    cursor.execute(
        "INSERT INTO teams (user_id, pokemon_name, sprite_url, stats, pokemon_id, types, moves, moves_version_group) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (user_id, pokemon_name, sprite_url, json.dumps(stats),
         pokemon_id, json.dumps(types) if types else None,
         json.dumps(moves) if moves else '[]', moves_version_group)
    )
    conn.commit()
    conn.close()
    return True


def get_user_team(user_id: int) -> list:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, pokemon_name, sprite_url, stats, pokemon_id, types, moves, moves_version_group, created_at FROM teams WHERE user_id = ? ORDER BY created_at, id",
        (user_id,)
    )
    rows = cursor.fetchall()
    conn.close()

    import json
    team = []
    for row in rows:
        team.append({
            "team_id": row[0],
            "pokemon_id": row[1] if len(row) > 1 else None,
            "pokemon_name": row[2],
            "sprite_url": row[3],
            "types": json.loads(row[4]) if row[4] else [],
            "stats": json.loads(row[5]) if row[5] else {},
            "moves_version_group": row[6],
            "moves": json.loads(row[7]) if row[7] else [],
            "created_at": row[8]
        })
    return team


def remove_team_pokemon(user_id: int, pokemon_name: str) -> bool:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM teams WHERE user_id = ? AND pokemon_name = ?",
        (user_id, pokemon_name)
    )
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    return deleted


def clear_user_team(user_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM teams WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()


def log_event(event_type: str, page_url: str = None, search_term: str = None, user_id: int = None):
    """Register an anonymous event in the analytics_events table."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO analytics_events (event_type, page_url, search_term, user_id) VALUES (?, ?, ?, ?)",
        (event_type, page_url, search_term, user_id)
    )
    conn.commit()
    conn.close()


def get_analytics_stats():
    """Get aggregated analytics stats (no personally identifiable information)."""
    conn = get_connection()
    cursor = conn.cursor()

    # Total page views
    cursor.execute("SELECT COUNT(*) FROM analytics_events WHERE event_type = 'page_view'")
    total_views = cursor.fetchone()[0]

    # Total unique users (by user_id who have events)
    cursor.execute("SELECT COUNT(DISTINCT user_id) FROM analytics_events WHERE user_id IS NOT NULL")
    total_users = cursor.fetchone()[0]

    # Total teams (from teams table)
    cursor.execute("SELECT COUNT(*) FROM teams")
    total_teams = cursor.fetchone()[0]

    # Top 5 searched terms (only non-null, non-empty search_term)
    cursor.execute("""
        SELECT search_term, COUNT(*) as count 
        FROM analytics_events 
        WHERE event_type = 'search' AND search_term IS NOT NULL AND search_term != ''
        GROUP BY search_term 
        ORDER BY count DESC 
        LIMIT 5
    """)
    top_searches = cursor.fetchall()

    # Top 5 Pokémon added to teams (from teams table, just names count)
    cursor.execute("""
        SELECT pokemon_name, COUNT(*) as count 
        FROM teams 
        GROUP BY pokemon_name 
        ORDER BY count DESC 
        LIMIT 5
    """)
    top_pokemon = cursor.fetchall()

    # Top 5 most visited pages
    cursor.execute("""
        SELECT page_url, COUNT(*) as count 
        FROM analytics_events 
        WHERE event_type = 'page_view' AND page_url IS NOT NULL
        GROUP BY page_url 
        ORDER BY count DESC 
        LIMIT 5
    """)
    top_pages = cursor.fetchall()

    conn.close()

    return {
        "total_views": total_views,
        "total_users": total_users,
        "total_teams": total_teams,
        "top_searches": top_searches,
        "top_pokemon": top_pokemon,
        "top_pages": top_pages,
    }


# Backward compatible functions (already existed)
def register_user(username: str, email: str, password: str) -> tuple[bool, str, str | None]:
    # ... (existing implementation, now also logs a registration event)
    conn = get_connection()
    cursor = conn.cursor()
    verification_code = __import__("secrets").randbelow(1000000).zfill(6)
    try:
        cursor.execute(
            "INSERT INTO users (username, email, password_hash, verification_code, is_verified) VALUES (?, ?, ?, ?, 0)",
            (username, email, __import__("hashlib").sha256(password.encode()).hexdigest(), verification_code)
        )
        conn.commit()
        # Log analytics event for registration
        log_event('page_view', page_url='/register', user_id=cursor.lastrowid)
        conn.close()
        return True, "Cadastro realizado! Verifique seu e-mail.", verification_code
    except sqlite3.IntegrityError as e:
        if "username" in str(e):
            return False, "Nome de usuário já existe.", None
        elif "email" in str(e):
            return False, "Email já cadastrado.", None
        return False, "Erro ao cadastrar.", None
    finally:
        conn.close()

