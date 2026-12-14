FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt requirements-dev.txt ./
RUN pip install --no-cache-dir -r requirements-dev.txt

COPY . .

# Rassemble les fichiers statiques dans STATIC_ROOT, au build. Le .env n'existe pas ici :
# on passe des valeurs factices à CETTE commande seulement (rien n'est gravé dans l'image,
# et collectstatic ne se connecte pas à la base).
RUN SECRET_KEY=collectstatic-build-only \
    DATABASE_URL=sqlite:////tmp/unused.db \
    python manage.py collectstatic --noinput

EXPOSE 8000
# Production : migrations puis gunicorn (en dev, docker-compose.yml remplace cette commande
# par runserver). Les migrations tournent au démarrage car l'offre gratuite de Render n'a pas
# de Pre-Deploy Command ; `&&` empêche gunicorn de démarrer si elles échouent.
# Forme « shell » pour que $PORT et $WEB_CONCURRENCY soient remplacés ; `exec` fait de
# gunicorn le processus principal (PID 1), qui reçoit donc les signaux d'arrêt de la plateforme.
CMD python manage.py migrate --noinput && exec gunicorn config.wsgi:application \
    --bind 0.0.0.0:${PORT:-8000} \
    --workers ${WEB_CONCURRENCY:-2} \
    --access-logfile -
