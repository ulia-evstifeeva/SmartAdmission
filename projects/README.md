# Программная часть SmartAdmission — ПЗ № 6

## Этап подготовки каркаса

Минимальная общая точка входа: `projects/src/app.py`. Компоненты подключались по отдельным PR из рабочих веток участников. До их принятия была доступна главная страница; остальные страницы не отображались.

Из корня репозитория (Windows PowerShell):

```powershell
python -m venv projects/src/.venv
.\projects\src\.venv\Scripts\python.exe -m pip install -r projects/src/requirements.txt
.\projects\src\.venv\Scripts\python.exe projects/src/app.py
```

Открыть http://127.0.0.1:5000 . Остановить Ctrl+C. Готовность каркаса — главная страница и GET /api/health. После объединения трёх изменений подготовлен единый запуск, описанный ниже.

## Интегрированное приложение

Python 3.12 или 3.13, Flask 3.1.2; SQLite входит в стандартную библиотеку Python. Общая точка входа — `projects/src/app.py`, сохранены `modules/` и автономные способы запуска.

Windows PowerShell (из корня репозитория после установки зависимостей по командам выше):

```powershell
.\projects\src\.venv\Scripts\python.exe projects/src/app.py
```

По умолчанию Flask доступен по адресу `http://127.0.0.1:5000`. Если стандартный порт недоступен, поддерживается автоматический выбор свободного порта:

```powershell
$env:PORT = "0"
.\projects\src\.venv\Scripts\python.exe projects/src/app.py
```

Адрес текущего запуска отображается в консоли Flask. В Linux/macOS используется `python3 -m venv projects/src/.venv`, `projects/src/.venv/bin/python -m pip install -r projects/src/requirements.txt` и `projects/src/.venv/bin/python projects/src/app.py`.

### Состав приложения

- `src/app.py` — общий контроллер и точка входа; регистрация, анкета и подбор.
- `src/templates/`, `src/static/` — единое оформление, навигация и формы.
- `src/requirements.txt` — общая зависимость Flask 3.1.2.
- `src/instance/` — автоматически создаваемая SQLite и локальный ключ сессии; не публикуются в Git.
- `../modules/` — исходные автономные компоненты.
- [docs/INTEGRATION.md](docs/INTEGRATION.md) — контракт и взаимодействие компонентов.

### Демонстрационный сценарий

Регистрация нового демонстрационного аккаунта → сохранение анкеты → подбор вузов по сохранённым данным. Для магистратуры, экономики, 95 баллов, бюджета 25 000 EUR, английского C1 и всех пяти стран контрольный расчёт возвращает 5 программ. При недостаточных баллах или бюджете возвращается пустой результат. Проверка состояния приложения: GET `/api/health`, ожидаемые подключённые модули registration, profile, matching.

Ограничения: подтверждение электронной почты имитируется, повторный вход в существующий аккаунт не реализован; используются условные учебные программы и локальная база. Рейтинг не равен вероятности поступления. Промежуточная проверенная версия — [5d8e636](https://github.com/ulia-evstifeeva/SmartAdmission/commit/5d8e636bc2de274899311243e275b50ca0902084).

Итоговая версия ПЗ № 6 в main — [d29e547](https://github.com/ulia-evstifeeva/SmartAdmission/commit/d29e5476672c14fc0ec4d7c57b0440f19573e6f8) ([PR № 9](https://github.com/ulia-evstifeeva/SmartAdmission/pull/9)). Заключительный запуск тимлидом выполнен успешно.

## Окружение автоматизированного тестирования (ПЗ № 8)

Для проверки интегрированного приложения используется отдельное корневое Python 3.13 окружение. Flask не нужно запускать как внешний процесс: тесты обращаются к приложению через Flask test client.

```powershell
py -3.13 -m venv .venv
$py = '.\.venv\Scripts\python.exe'
& $py -m pip install -r requirements-dev.txt
& $py -m pytest -q
```

При желании запустить приложение в этом же окружении:

```powershell
& $py projects/src/app.py
```

Linux/macOS: `python3.13 -m venv .venv`, `.venv/bin/python -m pip install -r requirements-dev.txt`, `.venv/bin/python -m pytest -q`. Ранее описанный отдельный запуск projects/src также сохранён. Подробности тестовых наборов, изоляции и CI — [tests/README.md](../tests/README.md).

## Контейнерный запуск и доставка (ПЗ № 9)

Из корня репозитория:

```powershell
docker compose -f docker/compose.yaml up -d --build
docker compose -f docker/compose.yaml ps
curl.exe -i http://127.0.0.1:8000/api/health
docker compose -f docker/compose.yaml down
```

Compose сохраняет SQLite и ключ сессии в именованном томе; без `-v` том не удаляется. Dockerfile и Dockerfile.test используют существующую программную часть. Проверенный удалённый образ можно получить без сборки по digest:

```powershell
$image = "ghcr.io/ulia-evstifeeva/smartadmission@sha256:2b41c3f0fe7ef3ae6f4f06702909bf6b4a081841226bb58a3d49fac21f848599"
docker pull $image
docker run -d --name pz9-delivered -p 127.0.0.1:8001:5000 $image
```

Фактически: healthy, HTTP 200 и UID/GID 10001, браузерный интерфейс доступен. Подробнее: [DOCKER_DELIVERY.md](docs/DOCKER_DELIVERY.md).
