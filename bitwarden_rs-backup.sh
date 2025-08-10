#!/bin/sh
set -u

DATA_FOLDER=~bitwarden_rs/data

BACKUP_FOLDER="$DATA_FOLDER/backup"
ATTACHMENTS_TAR="$BACKUP_FOLDER/attachments.tgz"
ICONCACHE_TAR="$BACKUP_FOLDER/icon_cache.tgz"

if [ ! -d "$DATA_FOLDER" ]; then
    echo >&2 "DATA_FOLDER not found: $DATA_FOLDER"
    exit 1
fi

[ -d "$BACKUP_FOLDER" ] || mkdir "$BACKUP_FOLDER"

# Backup Database
sqlite3 "$DATA_FOLDER/db.sqlite3" ".backup '$BACKUP_FOLDER/backup.sqlite3'"

# Backup Attachments
if [ -d "$DATA_FOLDER/attachments" ]; then
    tar czf "${ATTACHMENTS_TAR}.1" -C "$DATA_FOLDER" "attachments/"
    mv "${ATTACHMENTS_TAR}.1" "$ATTACHMENTS_TAR"
else
    [ ! -f "$ATTACHMENTS_TAR" ] || rm "$ATTACHMENTS_TAR"
fi

# Backup Icon Cache
if [ -d "$DATA_FOLDER/icon_cache" ]; then
    tar czf "${ICONCACHE_TAR}.1" -C "$DATA_FOLDER" "icon_cache/"
    mv "${ICONCACHE_TAR}.1" "$ICONCACHE_TAR"
else
    [ ! -f "$ICONCACHE_TAR" ] || rm "$ICONCACHE_TAR"
fi

