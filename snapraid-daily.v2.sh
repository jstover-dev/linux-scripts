#!/bin/sh
set -eu

# Example logrotate
#/var/log/snapraid-daily.log {
#    missingok
#    daily
#    rotate 14
#    compress
#    minsize 4096
#    notifempty
#}

DRY_RUN=yes

# SnapRAID executable
SNAPRAID="/usr/local/bin/snapraid"

# DoW to call scrub (1=Monday)
SCRUB_DAY=0
#SCRUB_DAY=all

# Combined stdout/stderr. Always appended
LOG=/var/log/snapraid-daily.log

DATE="$(date '+%d-%m-%Y %H:%M:%S')"

TODAY="$(date +%u)"


log(){ tee -a "$LOG"; }

print_header(){
    printf '\n============================== %s ==============================\n' "$0"
    printf 'Started: %s\n' "$DATE"
}

_snapraid(){
    printf '\n> snapraid %s\n-------------------------------------------------------------------------------------------\n' "$@"
    $DRY_RUN $SNAPRAID "$@" 2>&1
}

if [ "$DRY_RUN" = "yes" ]
    then DRY_RUN='echo'
    else DRY_RUN=
fi

print_header | log

# sync every day
_snapraid sync | log

# scrub on scrub day
if [ "$SCRUB_DAY" = "all" ] || [ "$TODAY" -eq $SCRUB_DAY ]; then
    _snapraid scrub | log
fi

