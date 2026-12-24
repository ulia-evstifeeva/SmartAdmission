"""Общий контракт данных v1 (Python 3.12, JSON UTF-8)."""
from datetime import date
import math

COUNTRIES = {"DE": "Германия", "NL": "Нидерланды", "FI": "Финляндия", "PL": "Польша", "CZ": "Чехия"}
FIELDS = {"it": "ИТ и аналитика", "business": "Экономика и управление", "engineering": "Инженерия", "humanities": "Гуманитарные науки"}
EDUCATION = {"secondary": "Среднее образование", "bachelor": "Бакалавриат", "master": "Магистратура"}
LANGUAGES = {"en": "Английский", "de": "Немецкий", "nl": "Нидерландский", "fi": "Финский", "pl": "Польский", "cs": "Чешский"}
LEVELS = ("A1", "A2", "B1", "B2", "C1", "C2", "native")
CLIMATES = {"any": "Без предпочтений", "mild": "Умеренный", "cool": "Прохладный"}
CITY_SIZES = {"any": "Любой", "small": "Небольшой", "large": "Крупный"}

class ValidationError(ValueError):
    def __init__(self, errors):
        self.errors = errors
        super().__init__("Проверьте введённые данные.")

def validate_profile(data, *, full=True):
    """Возвращает нормализованный новый словарь; не изменяет вход."""
    if not isinstance(data, dict):
        raise ValidationError({"profile": "Требуется объект JSON анкеты."})
    errors, result = {}, {"schema_version": 1}
    if data.get("schema_version", 1) != 1:
        errors["schema_version"] = "Поддерживается версия анкеты 1."
    def choice(key, choices):
        if not isinstance(data.get(key), str) or data[key] not in choices:
            errors[key] = "Выберите допустимое значение."
        else:
            result[key] = data[key]
    def number(key, low, high, strict=False):
        try:
            val = data.get(key)
            if isinstance(val, bool):
                raise ValueError()
            val = float(val)
            if not math.isfinite(val) or val < low or val > high or (strict and val == low):
                raise ValueError()
            result[key] = round(val, 2)
            if strict and result[key] <= low:
                raise ValueError()
        except (ValueError, TypeError, OverflowError):
            errors[key] = ("Укажите положительный годовой бюджет (до 1 000 000 EUR)." if strict else f"Допустимый диапазон: {low}–{high}.")
    user_id = data.get("user_id", 1)
    if type(user_id) is not int or not 1 <= user_id <= 2**31 - 1:
        errors["user_id"] = "Ожидается положительный целочисленный ID."
    else:
        result["user_id"] = user_id
    if full:
        for key in ("citizenship", "city"):
            value = data.get(key)
            if not isinstance(value, str) or not 1 <= len(value.strip()) <= 100:
                errors[key] = "Заполните поле (до 100 символов)."
            else:
                result[key] = value.strip()
        try:
            birth = date.fromisoformat(data.get("birth_date", ""))
            if not date(1900, 1, 1) <= birth <= date.today():
                raise ValueError()
            result["birth_date"] = birth.isoformat()
        except (ValueError, TypeError):
            errors["birth_date"] = "Введите действительную дату рождения."
    choice("education_level", EDUCATION)
    choice("field", FIELDS)
    number("exam_score", 0, 100)
    number("budget_eur", 0, 1_000_000, strict=True)
    choice("climate", CLIMATES)
    choice("city_size", CITY_SIZES)
    countries = data.get("preferred_countries")
    if not isinstance(countries, list) or not all(isinstance(c, str) and c in COUNTRIES for c in countries) or len(countries) > 5:
        errors["preferred_countries"] = "Выберите страны из каталога или оставьте список пустым."
    else:
        result["preferred_countries"] = list(dict.fromkeys(countries))
    languages = data.get("languages")
    seen, normalized = set(), []
    if not isinstance(languages, list) or not 1 <= len(languages) <= len(LANGUAGES):
        errors["languages"] = "Укажите хотя бы один язык и уровень A1–C2 или носитель."
    else:
        for item in languages:
            if not isinstance(item, dict):
                errors["languages"] = "Некорректная запись языка."
                break
            lang, level = item.get("language"), item.get("level")
            if not isinstance(lang, str) or lang not in LANGUAGES or lang in seen or level not in LEVELS:
                errors["languages"] = "Выберите уникальные языки и допустимые уровни."
                break
            seen.add(lang)
            normalized.append({"language": lang, "level": level})
        result["languages"] = sorted(normalized, key=lambda x: x["language"])
    if errors:
        raise ValidationError(errors)
    return result
