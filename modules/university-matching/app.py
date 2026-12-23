from pathlib import Path
from flask import jsonify, request
from web import make_app, run_local
from service import init_db, load_catalog, match_and_save, get_last, CatalogError, MatchingTimeout
from profile_schema import ValidationError

def create_app(db_path=None):
    app = make_app(__name__, db_path)
    init_db(app.config["DB_PATH"], Path(__file__).with_name("catalog.json"))
    @app.errorhandler(ValidationError)
    def error(exc):
        return jsonify(message="Для подбора необходимо заполнить корректную анкету.", errors=exc.errors), 400
    @app.errorhandler(CatalogError)
    def catalog_error(exc):
        app.logger.warning("Demo catalog unavailable: %s", exc)
        return jsonify(message=str(exc)), 503
    @app.errorhandler(MatchingTimeout)
    def timeout(exc):
        return jsonify(message=str(exc)), 504
    @app.get("/api/catalog")
    def catalog():
        items = load_catalog(app.config["DB_PATH"])
        if not items:
            raise CatalogError("Сервис временно недоступен: каталог пуст.")
        return jsonify(count=len(items), countries=len({x["country"] for x in items}))
    @app.get("/api/match/last")
    def last():
        return jsonify(result=get_last(app.config["DB_PATH"]))
    @app.post("/api/match")
    def match():
        raw = request.get_json()
        if isinstance(raw, dict):
            raw = {**raw, "user_id": 1}
        return jsonify(match_and_save(app.config["DB_PATH"], raw))
    return app

if __name__ == "__main__":
    run_local(create_app(), 5003)
