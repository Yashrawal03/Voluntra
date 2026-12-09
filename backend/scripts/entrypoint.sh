#!/usr/bin/env bash
set -e

echo "==> Running Alembic Database Migrations..."
alembic upgrade head || {
    echo "Warning: Alembic migration failed or no migrations to apply. Continuing..."
}

echo "==> Starting Voluntra Production Server..."
exec gunicorn app.main:app \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind "0.0.0.0:${PORT:-8000}" \
    --log-level info \
    --access-logfile - \
    --error-logfile -
