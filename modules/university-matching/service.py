"""ФТ-05 / UC-03 — подбор по демонстрационному каталогу."""
import json
import sqlite3
from contextlib import closing
import hashlib
import time
from datetime import datetime, timezone
from pathlib import Path
if __package__:
    from .profile_schema import validate_profile, LEVELS, COUNTRIES, FIELDS, EDUCATION
else:
    from profile_schema import validate_profile, LEVELS, COUNTRIES, FIELDS, EDUCATION

class CatalogError(RuntimeError):
    pass

class MatchingTimeout(RuntimeError):
    pass

def init_db(path, catalog_path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS catalog (id INTEGER PRIMARY KEY, payload TEXT NOT NULL)")
        db.execute("CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY)")
        db.execute("CREATE TABLE IF NOT EXISTS matches (user_id INTEGER PRIMARY KEY, fingerprint TEXT NOT NULL, result TEXT NOT NULL, updated_at TEXT NOT NULL)")
        if not db.execute("SELECT 1 FROM settings WHERE key='seeded'").fetchone():
            catalog = json.loads(Path(catalog_path).read_text(encoding="utf-8"))
            db.executemany("INSERT INTO catalog VALUES (?,?)", [(item["id"], json.dumps(item, ensure_ascii=False)) for item in catalog])
            db.execute("INSERT INTO settings VALUES ('seeded')")

def load_catalog(path):
    try:
        with closing(sqlite3.connect(path, timeout=1)) as db, db:
            return [json.loads(row[0]) for row in db.execute("SELECT payload FROM catalog ORDER BY id")]
    except (sqlite3.Error, ValueError) as exc:
        raise CatalogError("Сервис временно недоступен. Попробуйте позже.") from exc

def fingerprint(profile):
    return hashlib.sha256(json.dumps(profile, sort_keys=True, ensure_ascii=False).encode()).hexdigest()

def rank_universities(profile, catalog, *, limit_seconds=5, started=None):
    start = time.monotonic() if started is None else started
    if not catalog:
        raise CatalogError("Сервис временно недоступен: каталог пуст.")
    levels = {x["language"]: LEVELS.index(x["level"]) for x in profile["languages"]}
    result = []
    selected_countries = set(profile["preferred_countries"])
    for university in catalog:
        if time.monotonic() - start >= limit_seconds:
            raise MatchingTimeout("Подбор занимает больше времени, чем ожидалось. Повторите попытку.")
        if selected_countries and university["country"] not in selected_countries:
            continue
        required = LEVELS.index(university["min_language_level"])
        actual = levels.get(university["language"], -1)
        if (university["field"] != profile["field"] or profile["education_level"] not in university["entry_levels"]
            or profile["exam_score"] < university["min_score"] or profile["budget_eur"] < university["annual_cost_eur"] or actual < required):
            continue
        academic = 25 + 10 * min(1, (profile["exam_score"] - university["min_score"]) / max(1, 100-university["min_score"]))
        budget = 15 + 10 * min(1, (profile["budget_eur"] - university["annual_cost_eur"]) / profile["budget_eur"])
        language = 15 + 5 * min(1, (actual-required) / max(1, 6-required))
        country = 10  # Только программы, прошедшие фильтр страны
        climate = 5 if profile["climate"] in ("any", university["climate"]) else 0
        city = 5 if profile["city_size"] in ("any", university["city_size"]) else 0
        score = round(academic + budget + language + country + climate + city)
        reasons = [
            f"Балл {profile['exam_score']:g} ≥ {university['min_score']}",
            f"Годовой расход {university['annual_cost_eur']:,} EUR укладывается в бюджет".replace(",", " "),
            f"Языковой уровень соответствует минимуму {university['min_language_level']}",
            "Страна входит в выбранный список" if selected_countries else "Без ограничений по стране",
        ]
        result.append({**university, "match": score, "reasons": reasons, "breakdown": {
            "academic": round(academic, 2), "budget": round(budget, 2), "language": round(language, 2),
            "country": country, "climate": climate, "city": city}})
    return sorted(result, key=lambda item: (-item["match"], item["annual_cost_eur"], item["id"]))

def match_and_save(path, raw):
    start = time.monotonic()
    profile = validate_profile(raw, full=False)
    matches = rank_universities(profile, load_catalog(path), started=start)
    result = {"profile": profile, "recommendations": matches, "catalog_type": "synthetic",
              "updated_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    with closing(sqlite3.connect(path, timeout=1)) as db, db:
        db.execute("INSERT INTO matches VALUES (?,?,?,?) ON CONFLICT(user_id) DO UPDATE SET fingerprint=excluded.fingerprint,result=excluded.result,updated_at=excluded.updated_at",
                   (profile["user_id"], fingerprint(profile), json.dumps(result, ensure_ascii=False), result["updated_at"]))
    return result

def get_last(path, user_id=1):
    with closing(sqlite3.connect(path)) as db, db:
        row = db.execute("SELECT result FROM matches WHERE user_id=?", (user_id,)).fetchone()
    if not row:
        return None
    result = json.loads(row[0])
    # Старые записи также подчиняются новому строгому фильтру.
    selected_countries = set(result["profile"]["preferred_countries"])
    if selected_countries:
        result["recommendations"] = [
            item for item in result["recommendations"] if item["country"] in selected_countries
        ]
    for item in result["recommendations"]:
        item["reasons"] = [
            ("Страна входит в выбранный список" if selected_countries else "Без ограничений по стране")
            if reason == "Предпочтительная страна" else reason
            for reason in item["reasons"]
        ]
    return result
