import sqlite3
import hashlib
import json
import os
import secrets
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
            verification_code TEXT,
            is_admin INTEGER DEFAULT 0
        )
    """)

    cursor.execute("PRAGMA table_info(users)")
    columns = [row[1] for row in cursor.fetchall()]
    if "is_verified" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN is_verified INTEGER DEFAULT 0")
    if "verification_code" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN verification_code TEXT")
    # Migração segura: adiciona a coluna de administrador em bancos já existentes.
    if "is_admin" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN is_admin INTEGER DEFAULT 0")

    # CORRIGIDO: a coluna "stats" faltava (o INSERT/SELECT usavam e dava erro).
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS teams (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            pokemon_name TEXT NOT NULL,
            sprite_url TEXT,
            stats TEXT,
            pokemon_id INTEGER,
            types TEXT,
            moves TEXT DEFAULT '[]',
            moves_version_group TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)

    # Migração para bancos já existentes
    cursor.execute("PRAGMA table_info(teams)")
    cols = [row[1] for row in cursor.fetchall()]
    if "stats" not in cols:
        cursor.execute("ALTER TABLE teams ADD COLUMN stats TEXT")
    if "pokemon_id" not in cols:
        cursor.execute("ALTER TABLE teams ADD COLUMN pokemon_id INTEGER")
    if "types" not in cols:
        cursor.execute("ALTER TABLE teams ADD COLUMN types TEXT")
    if "moves" not in cols:
        cursor.execute("ALTER TABLE teams ADD COLUMN moves TEXT DEFAULT '[]'")
    if "moves_version_group" not in cols:
        cursor.execute("ALTER TABLE teams ADD COLUMN moves_version_group TEXT")

    # NOVO: tabela de analytics usada por log_event / get_analytics_stats
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS analytics_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_type TEXT NOT NULL,
            page_url TEXT,
            search_term TEXT,
            pokemon_name TEXT,
            user_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()

    # Garante o administrador definido em ADMIN_USERNAME / ADMIN_EMAIL no .env.
    _apply_admin_from_env()


def _apply_admin_from_env():
    """Promove automaticamente o usuário configurado por variável de ambiente."""
    username = (os.environ.get("ADMIN_USERNAME") or "").strip()
    email = (os.environ.get("ADMIN_EMAIL") or "").strip()
    if username:
        set_user_admin(username=username, is_admin=True)
    if email:
        set_user_admin(email=email, is_admin=True)


def set_user_admin(username: str | None = None, is_admin: bool = True,
                   email: str | None = None) -> bool:
    """Define (ou remove) o status de administrador de um usuário.

    Pode ser usada pelo username e/ou e-mail. Retorna True se algum registro
    foi atualizado.
    """
    if not username and not email:
        return False

    conn = get_connection()
    cursor = conn.cursor()
    value = 1 if is_admin else 0

    if username:
        cursor.execute(
            "UPDATE users SET is_admin = ? WHERE username = ?",
            (value, username)
        )
    else:
        cursor.execute(
            "UPDATE users SET is_admin = ? WHERE email = ?",
            (value, email)
        )

    conn.commit()
    updated = cursor.rowcount > 0
    conn.close()
    return updated


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def _generate_verification_code() -> str:
    return str(secrets.randbelow(1000000)).zfill(6)


def register_user(username: str, email: str, password: str) -> tuple[bool, str, str | None]:
    conn = get_connection()
    cursor = conn.cursor()

    verification_code = _generate_verification_code()

    try:
        cursor.execute(
            "INSERT INTO users (username, email, password_hash, verification_code, is_verified) VALUES (?, ?, ?, ?, 0)",
            (username, email, hash_password(password), verification_code)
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
        "SELECT id, username, email, password_hash, is_verified, is_admin "
        "FROM users WHERE username = ?",
        (username,)
    )
    user = cursor.fetchone()
    conn.close()

    if user and user["password_hash"] == hash_password(password):
        if not user["is_verified"]:
            return False, "E-mail não verificado. Verifique sua caixa de entrada.", None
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

    if user["is_verified"]:
        conn.close()
        return True, "E-mail já verificado."

    if user["verification_code"] != code:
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

    if user["is_verified"]:
        conn.close()
        return True, "E-mail já verificado.", None

    new_code = _generate_verification_code()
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
        "SELECT id, pokemon_name, sprite_url, stats, pokemon_id, types, moves, moves_version_group, created_at "
        "FROM teams WHERE user_id = ? ORDER BY created_at, id",
        (user_id,)
    )
    rows = cursor.fetchall()
    conn.close()

    team = []
    for row in rows:
        team.append({
            "team_id": row["id"],
            "pokemon_id": row["pokemon_id"],
            "pokemon_name": row["pokemon_name"],
            "sprite_url": row["sprite_url"],
            "types": json.loads(row["types"]) if row["types"] else [],
            "stats": json.loads(row["stats"]) if row["stats"] else {},
            "moves_version_group": row["moves_version_group"],
            "moves": json.loads(row["moves"]) if row["moves"] else [],
            "created_at": row["created_at"]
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


def get_team_pokemon(user_id: int, team_id: int) -> dict | None:
    """Busca um Pokémon específico do time pelo seu ID da linha."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, pokemon_name, sprite_url, stats, pokemon_id, types, moves, moves_version_group "
        "FROM teams WHERE id = ? AND user_id = ?",
        (team_id, user_id)
    )
    row = cursor.fetchone()
    conn.close()

    if not row:
        return None

    # CORRIGIDO: os indices estavam trocados; agora usa os nomes das colunas.
    return {
        "team_id": row["id"],
        "pokemon_name": row["pokemon_name"],
        "sprite_url": row["sprite_url"],
        "pokemon_id": row["pokemon_id"],
        "types": json.loads(row["types"]) if row["types"] else [],
        "stats": json.loads(row["stats"]) if row["stats"] else {},
        "moves": json.loads(row["moves"]) if row["moves"] else [],
        "moves_version_group": row["moves_version_group"],
    }


