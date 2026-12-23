import re
import hashlib
import secrets
import sqlite3
from contextlib import closing
from pathlib import Path

users = {}

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def is_valid_email(email: str) -> bool:
    return isinstance(email, str) and len(email) <= 254 and bool(EMAIL_RE.fullmatch(email))


def is_strong_password(password: str) -> bool:
    if not isinstance(password, str) or not 8 <= len(password) <= 128:
        return False
    has_upper = any(c.isupper() for c in password)
    has_lower = any(c.islower() for c in password)
    has_digit = any(c.isdigit() for c in password)
    has_special = any(not c.isalnum() for c in password)
    return has_upper and has_lower and has_digit and has_special


def hash_password(password: str, salt: str | None = None) -> tuple[str, str]:
    if salt is None:
        salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt), 600_000).hex()
    return digest, salt


def init_db(path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL, salt TEXT NOT NULL,
            email_confirmed INTEGER NOT NULL DEFAULT 1
        )""")


def register_user(name: str, email: str, password: str, *, db_path=None) -> dict:
    """Автономный режим сохраняет dict; общий проект передаёт путь SQLite."""
    name = name.strip() if isinstance(name, str) else ""
    email = email.strip().lower() if isinstance(email, str) else ""
    if not 1 <= len(name) <= 80:
        return {"ok": False, "error": "Введите имя (до 80 символов)"}
    if not is_valid_email(email):
        return {"ok": False, "error": "Некорректный email"}
    if not is_strong_password(password):
        return {"ok": False, "error": "Пароль: 8–128 символов, заглавная и строчная буквы, цифра и спецсимвол"}
    if db_path is None and email in users:
        return {"ok": False, "code": "duplicate", "error": "Пользователь с таким email уже зарегистрирован"}
    digest, salt = hash_password(password)
    if db_path is None:
        uid = len(users) + 1
        users[email] = {"user_id": uid, "name": name, "email": email,
                        "password_hash": digest, "salt": salt, "email_confirmed": True}
    else:
        try:
            with closing(sqlite3.connect(db_path)) as db, db:
                row = db.execute("INSERT INTO users(name,email,password_hash,salt) VALUES(?,?,?,?)",
                                 (name, email, digest, salt))
                uid = row.lastrowid
        except sqlite3.IntegrityError:
            return {"ok": False, "code": "duplicate", "error": "Пользователь с таким email уже зарегистрирован"}
    # Не возвращаем пароль, хеш или соль в интерфейс.
    return {"ok": True, "user": {"user_id": uid, "name": name,
                                 "email": email, "email_confirmed": True}}
