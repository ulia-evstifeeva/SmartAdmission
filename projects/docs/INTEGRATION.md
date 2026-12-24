# Интеграция SmartAdmission — ПЗ № 6

[Единое приложение](../README.md) · [Общий отчёт](../../docs/README.md)

## Компоненты и контракты

| Компонент | ФТ / UC / SD | Вызов из общего контроллера |
|---|---|---|
| Регистрация | ФТ-01 / UC-01 / SD-01 | register_user(name, email, password, db_path=...) |
| Анкета | ФТ-03 / UC-02 / SD-02 | validate(form, integrated=True), canonical_profile(data, user_id), profile(..., db_path, user_id) |
| Подбор | ФТ-05 / UC-03 / SD-03 | match_and_save(db_path, canonical_profile), get_last(db_path, user_id) |

Общий контроллер импортирует существующие модули через importlib без копирования алгоритмов. SQLite: users, profile, catalog, settings, matches. user_id поступает из сессии; ID и данные анкеты не принимаются из браузерного JSON при расчёте подбора. Пароли хешируются с солью. Локальный ключ сессии и база не публикуются в Git. Автономные интерфейсы описаны в контрактах каждого модуля.

## Сквозной сценарий

```mermaid
sequenceDiagram
 participant U as Абитуриент
 participant A as Общий Flask-контроллер
 participant R as Регистрация
 participant P as Анкета
 participant M as Подбор
 participant D as SQLite
 U->>A: POST /registration
 A->>R: register_user
 R->>D: INSERT users
 R-->>A: user_id
 A-->>U: Сессия, переход /profile
 U->>A: POST /profile
 A->>P: validate + canonical_profile
 P->>D: Запись по user_id
 A-->>U: Переход /matching
 U->>A: POST /matching
 A->>P: Чтение анкеты по user_id
 A->>M: match_and_save
 M->>D: Каталог и результат
 M-->>A: Отсортированные рекомендации
 A-->>U: Карточки, рейтинг и обоснование
```

## Канонический формат анкеты v1

```json
{
  "schema_version": 1,
  "user_id": 1,
  "citizenship": "Россия",
  "city": "Москва",
  "birth_date": "2000-01-01",
  "education_level": "master",
  "field": "business",
  "exam_score": 95,
  "budget_eur": 25000,
  "languages": [{"language": "en", "level": "C1"}],
  "preferred_countries": ["DE", "NL", "FI", "PL", "CZ"],
  "climate": "any",
  "city_size": "any"
}
```

education_level: secondary, bachelor, master. field: it, business, engineering, humanities. Баллы 0–100, бюджет 1–1 000 000 EUR в год, уровень языка A1–C2 или native. Коды языков en, de, nl, fi, pl, cs. Страны DE/NL/FI/PL/CZ; пустой список — все страны. Климат any/mild/cool, размер города any/small/large. При сохранении данные проходят серверную валидацию и хранятся по ID. В алгоритм не передаются персональные поля после нормализации.

## Маршруты общего приложения

| Метод и путь | Результат и ошибки |
|---|---|
| GET / | Главная страница |
| GET /api/health | 200, status: ok и список модулей |
| GET, POST /registration | Форма/создание сессии; 400 при ошибке, 409 при дубликате |
| POST /logout | Очистка сессии, переход на главную |
| GET, POST /profile | Форма/запись по user_id; 400 при ошибке; переход к подбору при успехе |
| GET /api/profile | JSON profile или null, 401 без сессии |
| GET, POST /matching | Просмотр актуального результата/расчёт; переход к заполнению анкеты при её отсутствии |
| POST /api/match | JSON profile, recommendations, catalog_type, updated_at; 401 без сессии, 409 без анкеты, 400 неверные данные, 503 каталог, 504 таймаут |
| GET /api/match/last | JSON result либо null при отсутствии актуального расчёта; 401 без сессии |

Пустой список рекомендаций — штатный HTTP 200. Результаты из предыдущей анкеты скрываются, если параметры нормализованного профиля изменены. Отличия от первоначальных UML: расчёт выполняется POST, пустая выдача не считается HTTP-ошибкой; email подтверждается демонстрационно, без SMTP. Первоначальные диаграммы ПЗ № 3 остаются неизменными.

## Алгоритм подбора

Из каталога исключаются программы, не соответствующие выбранной стране, направлению, уровню образования, минимальному баллу, годовому бюджету и языковому уровню. Затем рассчитывается рейтинг соответствия с учётом академических показателей, бюджета, языка, страны, климата и размера города. Сортировка: рейтинг по убыванию, стоимость по возрастанию, ID. История хранится по user_id. Максимальное время расчёта — 5 секунд. Каталог условный, не содержит действующих условий поступления.

Версия разработки: [integration/pz6](https://github.com/ulia-evstifeeva/SmartAdmission/tree/integration/pz6), проверенный промежуточный коммит [5d8e636](https://github.com/ulia-evstifeeva/SmartAdmission/commit/5d8e636bc2de274899311243e275b50ca0902084).

Итоговая версия общего приложения в main — [d29e547](https://github.com/ulia-evstifeeva/SmartAdmission/commit/d29e5476672c14fc0ec4d7c57b0440f19573e6f8); интеграционная ветка принята через [PR № 9](https://github.com/ulia-evstifeeva/SmartAdmission/pull/9). Заключительная проверка запуска тимлидом выполнена успешно.
