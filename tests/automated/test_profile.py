"""ФТ-03 / UC-02 — автоматизация программной части TC-PRO-01–03."""
import pytest

from projects.src.app import module

profile_service = module("applicant-profile", "app")


@pytest.mark.smoke
def test_profile_save_and_read(db_path, profile_form, expected_profile):
    """TC-PRO-01: корректная анкета преобразуется и читается из SQLite."""
    # Arrange: отдельная БД и P-BASE.
    # Act
    values, errors = profile_service.validate(profile_form, integrated=True)
    assert errors == {}
    actual = profile_service.canonical_profile(values, user_id=1)
    profile_service.profile(actual, db_path=db_path, user_id=1)

    # Assert: проверяем точное ожидаемое содержимое и независимое чтение.
    assert actual == expected_profile
    assert profile_service.profile(db_path=db_path, user_id=1) == expected_profile


def test_profile_empty_city_preserves_saved_data(
    client, registration_data, profile_form, expected_profile
):
    """TC-PRO-02: реальный POST отказал, ранее сохранённая запись не изменилась."""
    response = client.post("/registration", data=registration_data)
    assert response.status_code == 302
    assert client.post("/profile", data=profile_form).status_code == 302
    before = client.get("/api/profile")
    assert before.status_code == 200
    assert before.get_json()["profile"] == expected_profile

    invalid = profile_form.copy()
    invalid["city"] = ""
    response = client.post("/profile", data=invalid)

    assert response.status_code == 400
    assert "Введите название до 80 символов" in response.get_data(as_text=True)
    after = client.get("/api/profile")
    assert after.status_code == 200
    assert after.get_json()["profile"] == expected_profile


@pytest.mark.parametrize(
    "score, accepted",
    [
        pytest.param("-1", False, id="TC-PRO-03-A"),
        pytest.param("0", True, id="TC-PRO-03-B"),
        pytest.param("1", True, id="TC-PRO-03-C"),
        pytest.param("99", True, id="TC-PRO-03-D"),
        pytest.param("100", True, id="TC-PRO-03-E"),
        pytest.param("101", False, id="TC-PRO-03-F"),
    ],
)
def test_profile_score_bounds(profile_form, score, accepted):
    """Границы валидации баллов TC-PRO-03-A–F (модульная часть)."""
    profile_form["score"] = score

    values, errors = profile_service.validate(profile_form, integrated=True)

    if accepted:
        assert errors == {}
        assert profile_service.canonical_profile(values, user_id=1)["exam_score"] == int(score)
    else:
        assert set(errors) == {"score"}
