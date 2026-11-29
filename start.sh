#!/bin/bash
set -e
python manage.py migrate --noinput
python manage.py collectstatic --noinput
exec gunicorn kingshot_project.wsgi:application --bind 0.0.0.0:7860 --workers 2 --timeout 120
