"""Local SQLite authentication and traveler profile store for TravelWise AI."""

from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import hmac
from pathlib import Path
import re
import secrets
import sqlite3

DEFAULT_DB_PATH = Path(__file__).resolve().parent / "data" / "users.db"
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
TRAVEL_STYLES = ["Budget Explorer", "Balanced Comfort", "Luxury Concierge"]
PBKDF2_ITERATIONS = 260_000


@contextmanager
def _connect(db_path: Path = DEFAULT_DB_PATH):
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def hash_password(password: str, salt: bytes | None = None) -> str:
    """Hash a password using PBKDF2-HMAC-SHA256 with a random 16-byte salt."""
    salt_bytes = salt if salt is not None else secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt_bytes,
        PBKDF2_ITERATIONS,
    )
    return f"{salt_bytes.hex()}${digest.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verify a password against a stored salt$digest string in constant time."""
    if "$" not in stored_hash:
        return False
    salt_hex, digest_hex = stored_hash.split("$", 1)
    try:
        salt_bytes = bytes.fromhex(salt_hex)
        expected_digest = bytes.fromhex(digest_hex)
    except ValueError:
        return False
    computed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt_bytes,
        PBKDF2_ITERATIONS,
    )
    return hmac.compare_digest(computed, expected_digest)


def init_auth_db(db_path: Path = DEFAULT_DB_PATH) -> None:
    """Create the users table. Users register their own accounts."""
    with _connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                travel_style TEXT NOT NULL DEFAULT 'Balanced Comfort',
                home_city TEXT NOT NULL DEFAULT 'Mysuru',
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def _row_to_user(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "full_name": row["full_name"],
        "email": row["email"],
        "travel_style": row["travel_style"],
        "home_city": row["home_city"],
        "created_at": row["created_at"],
    }


def register_user(
    full_name: str,
    email: str,
    password: str,
    confirm_password: str,
    travel_style: str = "Balanced Comfort",
    home_city: str = "Mysuru",
    db_path: Path = DEFAULT_DB_PATH,
) -> tuple[bool, str, dict | None]:
    """Validate and register a new traveler account."""
    clean_name = full_name.strip()
    clean_email = email.strip().lower()
    clean_city = home_city.strip() or "Mysuru"
    chosen_style = travel_style if travel_style in TRAVEL_STYLES else TRAVEL_STYLES[1]

    if len(clean_name) < 2:
        return False, "Please enter your full name (at least 2 characters).", None
    if not EMAIL_RE.match(clean_email):
        return False, "Please enter a valid email address.", None
    if len(password) < 6:
        return False, "Password must be at least 6 characters long.", None
    if password != confirm_password:
        return False, "Passwords do not match.", None

    init_auth_db(db_path)
    with _connect(db_path) as conn:
        existing = conn.execute(
            "SELECT id FROM users WHERE email = ?",
            (clean_email,),
        ).fetchone()
        if existing is not None:
            return False, "An account with this email already exists. Try signing in instead.", None

        now_iso = datetime.now(timezone.utc).isoformat()
        cur = conn.execute(
            """
            INSERT INTO users (full_name, email, password_hash, travel_style, home_city, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (clean_name, clean_email, hash_password(password), chosen_style, clean_city, now_iso),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM users WHERE id = ?", (cur.lastrowid,)).fetchone()
        return True, "Account created! Welcome to TravelWise AI.", _row_to_user(row)


def authenticate_user(
    email: str,
    password: str,
    db_path: Path = DEFAULT_DB_PATH,
) -> tuple[bool, str, dict | None]:
    """Authenticate a user by email and password."""
    clean_email = email.strip().lower()
    if not clean_email or not password:
        return False, "Please enter both your email and password.", None

    init_auth_db(db_path)
    with _connect(db_path) as conn:
        row = conn.execute("SELECT * FROM users WHERE email = ?", (clean_email,)).fetchone()
        if row is None or not verify_password(password, row["password_hash"]):
            return False, "Invalid email or password.", None
        return True, f"Welcome back, {row['full_name']}!", _row_to_user(row)


def update_user_profile(
    user_id: int,
    full_name: str,
    home_city: str,
    travel_style: str = "Balanced Comfort",
    db_path: Path = DEFAULT_DB_PATH,
) -> tuple[bool, str, dict | None]:
    """Update traveler profile details."""
    clean_name = full_name.strip()
    clean_city = home_city.strip() or "Mysuru"
    chosen_style = travel_style if travel_style in TRAVEL_STYLES else TRAVEL_STYLES[1]
    if len(clean_name) < 2:
        return False, "Full name must be at least 2 characters.", None

    init_auth_db(db_path)
    with _connect(db_path) as conn:
        conn.execute(
            """
            UPDATE users
            SET full_name = ?, travel_style = ?, home_city = ?
            WHERE id = ?
            """,
            (clean_name, chosen_style, clean_city, user_id),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        if row is None:
            return False, "Account not found.", None
        return True, "Traveler profile updated.", _row_to_user(row)
