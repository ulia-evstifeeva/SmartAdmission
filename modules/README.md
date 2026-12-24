# Модули

[Главная](../README.md)

Планируемые компоненты: учётные записи, анкета, каталог, подбор, сравнение, избранное, экспорт PDF, администрирование. На этапе ПЗ № 4 реализация не была начата. [Требования](../docs/README.md).

## Реализованные компоненты (ПЗ № 5–6)

| Участник | Модуль | Требования | Контракт и запуск |
|---|---|---|---|
| Нагина Ирина | user-registration | ФТ-01 / UC-01 | [README](user-registration/README.md), [контракт](user-registration/CONTRACT.md) |
| Чернов Дмитрий | applicant-profile | ФТ-03 / UC-02 | [README](applicant-profile/README.md), [контракт](applicant-profile/CONTRACT.md) |
| Евстифеева Юлия | university-matching | ФТ-05 / UC-03 | [README](university-matching/README.md), [контракт](university-matching/CONTRACT.md) |

Каждый автономный модуль сохранён. В ПЗ № 6 существующие функции вызываются из projects/src/app.py; общая SQLite используется через согласованный путь к базе. [Единый запуск](../projects/README.md), [описание взаимодействия](../projects/docs/INTEGRATION.md).
