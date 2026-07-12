#!/bin/sh
set -e

mkdir -p /app/data /app/uploads /app/logs

exec "$@"
