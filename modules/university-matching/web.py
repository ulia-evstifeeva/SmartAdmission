"""Flask-адаптер: локальный запуск, JSON API."""
import os
from pathlib import Path
from flask import Flask, jsonify, request, send_from_directory
from werkzeug.exceptions import BadRequest
import sqlite3

def make_app(name, db_path=None):
    base = Path(__file__).resolve().parent
    app = Flask(name, static_folder=str(base / "static"), static_url_path="/static")
    app.config.update(MAX_CONTENT_LENGTH=64*1024, DB_PATH=str(db_path or base / "instance" / "demo.sqlite3"))
    @app.get("/")
    def index():
        return send_from_directory(base / "templates", "index.html")
    @app.before_request
    def validate_request():
        if request.path.startswith("/api/") and request.method == "POST":
            if not request.is_json:
                return jsonify(message="Ожидается JSON."), 415
            origin = request.headers.get("Origin")
            if origin and origin.rstrip("/") != request.host_url.rstrip("/"):
                return jsonify(message="Внешние запросы запрещены в локальном режиме."), 403
    @app.errorhandler(BadRequest)
    def malformed(exc):
        return jsonify(message="Некорректный JSON."), 400
    @app.errorhandler(413)
    def too_large(exc):
        return jsonify(message="Слишком большой запрос (до 64 КБ)."), 413
    @app.errorhandler(sqlite3.Error)
    def unavailable(exc):
        app.logger.error("Local database unavailable", exc_info=exc)
        return jsonify(message="Локальная база временно недоступна."), 503
    return app

def run_local(app, default_port):
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", default_port)), debug=False)
