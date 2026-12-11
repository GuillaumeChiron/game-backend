FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt requirements-dev.txt ./
RUN pip install --no-cache-dir -r requirements-dev.txt

COPY . .

EXPOSE 8000
# Production : gunicorn (en dev, docker-compose.yml remplace cette commande par runserver).
# Forme « shell » pour que $PORT et $WEB_CONCURRENCY soient remplacés ; `exec` fait de
# gunicorn le processus principal (PID 1), qui reçoit donc les signaux d'arrêt de la plateforme.
CMD exec gunicorn config.wsgi:application \
    --bind 0.0.0.0:${PORT:-8000} \
    --workers ${WEB_CONCURRENCY:-2} \
    --access-logfile -
