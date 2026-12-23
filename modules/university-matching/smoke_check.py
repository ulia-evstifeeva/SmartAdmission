"""Демонстрационная проверка Flask API во временной БД."""
from tempfile import TemporaryDirectory
from pathlib import Path
import json
from app import create_app

with TemporaryDirectory() as temp:
    client=create_app(Path(temp)/"check.sqlite3").test_client()
    sample=json.loads(Path(__file__).with_name("example-profile.json").read_text(encoding="utf-8"))
    assert client.get("/").status_code==200
    assert client.get("/api/catalog").json["countries"]==5
    response=client.post("/api/match",json=sample)
    assert response.status_code==200 and response.json["recommendations"]
    scores=[x["match"] for x in response.json["recommendations"]]
    assert scores==sorted(scores,reverse=True)
    assert client.get("/api/match/last").json["result"]==response.json
    all_results=client.post("/api/match",json={**sample,"preferred_countries":[]}).json["recommendations"]
    available=list(dict.fromkeys(x["country"] for x in all_results))
    assert len(available)>=2
    for chosen in ([available[0]], available[:2], []):
        filtered=client.post("/api/match",json={**sample,"preferred_countries":chosen})
        assert filtered.status_code==200
        expected=[x["id"] for x in all_results if not chosen or x["country"] in chosen]
        assert [x["id"] for x in filtered.json["recommendations"]]==expected
        assert client.get("/api/match/last").json["result"]==filtered.json
    absent=next(c for c in ["DE","NL","FI","PL","CZ"] if c not in available) if len(available)<5 else None
    if absent:
        assert client.post("/api/match",json={**sample,"preferred_countries":[absent]}).json["recommendations"]==[]
    assert client.post("/api/match",json={**sample,"budget_eur":1}).json["recommendations"]==[]
    assert client.post("/api/match",json={}).status_code==400
    print("OK: каталог, подбор, сортировка, строгий фильтр стран, история и отсутствие подходящих вузов.")
