import tempfile
import unittest
from pathlib import Path
from app import app

SAMPLE = dict(citizenship="Россия", city="Москва", birth_date="2005-04-15",
              education="Бакалавриат", field="Информатика", score="85",
              lang_0="B2", lang_4="Носитель", budget="12000",
              countries=["Германия", "Италия"], climate="Умеренный", city_size="Крупный")


class ProfileTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        app.config.update(TESTING=True, DATABASE=Path(tmp.name) / "test.sqlite")
        self.client = app.test_client()

    def post(self, **changes):
        return self.client.post("/api/profile", data=SAMPLE | changes, headers={"X-Profile": "form"})

    def test_empty(self):
        self.assertEqual(self.client.get("/api/profile/form").status_code, 200)
        self.assertEqual(self.client.get("/api/profile/export").status_code, 404)

    def test_export(self):
        self.assertEqual(self.post().status_code, 200)
        data = self.client.get("/api/profile/export").json
        self.assertEqual(data, dict(education="Бакалавриат", field="Информатика", score=85,
                         languages={"Английский": "B2", "Русский": "Носитель"}, budget=12000,
                         currency="EUR", countries=SAMPLE["countries"], climate="Умеренный", city_size="Крупный"))

    def test_invalid_preserves_profile(self):
        self.post()
        for key, value in [("city","  "), ("birth_date","2099-01-01"), ("score","-1"),
                           ("score","101"), ("score","abc"), ("lang_0","D1"), ("budget",""),
                           ("budget","0"), ("budget","-100"), ("countries",[]), ("climate","???")]:
            with self.subTest(key=key, value=value):
                response = self.post(**{key:value})
                self.assertEqual(response.status_code, 400)
                self.assertIn(key, response.json["errors"])
                self.assertEqual(self.client.get("/api/profile/export").json["budget"], 12000)
        self.assertEqual(self.post(lang_0="", lang_4="").status_code, 400)

    def test_limits_and_edit(self):
        for score, budget in [(0,1), (100,999999999)]:
            self.assertEqual(self.post(score=str(score), budget=str(budget)).status_code, 200)
            result = self.client.get("/api/profile/export").json
            self.assertEqual((score,budget), (result["score"],result["budget"]))


if __name__ == "__main__":
    unittest.main()
