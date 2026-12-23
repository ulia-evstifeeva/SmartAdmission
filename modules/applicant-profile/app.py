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


def profile(value=None):
    with closing(sqlite3.connect(app.config["DATABASE"])) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS profile (id INTEGER PRIMARY KEY, data TEXT NOT NULL)")
        if value is not None:
            db.execute("INSERT OR REPLACE INTO profile VALUES (1, ?)", (json.dumps(value, ensure_ascii=False),))
        row = db.execute("SELECT data FROM profile WHERE id=1").fetchone()
        return json.loads(row[0]) if row else {}


def validate(form):
    data, errors = {"currency": "EUR"}, {}
    for key in ["citizenship", "city", "field"]:
        value = form.get(key, "").strip()
        if not (1 <= len(value) <= 80 and any(c.isalpha() for c in value)):
            errors[key] = "Введите название до 80 символов, содержащее буквы."
        data[key] = value
    try:
        born = date.fromisoformat(form.get("birth_date", ""))
        if born >= date.today():
            raise ValueError
        data["birth_date"] = born.isoformat()
    except ValueError:
        errors["birth_date"] = "Укажите дату в прошлом."
    for key, choices in OPTIONS.items():
        data[key] = form.get(key)
        if data[key] not in choices:
            errors[key] = "Выберите значение из списка."
    for key, low, high, hint in [
        ("score", 0, 100, "Введите целое число от 0 до 100."),
        ("budget", 1, 999999999, "Укажите бюджет от 1 до 999 999 999 € без дробной части."),
    ]:
        raw = form.get(key, "").strip()
        if not re.fullmatch(r"[0-9]{1,9}", raw) or not low <= int(raw) <= high:
            errors[key] = hint
        else:
            data[key] = int(raw)
    languages = {}
    for i, name in enumerate(LANGUAGES):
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
    if not countries or not set(countries).issubset(COUNTRIES):
        errors["countries"] = "Выберите хотя бы одну страну из списка."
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
