FROM python:3.13-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1

# Runtime dependencies only; changing source does not invalidate this layer.
COPY projects/src/requirements.txt ./projects/src/requirements.txt
RUN python -m pip install --no-cache-dir -r projects/src/requirements.txt

COPY projects/src/ ./projects/src/
COPY modules/ ./modules/
RUN groupadd --gid 10001 appuser \
    && useradd --uid 10001 --gid 10001 --create-home appuser \
    && install -d -o appuser -g appuser -m 0750 /app/projects/src/instance \
    && touch /app/projects/src/instance/.volume-ready \
    && chown appuser:appuser /app/projects/src/instance/.volume-ready

USER appuser
EXPOSE 5000

HEALTHCHECK --interval=10s --timeout=3s --start-period=10s --retries=3 \
    CMD ["python", "-c", "import json,urllib.request as u; r=u.urlopen('http://127.0.0.1:5000/api/health',timeout=2); d=json.load(r); assert r.status==200 and d['status']=='ok' and set(d['modules'])=={'registration','profile','matching'}"]

# Flask development server for the local educational prototype only.
# Keep the application's existing local launcher and source code unchanged.
CMD ["python", "-m", "flask", "--app", "projects.src.app:create_app", "run", "--host=0.0.0.0", "--port=5000", "--no-debugger", "--no-reload"]
