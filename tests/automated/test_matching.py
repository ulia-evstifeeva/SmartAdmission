"""ФТ-05 / UC-03, ФТ-06 частично — TC-MAT-02/03/05."""
import json
from pathlib import Path

import pytest

from projects.src.app import module

matching = module("university-matching", "service")
CATALOG = Path(__file__).resolve().parents[2] / "modules" / "university-matching" / "catalog.json"


@pytest.fixture
def catalog():
    return json.loads(CATALOG.read_text(encoding="utf-8"))


@pytest.mark.smoke
def test_matching_five_recommendations(expected_profile, catalog):
    """TC-MAT-02: пять известных программ, порядок и объяснения."""
    recommendations = matching.rank_universities(expected_profile, catalog)

    assert len(recommendations) == 5
    assert {item["id"] for item in recommendations} == {6, 18, 30, 42, 54}
    keys = [(-item["match"], item["annual_cost_eur"]) for item in recommendations]
    assert keys == sorted(keys)
    assert all(item["reasons"] and item["annual_cost_eur"] <= 25000 for item in recommendations)


@pytest.mark.parametrize(
    "changes",
    [
        pytest.param({"budget_eur": 1}, id="TC-MAT-03-A"),
        pytest.param({"languages": [{"language": "en", "level": "B1"}]}, id="TC-MAT-03-B"),
    ],
)
def test_matching_no_recommendations(expected_profile, catalog, changes):
    """TC-MAT-03: недостаточный бюджет или уровень языка дают пустой список."""
    profile = expected_profile | changes

    assert matching.rank_universities(profile, catalog) == []


@pytest.mark.parametrize(
    "budget, expected_ids",
    [
        pytest.param(12849, [], id="TC-MAT-05-A"),
        pytest.param(12850, [18], id="TC-MAT-05-B"),
        pytest.param(12851, [6], id="TC-MAT-05-C"),
    ],
)
def test_matching_budget_boundary(expected_profile, catalog, budget, expected_ids):
    """TC-MAT-05: фильтр Германии и ценовой порог учебной программы «Рейн»."""
    profile = expected_profile | {"preferred_countries": ["DE"], "budget_eur": budget}

    recommendations = matching.rank_universities(profile, catalog)

    assert [item["id"] for item in recommendations] == expected_ids
    assert all(item["country"] == "DE" and item["annual_cost_eur"] == 12850
               for item in recommendations)
