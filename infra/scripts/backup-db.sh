#!/bin/bash
# Database backup script for BetVision AI
# Usage: ./backup-db.sh [staging|production]

set -euo pipefail

ENV="${1:-production}"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/var/backups/betvision"
BACKUP_FILE="${BACKUP_DIR}/betvision_${ENV}_${TIMESTAMP}.sql.gz"
RETENTION_DAYS=30

mkdir -p "$BACKUP_DIR"

echo "🔄 Starting backup for ${ENV}..."

# Load environment-specific config
case "$ENV" in
  production)
    DB_HOST="${DB_HOST:-betvision-db.internal}"
    DB_PORT="${DB_PORT:-5432}"
    DB_NAME="betvision"
    DB_USER="${DB_USER:-betvision_admin}"
    ;;
  staging)
    DB_HOST="${DB_HOST:-betvision-staging-db.internal}"
    DB_PORT="${DB_PORT:-5432}"
    DB_NAME="betvision_staging"
    DB_USER="${DB_USER:-betvision_admin}"
    ;;
  *)
    echo "Unknown environment: $ENV"; exit 1
    ;;
esac

# Export password from env or secret manager
export PGPASSWORD="${DB_PASSWORD}"

# Perform backup
pg_dump -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" \
  --no-owner --no-acl --clean --if-exists \
  | gzip > "$BACKUP_FILE"

# Verify backup
if [ -s "$BACKUP_FILE" ]; then
  BACKUP_SIZE=$(du -h "$BACKUP_FILE" | cut -f1)
  echo "✅ Backup complete: ${BACKUP_FILE} (${BACKUP_SIZE})"
else
  echo "❌ Backup failed: empty file"
  exit 1
fi

# Upload to S3
S3_PATH="s3://betvision-backups/${ENV}/$(date +%Y/%m)/$(basename ${BACKUP_FILE})"
aws s3 cp "$BACKUP_FILE" "$S3_PATH" --storage-class STANDARD_IA
echo "📤 Uploaded to S3: ${S3_PATH}"

# Cleanup old backups
find "$BACKUP_DIR" -name "*.sql.gz" -mtime "+${RETENTION_DAYS}" -delete
echo "🧹 Cleaned backups older than ${RETENTION_DAYS} days"

echo "✅ Backup process completed successfully"

unset PGPASSWORD
