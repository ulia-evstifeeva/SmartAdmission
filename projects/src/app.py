"""Общая точка входа SmartAdmission — каркас ПЗ № 6."""
import os
import secrets
import sqlite3
import sys
from functools import wraps
from importlib import import_module
from pathlib import Path

from flask import Flask, flash, jsonify, redirect, render_template, request, session, url_for
from werkzeug.exceptions import BadRequest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
PAGE_TITLE = "SmartAdmission — Личный кабинет"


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
            return redirect("/registration")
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
    pass


# Точка подключения Юлии: рекомендации
def install_matching(app):
    pass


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
