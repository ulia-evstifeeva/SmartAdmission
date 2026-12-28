# SmartAdmission

> Твой путь к международному образованию

**Программная инженерия · ДЭ 25-24 · ПЗ № 9 — контейнеризация и автоматизированная доставка**

SmartAdmission — веб-приложение для персонализированного подбора зарубежных вузов с учётом бюджета, языка, баллов и предпочтений.

## Целевые возможности (проектирование ПЗ № 1–4)

- Пошаговая анкета и рейтинг совпадения
- Каталог пяти стран, фильтрация и сравнение до пяти вузов
- Избранное и экспорт PDF

## Навигация

- [Документация](docs/README.md)
- [Исходные задания](source-material/README.md)
- [Программная часть](projects/README.md)
- [Модули](modules/README.md)
- [Тестирование](tests/README.md)
- [Команда](teams/README.md)
- [Правила командной работы](CONTRIBUTING.md)

На этапе проектирования реализация не была начата. Рейтинг совпадения не является статистически подтверждённой вероятностью поступления.

## Реализованные возможности (ПЗ № 5–6)

В ПЗ № 5 подготовлены три самостоятельных модуля. В ПЗ № 6 объединены регистрация абитуриента, анкета и персонализированный подбор вузов через общий контроллер Flask и локальную SQLite. Рекомендации рассчитываются по 60 вымышленным программам пяти стран. Сохранены автономные запуски компонентов и материалы предыдущих работ. Сравнение вузов, избранное, экспорт PDF, реальная почта и повторный вход остаются целевыми возможностями, не реализованными в текущем прототипе.

- [Накопительный отчёт и индивидуальный вклад](docs/README.md)
- [Единый запуск](projects/README.md)
- [Интерфейсы и сквозной сценарий](projects/docs/INTEGRATION.md)

Промежуточная интеграционная версия: [integration/pz6](https://github.com/ulia-evstifeeva/SmartAdmission/tree/integration/pz6), коммит [5d8e636](https://github.com/ulia-evstifeeva/SmartAdmission/commit/5d8e636bc2de274899311243e275b50ca0902084).

Итоговая версия ПЗ № 6: [main](https://github.com/ulia-evstifeeva/SmartAdmission/tree/main), проверенный коммит [d29e547](https://github.com/ulia-evstifeeva/SmartAdmission/commit/d29e5476672c14fc0ec4d7c57b0440f19573e6f8), объединение через [PR № 9](https://github.com/ulia-evstifeeva/SmartAdmission/pull/9).


## ПЗ № 7 — тест-кейсы и ручное тестирование

На согласованной базовой версии [2612d79](https://github.com/ulia-evstifeeva/SmartAdmission/commit/2612d79b8a080c871aa938003a7f58901921f991) подготовлены 18 индивидуальных тест-кейсов и один сквозной сценарий (34 варианта). По журналам успешно завершены 22 ручных варианта и 12 автоматизированных вариантов регистрации; последние вручную не пройдены. В выполненных проверках дефекты приложения не зарегистрированы. Ограничения, прослеживаемость и результаты:

- [Тестовые документы и журналы](tests/README.md)
- [Карта покрытия ФТ и UC](tests/manual/coverage.md)
- [Сводка результатов](tests/manual/summary.md)
- [Кандидаты на автоматизацию](tests/manual/automation-candidates.md)
- [Накопительный общий отчёт](docs/README.md)

## ПЗ № 8 — автоматизированное тестирование и непрерывная интеграция

Техническая версия: [217ad25](https://github.com/ulia-evstifeeva/SmartAdmission/commit/217ad25e068bec4684df7de4554a5a0b3de3a246). Реализованы 23 случая pytest (3 smoke, 20 остальных, включая 1 интеграционный). В локальном полном прогоне и PR quality — 23 Passed; три режима GitHub Actions подтверждены реальными запусками. Демонстрация блокировки и восстановления CI — [PR № 19](https://github.com/ulia-evstifeeva/SmartAdmission/pull/19).

- [Тесты: запуск, структура и связь с TC](tests/README.md)
- [Накопительный общий отчёт](docs/README.md)
- [Индивидуальный отчёт Евстифеевой Ю. С.](docs/md/evstifeeva.md)
- [Материалы ПЗ № 8](source-material/ПИ.ПЗ8.docx)

## ПЗ № 9 — контейнеризация и автоматизированная доставка

Техническая версия: [6b3500b](https://github.com/ulia-evstifeeva/SmartAdmission/commit/6b3500b40405502fcc202949699dbed5b5fbcde8), [PR № 21](https://github.com/ulia-evstifeeva/SmartAdmission/pull/21). Рабочий и тестовый Docker-образы; Docker Compose с сохранением SQLite, 23 теста в контейнере; обязательные quality и verify-image; контролируемое падение и восстановление [PR № 22](https://github.com/ulia-evstifeeva/SmartAdmission/pull/22). Публикация и получение образа по digest подтверждены [прогоном Docker delivery](https://github.com/ulia-evstifeeva/SmartAdmission/actions/runs/52205060299).

- [Запуск и архитектура доставки](projects/docs/DOCKER_DELIVERY.md)
- [Тестирование в Docker](tests/README.md)
- [Накопительный общий отчёт](docs/README.md)
- [Индивидуальный отчёт Евстифеевой Ю. С.](docs/md/evstifeeva.md)
- [29 снимков фактических проверок](docs/img/pz9/README.md)
- [Материалы ПЗ № 9](source-material/ПИ.ПЗ9.docx)

Проверенный образ: `ghcr.io/ulia-evstifeeva/smartadmission@sha256:2b41c3f0fe7ef3ae6f4f06702909bf6b4a081841226bb58a3d49fac21f848599`. Доставленный образ запущен локально на 127.0.0.1:8001; удалённый deployment не заявляется.
