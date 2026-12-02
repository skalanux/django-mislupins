#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

COMPOSE_FILE="${COMPOSE_FILE:-compose.prod.yml}"
BACKUP_DIR="${BACKUP_DIR:-data/backups}"
COVERS_PATH="${COVERS_PATH:-static/covers}"
STAMP="$(date +%Y%m%d-%H%M%S)"

mkdir -p "$BACKUP_DIR"

docker compose -f "$COMPOSE_FILE" exec -T db sh -c \
  'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc' \
  > "$BACKUP_DIR/mislupins-$STAMP.dump"

if [ -d "$COVERS_PATH" ]; then
  tar czf "$BACKUP_DIR/covers-$STAMP.tar.gz" -C "$COVERS_PATH" .
fi

sha256sum "$BACKUP_DIR/mislupins-$STAMP.dump" > "$BACKUP_DIR/mislupins-$STAMP.sha256"
echo "Backup listo en $BACKUP_DIR (timestamp $STAMP)"
