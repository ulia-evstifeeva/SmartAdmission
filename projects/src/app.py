"""Общая точка входа SmartAdmission — каркас ПЗ № 6."""
import os
import secrets
import sqlite3
import sys
from functools import wraps
from importlib import import_module
from pathlib import Path

from flask import Flask, current_app, flash, jsonify, redirect, render_template, request, session, url_for
from werkzeug.exceptions import BadRequest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

PAGE_TITLE = "SmartAdmission — Твой путь к образованию"


def module(name, filename):
    """Импортирует существующий компонент, не копируя его алгоритм."""
    return import_module(f"modules.{name}.{filename}")


def local_secret(directory):
    path = directory / "session.key"
    if not path.exists():
        try:
            with path.open("x", encoding="ascii") as file:
                file.write(secrets.token_hex(32))
        except FileExistsError:
            pass
    return path.read_text(encoding="ascii").strip()


def requires_user(view):
    @wraps(view)
    def guarded(*args, **kwargs):
        if type(session.get("user_id")) is not int:
            if request.path.startswith("/api/"):
                return jsonify(message="Сначала зарегистрируйся"), 401
            flash("Сначала зарегистрируйся", "error")
            return redirect("/registration" if "registration" in current_app.config["CONNECTED"] else "/")
        return view(*args, **kwargs)
    return guarded


# Точка подключения Ирины
def install_registration(app):
    service = module("user-registration", "service")
    service.init_db(app.config["DB_PATH"])
    app.config["CONNECTED"].add("registration")

    @app.route("/registration", methods=["GET", "POST"])
    def registration():
        if request.method == "GET":
            return render_template("registration.html", values={})
        values = {key: request.form.get(key, "") for key in ("name", "email")}
        password = request.form.get("password", "")
        if password != request.form.get("confirmation", ""):
            return render_template("registration.html", values=values, error="Пароли не совпадают"), 400
        result = service.register_user(values["name"], values["email"], password,
                                       db_path=app.config["DB_PATH"])
        if not result["ok"]:
            status = 409 if result.get("code") == "duplicate" else 400
            return render_template("registration.html", values=values, error=result["error"]), status
        user = result["user"]
        session.clear()
        session.update(user_id=user["user_id"], name=user["name"])
        flash("Аккаунт создан, почта подтверждена в демонстрационном режиме", "success")
        return redirect("/profile" if "profile" in app.config["CONNECTED"] else "/")

    @app.post("/logout")
    def logout():
        session.clear()
        return redirect("/")


# Точка подключения Дмитрия: анкета
def install_profile(app):
    profile_module = module("applicant-profile", "app")
    app.config["CONNECTED"].add("profile")

    def saved_profile():
        return profile_module.profile(db_path=app.config["DB_PATH"], user_id=session["user_id"])

    def form_values(canonical):
        if not canonical:
            return {}
        invert = lambda choices, value: next((key for key, code in choices.items() if code == value), "")
        pm = profile_module
        return {"citizenship": canonical.get("citizenship", ""), "city": canonical.get("city", ""),
                "birth_date": canonical.get("birth_date", ""),
                "education": invert(pm.INT_EDUCATION, canonical["education_level"]),
                "field": invert(pm.INT_FIELDS, canonical["field"]),
                "score": canonical["exam_score"], "budget": canonical["budget_eur"],
                "climate": invert(pm.INT_CLIMATE, canonical["climate"]),
                "city_size": invert(pm.INT_CITY, canonical["city_size"]),
                "countries": [invert(pm.INT_COUNTRIES, c) for c in canonical["preferred_countries"]],
                "languages": {invert(pm.INT_LANGUAGES, l["language"]): "Носитель" if l["level"]=="native" else l["level"]
                              for l in canonical["languages"]}}

    @app.route("/profile", methods=["GET", "POST"])
    @requires_user
    def profile_page():
        pm = profile_module
        values, errors = form_values(saved_profile()), {}
        if request.method == "POST":
            values, errors = pm.validate(request.form, integrated=True)
            if not errors:
                data = pm.canonical_profile(values, session["user_id"])
                pm.profile(data, db_path=app.config["DB_PATH"], user_id=session["user_id"])
                flash("Анкета сохранена. Можно переходить к подбору", "success")
                return redirect("/matching" if "matching" in app.config["CONNECTED"] else "/profile")
            # При ошибке сохраняем введённые значения для исправления.
            for field in ("birth_date", "score", "budget"):
                values[field] = request.form.get(field, "")
        return render_template("profile.html", p=values, errors=errors, languages=list(pm.INT_LANGUAGES),
                               levels=pm.LEVELS, countries=list(pm.INT_COUNTRIES), choices=pm.INT_OPTIONS,
                               fields=list(pm.INT_FIELDS)), 400 if errors else 200

    @app.get("/api/profile")
    @requires_user
    def api_profile():
        return jsonify(profile=saved_profile() or None)


