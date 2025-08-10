#!/bin/sh
BACKUP_DIR=/media/storage/data/backup/bitwarden_rs
BW_BACKUPS=/home/bitwarden_rs/data/backup

TGZ="$BACKUP_DIR/weekly.tgz"

rotate(){
    FILE="$1"
    N="$2"
    for r in $(seq $((N - 1)) -1 0); do
        dest="${FILE}.$((r + 1))"
        if [ "$r" = "0" ]; then
            src="${FILE}"
        else
            src="${FILE}.${r}"
        fi
        if [ -f "$src" ]; then
            mv -f "$src" "$dest"
        fi
    done
}


rotate "${TGZ}" 3

( cd "$BW_BACKUPS" && tar czf "$TGZ" -- * )

