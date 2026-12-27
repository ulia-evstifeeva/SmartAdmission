"""TC-E2E-01, шаги 1–6 — интеграционный тест, без автоматизации браузера."""
import json
import sqlite3
from contextlib import closing

import pytest


@pytest.mark.integration
def test_registration_profile_matching_flow(
    client, db_path, registration_data, profile_form, expected_profile
):
    # 1. Реальная регистрация через общий Flask-контроллер.
    response = client.post("/registration", data=registration_data)
    assert response.status_code == 302
    assert response.headers["Location"] == "/profile"
    assert client.get("/profile").status_code == 200

    # 2–3. Сохранить анкету и прочитать её через другой запрос.
    response = client.post("/profile", data=profile_form)
    assert response.status_code == 302
    assert response.headers["Location"] == "/matching"
    response = client.get("/api/profile")
    assert response.status_code == 200
    assert response.get_json()["profile"] == expected_profile

    # 4. Подбор читает профиль из SQLite; расчёт выполняет реальный модуль.
    response = client.post("/api/match")
    assert response.status_code == 200
    result = response.get_json()
    assert result["profile"]["user_id"] == 1
    assert result["profile"]["exam_score"] == 95
    assert result["profile"]["budget_eur"] == 25000
    recommendations = result["recommendations"]
    assert {item["id"] for item in recommendations} == {6, 18, 30, 42, 54}
    assert len(recommendations) == 5
    assert all(item["reasons"] for item in recommendations)
    keys = [(-item["match"], item["annual_cost_eur"]) for item in recommendations]
    assert keys == sorted(keys)

    # 5. Выдача сохранена и читается из БД по ID зарегистрированного аккаунта.
    response = client.get("/api/match/last")
    assert response.status_code == 200
    assert response.get_json()["result"] == result
    with closing(sqlite3.connect(db_path)) as db:
        accounts = db.execute("SELECT id, email FROM users").fetchall()
        profile_row = db.execute("SELECT id, data FROM profile").fetchone()
        match_row = db.execute("SELECT user_id, result FROM matches").fetchone()
    assert accounts == [(1, registration_data["email"])]
    assert profile_row[0] == match_row[0] == accounts[0][0]
    assert json.loads(profile_row[1]) == expected_profile
    assert json.loads(match_row[1]) == result

    # 6. После выхода прежние данные недоступны через общий контроллер.
    assert client.post("/logout").status_code == 302
    assert client.get("/api/profile").status_code == 401
    assert client.get("/api/match/last").status_code == 401
    assert client.get("/profile").headers["Location"] == "/registration"
