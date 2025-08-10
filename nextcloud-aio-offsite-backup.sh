#!/bin/bash
set -ex

AIO_VOLUME="$(docker volume inspect -f '{{.Mountpoint}}' nextcloud_aio_mastercontainer)"

SOURCE_DIRECTORY="$(jq -r '.borg_backup_host_location' "$AIO_VOLUME/data/configuration.json")/borg"


RCLONE_TARGET="$1"

# How long to wait between attempts (in seconds) if the borg repo is locked (backup is in progress)
BORG_LOCK_RETRY_DELAY=60

# How many times to retry if the borg repo is locked
BORG_LOCK_RETRIES=60

# Single-instance lock
LOCKFILE=/tmp/nextcloud-aio-offsite-backup.lock

notify_nextcloud(){
    if docker ps --format "{{.Names}}" | grep "^nextcloud-aio-nextcloud$"; then
        docker exec nextcloud-aio-nextcloud bash /notify.sh "$1" "$2"
    else
        echo "$2"
    fi
}

error(){
    notify_nextcloud "Offsite backup failed" "$1"
    exit 1
}

# Strip timestamps from rclone log stream
strip_timestamp(){ sed 's/^[0-9\/]\{10\} [0-9:]\{8\} //' -; }

# Check arguments
if [ -z "$RCLONE_TARGET" ]; then error "Usage: $0 [RCLONE_TARGET]"; fi

# Require root
if [ "$(id -u)" -ne 0 ]; then error "Backup script must be run as root"; fi

# Source path must exist
if ! [ -d "$SOURCE_DIRECTORY" ]; then error "${SOURCE_DIRECTORY} does not exist"; fi

# Source must not be empty
if [ -z "$(ls -A "${SOURCE_DIRECTORY}/")" ]; then error "The source directory is empty which is not allowed."; fi

# Enforce single instance of this script
if [ -f "$LOCKFILE" ]; then error "Backup script is already running ($LOCKFILE exists)"; fi
touch "$LOCKFILE"

# Setup log file and cleanup trap handler
LOGFILE=$(mktemp)
cleanup(){
    if [ -f "$LOCKFILE" ]; then rm "$LOCKFILE"; fi
    if [ -f "$LOGFILE" ]; then rm "$LOGFILE"; fi
}
trap cleanup EXIT

set +e

# Wait for borg to finish
retries=$BORG_LOCK_RETRIES
while [ -f "$SOURCE_DIRECTORY/lock.roster" ]; do
    if [ "$retries" -le 0 ]; then
        error "Failed to sync the backup repository to $RCLONE_TARGET: Gave up waiting for borg to unlock the repository"
    fi
    retries=$((retries - 1))
    echo "Backup archive is currently locked. Retrying in ${BORG_LOCK_RETRY_DELAY} seconds..."
    sleep "$BORG_LOCK_RETRY_DELAY"
done

# Run rclone
if ! ( set -o pipefail; /usr/bin/rclone -v sync "$SOURCE_DIRECTORY" "$RCLONE_TARGET" 2>&1 | strip_timestamp | tee "$LOGFILE"); then
    error "Failed to sync the backup repository to $RCLONE_TARGET -- $(cat "$LOGFILE")"
fi

notify_nextcloud "Offsite backup successful" "Successfully synced the backup repository to ${RCLONE_TARGET}"
