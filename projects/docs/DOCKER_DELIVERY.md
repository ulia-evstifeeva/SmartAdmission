# SmartAdmission — Docker и непрерывная доставка (ПЗ № 9)

## Архитектура

```mermaid
flowchart LR
  Browser["Браузер хоста: 127.0.0.1:8000"] -->|"8000 → 5000"| Web["Flask: web / UID 10001"]
  Web --> Reg["Регистрация"]
  Web --> Pro["Анкета"]
  Web --> Mat["Подбор вузов"]
  Web --> DB[("SQLite + session.key\nvolume app-data")]
  Code["Git: PR или push main"] --> Verify["verify-image: 23 pytest + runtime smoke"]
  Verify -->|"Только успешный push main"| Tar["verified-image (tar + Image ID)"]
  Tar --> Publish["publish"]
  Publish --> GHCR["GHCR: sha-тег / digest"]
  GHCR --> Pull["Pull по digest и повторный запуск"]
```

Контейнер содержит существующие `projects/src/` и `modules/`. Запуск через фабрику `projects.src.app:create_app` (Flask CLI): внутри контейнера слушает 0.0.0.0:5000; наружу публикуется только 127.0.0.1:8000. Обычная локальная команда приложения не изменена. Это учебный Flask-сервер, не production-сервер.

База SQLite и ключ сессии находятся в `/app/projects/src/instance`. Compose подключает именованный том `app-data`, поэтому пересоздание контейнера без удаления тома сохраняет данные. PostgreSQL, отдельный сервис БД и удалённый сервер не нужны для текущего прототипа. Локальные базы, виртуальные окружения, секреты и документация исключены из контекста сборки.

## Образы и запуск

- `Dockerfile`: Python 3.13-slim, Flask 3.1.2 по имеющемуся requirements.txt, UID/GID 10001, HTTP healthcheck.
- `Dockerfile.test`: отдельный образ с requirements-dev.txt (pytest 9.0.2), существующими 23 тестами, временной SQLite.
- `compose.yaml`: один сервис web, loopback-публикация порта, именованный том. `docker compose -f docker/compose.yaml down` сохраняет том; не использовать -v при сохранении его данных.

Из корня репозитория (PowerShell):

```powershell
docker build -f docker/Dockerfile -t smartadmission:local .
docker run -d --name pz9-app -p 127.0.0.1:8000:5000 smartadmission:local
docker ps --filter name=pz9-app
curl.exe -i http://127.0.0.1:8000/api/health
docker logs pz9-app
docker stop pz9-app
docker rm pz9-app
docker compose -f docker/compose.yaml config --quiet
docker compose -f docker/compose.yaml up --build -d
docker compose -f docker/compose.yaml ps
curl.exe -i http://127.0.0.1:8000/api/health
docker compose -f docker/compose.yaml down
docker build -f docker/Dockerfile.test -t smartadmission-tests:local .
docker run --rm smartadmission-tests:local
```

Ожидания: /api/health возвращает HTTP 200 и JSON status=ok, modules=[matching, profile, registration]; / — HTTP 200, /unknown — HTTP 404. Контейнер должен дождаться healthy. Тестовый процесс завершается кодом 0 при успешном прогоне; ненулевой код блокирует verify-image. 23 passed — ожидается по ПЗ № 8; фактический успешный контейнерный прогон приведён ниже.

## Политика CI/CD

