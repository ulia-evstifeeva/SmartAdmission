"""ФТ-01 / UC-01 — программная часть TC-REG-01, TC-REG-05, TC-REG-06."""
import sqlite3
from contextlib import closing

import pytest

from projects.src.app import module

registration = module("user-registration", "service")


@pytest.fixture
def registration_db(db_path):
    registration.init_db(db_path)
    return db_path


@pytest.mark.smoke
def test_registration_success(registration_db):
    """TC-REG-01: новый аккаунт с ID и записью в отдельной БД."""
    result = registration.register_user(
        "Тест Регистрация", "reg-01@example.test", "Test123!", db_path=registration_db
    )

    assert result == {
        "ok": True,
        "user": {
            "user_id": 1,
            "name": "Тест Регистрация",
            "email": "reg-01@example.test",
            "email_confirmed": True,
        },
    }
    with closing(sqlite3.connect(registration_db)) as db:
        rows = db.execute("SELECT id, email, email_confirmed FROM users").fetchall()
    assert rows == [(1, "reg-01@example.test", 1)]


def test_registration_duplicate_email(registration_db):
    """TC-REG-05: повторный email не создаёт вторую запись."""
    first = registration.register_user(
        "Тест Регистрация", "reg-01@example.test", "Test123!", db_path=registration_db
    )
    assert first["ok"] is True

    duplicate = registration.register_user(
        "Другой абитуриент", "reg-01@example.test", "Test123!", db_path=registration_db
    )

    assert duplicate["ok"] is False
    assert duplicate["code"] == "duplicate"
    with closing(sqlite3.connect(registration_db)) as db:
        rows = db.execute("SELECT id, name, email FROM users").fetchall()
    assert rows == [(1, "Тест Регистрация", "reg-01@example.test")]


@pytest.mark.parametrize(
    "length, accepted",
    [
        pytest.param(7, False, id="TC-REG-06-A"),
        pytest.param(8, True, id="TC-REG-06-B"),
        pytest.param(9, True, id="TC-REG-06-C"),
        pytest.param(127, True, id="TC-REG-06-D"),
        pytest.param(128, True, id="TC-REG-06-E"),
        pytest.param(129, False, id="TC-REG-06-F"),
    ],
)
def test_password_length_bounds(length, accepted):
    """Модульная проверка длины пароля; состав четырёх групп неизменен."""
    password = "Aa1!" + "x" * (length - 4)

    assert len(password) == length
    assert registration.is_strong_password(password) is accepted
