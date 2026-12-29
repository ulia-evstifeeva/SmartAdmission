# Тестирование

[Главная](../README.md)

На этапе проектирования автоматические тесты планировались; реализованный набор описан в разделе ПЗ № 8 ниже. 
План проверок: регистрация с дубликатом email, валидация анкеты, пустой результат подбора, ограничение сравнения до пяти вузов, права доступа и время подбора до 5 секунд для 100 вузов. Сейчас это план, не результаты тестирования.


## ПЗ № 7 — ручное тестирование

Дата фиксации базовой версии: 24.12.2026.

Базовая версия: [`2612d79b8a080c871aa938003a7f58901921f991`](https://github.com/ulia-evstifeeva/SmartAdmission/commit/2612d79b8a080c871aa938003a7f58901921f991) (main после ПЗ № 6). Планом предусмотрены ручные проверки на отдельной SQLite с вымышленными данными. В исходных журналах Юлия и Ирина указали ручные прогоны, Дмитрий — автоматизированный прогон сценариев регистрации через Playwright. Код приложения в рамках ПЗ № 7 не изменялся; окружение и фактические даты указаны в журналах.

| Ответственный | Чужой модуль | Тест-кейсы | Журнал |
|---|---|---|---|
| Дмитрий Чернов | Регистрация (Ирина) | [REG](manual/test-cases/chernov.md) | [Прогон 01](manual/test-results/chernov-run-01.md) |
| Юлия Евстифеева | Анкета (Дмитрий) | [PRO](manual/test-cases/evstifeeva.md) | [Прогон 01](manual/test-results/evstifeeva-run-01.md) |
| Ирина Нагина | Подбор (Юлия) | [MAT](manual/test-cases/nagina.md) | [Прогон 01](manual/test-results/nagina-run-01.md) |
| Юлия Евстифеева | Командный сквозной сценарий | [E2E](manual/test-cases/e2e.md) | [Прогон 01](manual/test-results/e2e-run-01.md) |

[Карта покрытия ФТ и UC](manual/coverage.md). Данные и очистка включены в тест-кейсы. Ожидания определяются и взаимно проверяются до запуска, замечания и согласование фиксируются в PR. Начальные записи Not Run — план, не результат. Дефекты при наличии регистрируются в Issues; повторные прогоны — отдельные журналы. Материалы разных версий не смешиваются. Итоги и ссылки после выполнения включаются в накопительные отчёты.

Итоги: [сводка исходных прогонов](manual/summary.md), [кандидаты на автоматизацию](manual/automation-candidates.md). Спроектировано 34 варианта; 22 ручных Passed по журналам, 12 вариантов регистрации выполнены автоматически (Passed), но имеют Not Run в ручной сводке. Отдельной исправленной версии нет. Согласование и ограничения отражены в [общем отчёте](../docs/README.md).

## ПЗ № 8 — автоматизированное тестирование и CI

Ранее описанный план проверок относится к подготовке проекта. Автоматизированный набор выбран из [кандидатов ПЗ № 7](manual/automation-candidates.md); ручные протоколы сохранены.

### Структура

- [conftest.py](automated/conftest.py) — фикстуры отдельной SQLite, приложения, клиента и P-BASE.
- [test_profile.py](automated/test_profile.py) — 8 случаев TC-PRO-01/02/03-A–F.
- [test_registration.py](automated/test_registration.py) — 8 случаев TC-REG-01/05/06-A–F.
- [test_matching.py](automated/test_matching.py) — 6 случаев TC-MAT-02/03-A–B/05-A–C.
- [test_integration.py](automated/test_integration.py) — TC-E2E-01, шаги 1–6, 1 случай.
- [pytest.ini](../pytest.ini) — testpaths, строгие маркеры smoke и integration.
- [requirements-dev.txt](../requirements-dev.txt) — зависимости приложения и pytest 9.0.2.

### Запуск из корня репозитория

Python 3.13 (проверенная среда — Python 3.13.15). Windows PowerShell:

```powershell
py -3.13 -m venv .venv
$py = '.\.venv\Scripts\python.exe'
& $py -m pip install -r requirements-dev.txt
& $py -m pytest -q
& $py -m pytest -m smoke -q
& $py -m pytest -m "not smoke" -q
& $py -m pytest -m integration -q
```

Linux/macOS:

```bash
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q
.venv/bin/python -m pytest -m smoke -q
.venv/bin/python -m pytest -m "not smoke" -q
.venv/bin/python -m pytest -m integration -q
```

Ожидаемое число выбранных случаев: 23 / 3 / 20 / 1 соответственно. Фактические результаты локальных и удалённых запусков — [отчёт ПЗ № 8](../docs/README.md), [снимки](../docs/img/pz8/README.md). Deselected — не ошибки. Тесты не требуют ручного запуска Flask; используется Flask test client, отдельная tmp_path SQLite и зафиксированный каталог учебных программ. Внешние сервисы и рабочая база не используются.

Workflow: [features.yml](../.github/workflows/features.yml) при push в feature/**; [pr.yml](../.github/workflows/pr.yml) для PR в main; [smoke.yml](../.github/workflows/smoke.yml) после push в main. Обязательный status check — PR quality / quality. Сведения о демонстрации падения и восстановления — в общем отчёте.

Не все ручные TC автоматизированы; браузерная проверка и реальные внешние сервисы не входят в набор.

## ПЗ № 9 — проверка в Docker

Из корня репозитория:

```powershell
docker build -f docker/Dockerfile.test -t smartadmission:test .
docker run --rm smartadmission:test
$LASTEXITCODE
```

| Прогон | Результат | Код |
|---|---|---|
| Базовый локальный, ПЗ № 8 | 23 passed; 2,41 с | 0 |
| Docker, штатный | 23 passed; 1,04 с | 0 |
| Docker, намеренный отказ TC-MAT-05-B | 1 failed, 22 passed; 0,94 с | 1 |
| Docker, после восстановления | 23 passed; 0,89 с | 0 |
| Итоговый локальный | 23 passed; 1,75 с | 0 |

Автотесты ПЗ № 8 не изменены в итоговом main. Обязательные проверки PR: quality и verify-image; publish не запускается в PR, на main зависит от успеха verify-image. [Демонстрация отказа и восстановления](https://github.com/ulia-evstifeeva/SmartAdmission/pull/22); [проверенный образ и публикация](https://github.com/ulia-evstifeeva/SmartAdmission/actions/runs/52205060299); [снимки](../docs/img/pz9/README.md).
