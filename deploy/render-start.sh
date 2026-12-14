#!/usr/bin/env sh
set -eu

if [ -z "${DATABASE_URL:-}" ]; then
    if [ -z "${DATA_DIR:-}" ] || ! mountpoint -q -- "$DATA_DIR"; then
        echo "SQLite requires DATA_DIR to point to the mounted persistent disk. Set DATA_DIR or configure PostgreSQL through DATABASE_URL." >&2
        exit 1
    fi
fi

python manage.py migrate --noinput
exec gunicorn --bind "0.0.0.0:$PORT" --workers 1 cadre.wsgi:application
