# Программная часть SmartAdmission — каркас ПЗ № 6

Минимальная общая точка входа: `projects/src/app.py`. Компоненты подключаются по отдельным PR из рабочих веток участников. До их принятия главная страница доступна; страницы ещё не подключённых модулей не отображаются.

Из корня репозитория (Windows PowerShell):

```powershell
python -m venv projects/src/.venv
.\projects\src\.venv\Scripts\python.exe -m pip install -r projects/src/requirements.txt
.\projects\src\.venv\Scripts\python.exe projects/src/app.py
```

Открыть http://127.0.0.1:5000 . Остановить Ctrl+C. Готовность каркаса — главная страница и GET /api/health. Итоговая документация обновляется после объединения трёх изменений.
