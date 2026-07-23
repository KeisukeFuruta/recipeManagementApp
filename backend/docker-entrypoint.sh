#!/bin/sh
set -e

MAX_RETRIES=30
count=0
until python manage.py migrate --noinput; do
  count=$((count + 1))
  if [ "$count" -ge "$MAX_RETRIES" ]; then
    echo "MySQLに接続できないため終了します（${MAX_RETRIES}回リトライ済み）"
    exit 1
  fi
  echo "MySQLがまだ準備できていません。3秒後にリトライします（${count}/${MAX_RETRIES}）"
  sleep 3
done

python manage.py loaddata categories_seed
python manage.py collectstatic --noinput

exec gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 3
