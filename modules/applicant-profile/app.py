"""Автономная анкета SmartAdmission. Один локальный профиль."""
import json
import os
import re
import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
app.config.update(DATABASE=os.getenv("PROFILE_DB", Path(__file__).with_name("profile.sqlite")),
                  MAX_CONTENT_LENGTH=64 * 1024, TRUSTED_HOSTS=["127.0.0.1", "localhost"])
app.json.ensure_ascii = False
LANGUAGES = ["Английский", "Немецкий", "Французский", "Итальянский", "Русский"]
LEVELS = ["A1", "A2", "B1", "B2", "C1", "C2", "Носитель"]
COUNTRIES = ["Германия", "Италия", "Франция", "Канада", "Австрия"]
OPTIONS = {
    "education": ["Среднее общее", "Среднее профессиональное", "Бакалавриат", "Специалитет", "Магистратура"],
    "climate": ["Любой", "Умеренный", "Тёплый", "Холодный"],
    "city_size": ["Любой", "Малый", "Средний", "Крупный"],
}

# Единый справочник интеграции согласован с демонстрационным каталогом подбора.
INT_EDUCATION = {"Среднее образование": "secondary", "Бакалавриат": "bachelor", "Магистратура": "master"}
INT_FIELDS = {"ИТ и аналитика": "it", "Экономика и управление": "business", "Инженерия": "engineering", "Гуманитарные науки": "humanities"}
INT_COUNTRIES = {"Германия": "DE", "Нидерланды": "NL", "Финляндия": "FI", "Польша": "PL", "Чехия": "CZ"}
INT_LANGUAGES = {"Английский": "en", "Немецкий": "de", "Нидерландский": "nl", "Финский": "fi", "Польский": "pl", "Чешский": "cs"}
INT_CLIMATE = {"Любой": "any", "Умеренный": "mild", "Прохладный": "cool"}
INT_CITY = {"Любой": "any", "Небольшой": "small", "Крупный": "large"}
INT_OPTIONS = {"education": list(INT_EDUCATION), "climate": list(INT_CLIMATE), "city_size": list(INT_CITY)}


def canonical_profile(data, user_id):
    """Преобразует проверенные поля анкеты v5 в согласованный JSON v1."""
    return {"schema_version": 1, "user_id": user_id,
            "citizenship": data["citizenship"], "city": data["city"], "birth_date": data["birth_date"],
            "education_level": INT_EDUCATION[data["education"]], "field": INT_FIELDS[data["field"]],
            "exam_score": data["score"], "budget_eur": data["budget"],
            "languages": [{"language": INT_LANGUAGES[name], "level": "native" if level == "Носитель" else level}
                          for name, level in data["languages"].items()],
            "preferred_countries": [INT_COUNTRIES[c] for c in data["countries"]],
            "climate": INT_CLIMATE[data["climate"]], "city_size": INT_CITY[data["city_size"]]}


def profile(value=None, *, db_path=None, user_id=1):
    with closing(sqlite3.connect(db_path if db_path is not None else app.config["DATABASE"])) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS profile (id INTEGER PRIMARY KEY, data TEXT NOT NULL)")
        if value is not None:
            db.execute("INSERT OR REPLACE INTO profile VALUES (?, ?)", (user_id, json.dumps(value, ensure_ascii=False)))
        row = db.execute("SELECT data FROM profile WHERE id=?", (user_id,)).fetchone()
        return json.loads(row[0]) if row else {}


def validate(form, *, integrated=False):
    options = INT_OPTIONS if integrated else OPTIONS
    language_names = list(INT_LANGUAGES) if integrated else LANGUAGES
    country_names = list(INT_COUNTRIES) if integrated else COUNTRIES
    data, errors = {"currency": "EUR"}, {}
    for key in ["citizenship", "city", "field"]:
        value = form.get(key, "").strip()
        if not (1 <= len(value) <= 80 and any(c.isalpha() for c in value)):
            errors[key] = "Введите название до 80 символов, содержащее буквы."
        data[key] = value
    try:
        born = date.fromisoformat(form.get("birth_date", ""))
        if born >= date.today() or (integrated and born < date(1900, 1, 1)):
            raise ValueError
        data["birth_date"] = born.isoformat()
    except ValueError:
        errors["birth_date"] = "Укажите дату в прошлом."
    for key, choices in options.items():
        data[key] = form.get(key)
        if data[key] not in choices:
            errors[key] = "Выберите значение из списка."
    if integrated and data.get("field") not in INT_FIELDS:
        errors["field"] = "Выберите направление из списка"
    for key, low, high, hint in [
        ("score", 0, 100, "Введите целое число от 0 до 100."),
        ("budget", 1, 1000000 if integrated else 999999999, "Укажите бюджет от 1 до 1 000 000 €" if integrated else "Укажите бюджет от 1 до 999 999 999 € без дробной части."),
    ]:
        raw = form.get(key, "").strip()
        if not re.fullmatch(r"[0-9]{1,9}", raw) or not low <= int(raw) <= high:
            errors[key] = hint
        else:
            data[key] = int(raw)
    languages = {}
    for i, name in enumerate(language_names):
        key = f"lang_{i}"
        level = form.get(key)
        if level and level not in LEVELS:
            errors[key] = "Выберите уровень A1–C2 или «Носитель»."
        elif level:
            languages[name] = level
    if not languages and not any(k.startswith("lang_") for k in errors):
        errors["lang_0"] = "Укажите уровень хотя бы для одного языка."
    data["languages"] = languages
    countries = list(dict.fromkeys(form.getlist("countries")))
    if (not integrated and not countries) or not set(countries).issubset(country_names):
        errors["countries"] = "Выберите страны из списка"
    data["countries"] = countries
    return data, errors


@app.after_request
def no_cache(response):
    response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/")
@app.get("/api/profile/form")
def show_form():
    return render_template("index.html", p=profile(), languages=LANGUAGES, levels=LEVELS,
                           countries=COUNTRIES, options=OPTIONS)


@app.post("/api/profile")
def save():
    if request.headers.get("X-Profile") != "form":
        return jsonify(errors={"form": "Откройте анкету заново."}), 400
    data, errors = validate(request.form)
    if errors:
        return jsonify(errors=errors), 400
    profile(data)
    return jsonify(message="Анкета успешно сохранена")


@app.get("/api/profile/export")
def export():
    data = profile()
    if not data:
        return jsonify(error="Сначала сохраните анкету."), 404
    for key in ("citizenship", "city", "birth_date"):
        data.pop(key)
    response = jsonify(data)
    response.headers["Content-Disposition"] = 'attachment; filename="profile.json"'
    return response


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5002)
