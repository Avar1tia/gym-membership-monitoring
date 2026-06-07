#!/bin/sh
set -e

echo "Waiting for PostgreSQL..."

until python - <<'PY'
import os

import psycopg

try:
    connection = psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=3)
    connection.close()
except psycopg.OperationalError:
    raise SystemExit(1)
PY
do
    echo "PostgreSQL is unavailable - waiting..."
    sleep 2
done

echo "PostgreSQL is available."
python manage.py migrate --noinput

exec python manage.py runserver 0.0.0.0:8000