# Точка подключения Юлии: рекомендации
def install_matching(app):
    service = module("university-matching", "service")
    schema = module("university-matching", "profile_schema")
    catalog = ROOT / "modules" / "university-matching" / "catalog.json"
    service.init_db(app.config["DB_PATH"], catalog)
    app.config["CONNECTED"].add("matching")

    def profile_for_user():
        if "profile" not in app.config["CONNECTED"]:
            return None
        pm = module("applicant-profile", "app")
        return pm.profile(db_path=app.config["DB_PATH"], user_id=session["user_id"]) or None

    def valid_history(profile):
        last = service.get_last(app.config["DB_PATH"], user_id=session["user_id"])
        return last if last and last["profile"] == schema.validate_profile(profile, full=False) else None

    def run_match(profile):
        return service.match_and_save(app.config["DB_PATH"], profile)

    def error_data(exc):
        if isinstance(exc, schema.ValidationError):
            return "Проверь параметры анкеты", 400
        if isinstance(exc, service.MatchingTimeout):
            return str(exc), 504
        return str(exc), 503

    @app.route("/matching", methods=["GET", "POST"])
    @requires_user
    def matching_page():
        profile = profile_for_user()
        if not profile:
            flash("Сначала сохрани анкету", "error")
            return redirect("/profile" if "profile" in app.config["CONNECTED"] else "/")
        try:
            result = run_match(profile) if request.method == "POST" else valid_history(profile)
        except (schema.ValidationError, service.CatalogError, service.MatchingTimeout) as exc:
            message, status = error_data(exc)
            return render_template("matching.html", p=profile, result=None, error=message,
                                   schema=schema), status
        return render_template("matching.html", p=profile, result=result, schema=schema)

    @app.post("/api/match")
    @requires_user
    def api_match():
        profile = profile_for_user()
        if not profile:
            return jsonify(message="Сначала сохрани анкету"), 409
        try:
            return jsonify(run_match(profile))
        except (schema.ValidationError, service.CatalogError, service.MatchingTimeout) as exc:
            message, status = error_data(exc)
            return jsonify(message=message), status

    @app.get("/api/match/last")
    @requires_user
    def api_match_last():
        profile = profile_for_user()
        if not profile:
            return jsonify(result=None)
        try:
            return jsonify(result=valid_history(profile))
        except schema.ValidationError:
            return jsonify(result=None), 400


def create_app(db_path=None, *, testing=False):
    base = Path(__file__).resolve().parent
    instance = base / "instance"
    database = Path(db_path) if db_path else instance / "smartadmission.sqlite3"
    database.parent.mkdir(parents=True, exist_ok=True)
    app = Flask(__name__)
    app.config.update(
        TESTING=testing, DB_PATH=str(database),
        SECRET_KEY=secrets.token_hex(32) if testing else local_secret(database.parent),
        MAX_CONTENT_LENGTH=64*1024, TRUSTED_HOSTS=["127.0.0.1", "localhost"],
        SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax",
        CONNECTED=set(),
    )
    app.json.ensure_ascii = False

    @app.context_processor
    def layout_context():
        return dict(page_title=PAGE_TITLE, connected=app.config["CONNECTED"],
                    account=session.get("name"), user_id=session.get("user_id"))

    @app.before_request
    def local_requests():
        if request.method == "POST":
            origin = request.headers.get("Origin")
            if origin and origin.rstrip("/") != request.host_url.rstrip("/"):
                return jsonify(message="Внешние запросы запрещены"), 403

    @app.after_request
    def no_cache(response):
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.errorhandler(sqlite3.Error)
    def db_error(exc):
        app.logger.error("SQLite temporarily unavailable", exc_info=exc)
        if request.path.startswith("/api/"):
            return jsonify(message="База временно недоступна"), 503
        return render_template("error.html", message="База временно недоступна"), 503

    @app.errorhandler(BadRequest)
    def bad_request(exc):
        return jsonify(message="Некорректный запрос"), 400

    @app.get("/")
    def home():
        return render_template("home.html")

    @app.get("/api/health")
    def health():
        return jsonify(status="ok", modules=sorted(app.config["CONNECTED"]))

    install_registration(app)
    install_profile(app)
    install_matching(app)
    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=int(os.environ.get("PORT", "5000")), debug=False)
