#!/bin/sh
set -eu
if [ "${1:-}" = serve ]; then
  exec gunicorn --bind 0.0.0.0:8080 --workers 1 --threads 2 --timeout 60 --preload src.ml.serve:app
fi
exec "$@"
