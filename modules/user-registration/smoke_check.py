import urllib.request
import urllib.parse

BASE = "http://127.0.0.1:5001"


def check_form():
    with urllib.request.urlopen(BASE + "/") as resp:
        body = resp.read().decode("utf-8")
        assert resp.status == 200
        assert "SmartAdmission" in body
        print("OK: форма регистрации доступна")


def check_register():
    data = urllib.parse.urlencode({
        "name": "Тест",
        "email": "smoke@example.com",
        "password": "StrongPass1!",
    }).encode()
    req = urllib.request.Request(BASE + "/", data=data, method="POST")
    with urllib.request.urlopen(req) as resp:
        body = resp.read().decode("utf-8")
        assert "Регистрация успешна" in body
        print("OK: регистрация прошла успешно")


if __name__ == "__main__":
    check_form()
    check_register()
    print("SMOKE CHECK PASSED")