| Событие | Проверка | Публикация |
|---|---|---|
| Push feature/** | Существующий features.yml | Нет |
| PR в main | quality + verify-image | Нет |
| Push main | Существующий smoke.yml; отдельно verify-image → publish | GHCR только после успеха verify-image |

В workflow docker-delivery.yml образ тестов запускает полный набор. Рабочий образ собирается отдельно и проверяется через опубликованный loopback-порт, включая /api/health, главную страницу, 404 и UID. В случае успешного push в main именно проверенный образ сохраняется как tar + Image ID; job publish с needs: verify-image получает образ, проверяет Image ID, публикует его тегом sha-<полный SHA> в GHCR и выводит digest в Summary. Пересборки между jobs нет. Тег может меняться, digest идентифицирует содержимое. Артефакт доступен один день. Права contents: read по умолчанию, packages: write только в publish; автоматический GITHUB_TOKEN не хранится в проекте. Не добавлять publish как required check: в PR этот job пропускается. Не обходить защиту ветки.

## Доставка и ограничения

После фактической публикации взять точное значение Pull reference в Summary, выполнить docker pull по digest и заново запустить образ на 127.0.0.1:8001:5000, без локальной сборки. Если пакет закрытый, использовать интерактивный docker login ghcr.io с собственным токеном read:packages и разрешением на пакет; не сохранять токен в файлах или скриншотах. При недоступности GHCR — полученный из успешного CI артефакт verified-image, docker load и отдельная проверка; это альтернатива доставке, не публикация. При отсутствии согласованного сервера автоматическое развёртывание не реализуется.

Статусы, фактические хеши, digest и ссылки на прогоны зафиксированы ниже и в общем и индивидуальном отчётах. Исходные материалы ПЗ № 1–8 сохраняются.

## Фактические результаты (28.12.2026)

- Базовый main `bf74fbdd6a5e10dded3037525311883a665a211a`; локальный pytest 23 passed in 2.41s.
- Docker Desktop 4.103.0 / Engine 29.10.2 / Compose 5.8.1; Linux/amd64; hello-world успешен.
- Локальный runtime: healthy, HTTP 200 (/api/health и /), HTTP 404 (/unknown), UID/GID 10001; повторный запуск успешен. Compose: том smartadmission-pz9_app-data; регистрация с синтетическим email 302 до пересоздания, 409 после.
- Тестовый образ: 23 passed in 1.04s; намеренный отказ 1 failed, 22 passed in 0.94s, exit 1; восстановление 23 passed in 0.89s, exit 0.
- [PR № 21](https://github.com/ulia-evstifeeva/SmartAdmission/pull/21) / f387b33; CI проверен, публикация в PR пропущена. [PR № 22](https://github.com/ulia-evstifeeva/SmartAdmission/pull/22) / 79cd85e → 8509dae: 3 failed, 1 skipped → 3 success, 1 skipped; Merge блокируется на обязательных quality и verify-image. Демонстрация не включена в технический main.
- Технический main `6b3500b40405502fcc202949699dbed5b5fbcde8`. [Docker delivery № 4](https://github.com/ulia-evstifeeva/SmartAdmission/actions/runs/52205060299): verify-image 29 с; первая публикация denied, повтор только publish успешен (10 с, весь повтор 21 с). Пакет привязан к репозиторию, Actions имеет Admin; точная причина первоначального отказа не установлена.
- Тег: `ghcr.io/ulia-evstifeeva/smartadmission:sha-6b3500b40405502fcc202949699dbed5b5fbcde8`.
- Digest: `sha256:2b41c3f0fe7ef3ae6f4f06702909bf6b4a081841226bb58a3d49fac21f848599`.
- Pull reference: `ghcr.io/ulia-evstifeeva/smartadmission@sha256:2b41c3f0fe7ef3ae6f4f06702909bf6b4a081841226bb58a3d49fac21f848599`.
- Скачивание по digest подтверждено RepoDigests. Без пересборки запущен pz9-delivered на 127.0.0.1:8001: healthy, HTTP 200, UID 10001, интерфейс открыт; итоговый локальный pytest 23 passed in 1.75s, exit 0.

[29 снимков](../../docs/img/pz9/README.md); [общий отчёт](../../docs/README.md); [индивидуальный отчёт](../../docs/md/evstifeeva.md). Доставка проверена локально; удалённый production deployment, сканирование уязвимостей и независимое ревью не подтверждены.
