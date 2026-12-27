"""Общие контролируемые данные ПЗ № 7 и изолированное окружение ПЗ № 8."""
import pytest
from werkzeug.datastructures import MultiDict

from projects.src.app import create_app


@pytest.fixture
def db_path(tmp_path):
    return tmp_path / "test.sqlite3"


@pytest.fixture
def app(db_path):
    return create_app(db_path=db_path, testing=True)


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def registration_data():
    return {
        "name": "Тест Абитуриент",
        "email": "pz8@example.test",
        "password": "Test123!",
        "confirmation": "Test123!",
    }


@pytest.fixture
def profile_form():
    # Набор P-BASE из TC-PRO-01 / TC-MAT-02 / TC-E2E-01.
    return MultiDict([
        ("citizenship", "Россия"),
        ("city", "Москва"),
        ("birth_date", "2000-05-15"),
        ("education", "Магистратура"),
        ("field", "Экономика и управление"),
        ("score", "95"),
        ("lang_0", "C1"),
        ("budget", "25000"),
        ("countries", "Германия"),
        ("countries", "Нидерланды"),
        ("countries", "Финляндия"),
        ("countries", "Польша"),
        ("countries", "Чехия"),
        ("climate", "Любой"),
        ("city_size", "Любой"),
    ])


@pytest.fixture
def expected_profile():
    # Ожидание задано из P-BASE и контракта, а не вычисляется тестируемым кодом.
    return {
        "schema_version": 1,
        "user_id": 1,
        "citizenship": "Россия",
        "city": "Москва",
        "birth_date": "2000-05-15",
        "education_level": "master",
        "field": "business",
        "exam_score": 95,
        "languages": [{"language": "en", "level": "C1"}],
        "budget_eur": 25000,
        "preferred_countries": ["DE", "NL", "FI", "PL", "CZ"],
        "climate": "any",
        "city_size": "any",
    }
