import re
import hashlib
import secrets

users = {}

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def is_valid_email(email: str) -> bool:
    return bool(EMAIL_RE.match(email or ""))


def is_strong_password(password: str) -> bool:
    if not password or len(password) < 8:
        return False
    has_upper = any(c.isupper() for c in password)
    has_lower = any(c.islower() for c in password)
    has_digit = any(c.isdigit() for c in password)
    has_special = any(not c.isalnum() for c in password)
    return has_upper and has_lower and has_digit and has_special


def hash_password(password: str, salt: str | None = None) -> tuple[str, str]:
    if salt is None:
        salt = secrets.token_hex(16)
    digest = hashlib.sha256((salt + password).encode("utf-8")).hexdigest()
    return digest, salt


def register_user(name: str, email: str, password: str) -> dict:
    name = (name or "").strip()
    email = (email or "").strip().lower()

    if not name:
        return {"ok": False, "error": "Введите имя"}
    if not is_valid_email(email):
        return {"ok": False, "error": "Некорректный email"}
    if not is_strong_password(password):
        return {
            "ok": False,
            "error": "Пароль должен быть не менее 8 символов, содержать заглавную, строчную букву, цифру и спецсимвол",
        }
    if email in users:
        return {"ok": False, "error": "Пользователь с таким email уже зарегистрирован"}

    password_hash, salt = hash_password(password)
    users[email] = {
        "name": name,
        "email": email,
        "password_hash": password_hash,
        "salt": salt,
        "email_confirmed": True,
    }
    return {"ok": True, "user": users[email]}
