#!/bin/sh

echo "Waiting for postgres..."
while ! nc -z db 5432; do
  sleep 1
done
echo "Postgres is up"

python manage.py migrate
python manage.py ingest_data
python manage.py runserver 0.0.0.0:8000