def update_team_moves(user_id: int, team_id: int, moves: list, version_group: str) -> bool:
    """Atualiza os golpes e a versão de um Pokémon do time."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE teams SET moves = ?, moves_version_group = ? WHERE id = ? AND user_id = ?",
        (json.dumps(moves), version_group, team_id, user_id)
    )
    conn.commit()
    success = cursor.rowcount > 0
    conn.close()
    return success


def update_team_pokemon_metadata(user_id: int, team_id: int, pokemon_id: int | None = None,
                                 types: list | None = None) -> bool:
    """Faz backfill de pokemon_id e types para linhas antigas."""
    conn = get_connection()
    cursor = conn.cursor()

    updates = []
    params = []
    if pokemon_id is not None:
        updates.append("pokemon_id = ?")
        params.append(pokemon_id)
    if types is not None:
        updates.append("types = ?")
        params.append(json.dumps(types))

    if not updates:
        conn.close()
        return False

    # CORRIGIDO: a ordem dos parametros estava errada (user_id/team_id vinham antes).
    params.extend([team_id, user_id])
    query = f"UPDATE teams SET {', '.join(updates)} WHERE id = ? AND user_id = ?"
    cursor.execute(query, params)
    conn.commit()
    success = cursor.rowcount > 0
    conn.close()
    return success


# ---------------------------------------------------------------------------
# NOVO: analytics (faltavam log_event e get_analytics_stats)
# ---------------------------------------------------------------------------

def log_event(event_type: str, page_url: str | None = None, search_term: str | None = None,
              pokemon_name: str | None = None, user_id: int | None = None, **_extra) -> bool:
    """Registra um evento de analytics. Nunca derruba a aplicacao se falhar."""
    try:
        conn = get_connection()
        conn.execute(
            "INSERT INTO analytics_events (event_type, page_url, search_term, pokemon_name, user_id) "
            "VALUES (?, ?, ?, ?, ?)",
            (event_type, page_url, search_term, pokemon_name, user_id)
        )
        conn.commit()
        conn.close()
        return True
    except Exception:
        return False


def get_analytics_stats() -> dict:
    """Estatisticas para a pagina /relatorios."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) AS c FROM analytics_events WHERE event_type = 'page_view'")
    total_views = cursor.fetchone()["c"]

    cursor.execute("SELECT COUNT(*) AS c FROM users")
    total_users = cursor.fetchone()["c"]

    cursor.execute("SELECT COUNT(DISTINCT user_id) AS c FROM teams")
    total_teams = cursor.fetchone()["c"]

    cursor.execute(
        "SELECT search_term AS name, COUNT(*) AS count FROM analytics_events "
        "WHERE event_type = 'search' AND search_term IS NOT NULL AND search_term != '' "
        "GROUP BY search_term ORDER BY count DESC LIMIT 5"
    )
    top_searches = [dict(r) for r in cursor.fetchall()]

    cursor.execute(
        "SELECT pokemon_name AS name, COUNT(*) AS count FROM teams "
        "GROUP BY pokemon_name ORDER BY count DESC LIMIT 5"
    )
    top_pokemon = [dict(r) for r in cursor.fetchall()]

    cursor.execute(
        "SELECT page_url AS name, COUNT(*) AS count FROM analytics_events "
        "WHERE event_type = 'page_view' AND page_url IS NOT NULL "
        "GROUP BY page_url ORDER BY count DESC LIMIT 5"
    )
    top_pages = [dict(r) for r in cursor.fetchall()]

    conn.close()
    return {
        "total_views": total_views,
        "total_users": total_users,
        "total_teams": total_teams,
        "top_searches": top_searches,
        "top_pokemon": top_pokemon,
        "top_pages": top_pages,
    }