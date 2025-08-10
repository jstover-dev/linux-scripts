#!/bin/sh
#set -x

# SnapRAID executable
SNAPRAID="/usr/local/bin/snapraid"

# DoW to call scrub (1=Monday)
SCRUB_DAY=2
#SCRUB_DAY=all

ENABLE_EMAIL=no

# Log files will be sent via email
MAILTO="admin@catsoup.net"

# SSH Host to use as mail bouncer
MAILER_HOST="mailer@139.99.236.116"

# Filenames for the remote host
REMOTE_SYNC_LOG=snapraid.sync.log
REMOTE_SCRUB_LOG=snapraid.scrub.log
REMOTE_OUT_LOG=snapraid.out.log

# Runtime vars
SCRUBBED=no
SYNC_LOG=$(mktemp)
SCRUB_LOG=$(mktemp)
OUT_LOG=$(mktemp)
DATE="$(date '+%d-%m-%Y %H:%M:%S')"
HOST="$(hostname -f | sed 's/\./. /g')"
SUBJ="SnapRAID Daily Log - $(date '+%B %d, %Y')"
TEXT='SnapRAID Daily Log\n========================================\nHost: %s\nDate: %s\nScrubbed: %s\n%s'

log_header(){
	echo ""
	echo "----------------------------------------"
	echo "$1"
	echo ""
}

# clean up temp files on exit
trap '{ rm -rf "${SYNC_LOG}" "${SCRUB_LOG}" "${OUT_LOG}"; trap - EXIT; exit; }' EXIT INT HUP

# sync every day
log_header "$SNAPRAID sync" >>"$OUT_LOG"
${SNAPRAID} sync 1>>"$OUT_LOG" 2>&1

# scrub on scrub day
if [ "$SCRUB_DAY" = "all" ] || [ "$(date +%u)" -eq $SCRUB_DAY ]; then
	log_header "$SNAPRAID scrub" >>"$OUT_LOG"
	${SNAPRAID} scrub 1>> "$OUT_LOG" 2>&1
	SCRUBBED=yes
fi

# Email Logs
if [ "$ENABLE_EMAIL" = "yes" ]; then

	ATTACH="-a \"$REMOTE_SYNC_LOG\""
	if [ "$SCRUBBED" = "yes" ]; then
		ATTACH="$ATTACH -a \"$REMOTE_SCRUB_LOG\""
	fi
	MAIL_CMD="mutt $ATTACH -s \"$SUBJ\" -- \"$MAILTO\""

	# Strip out progress updates
	grep -v "^[0-9]\+%," "$OUT_LOG" > "${OUT_LOG}.1"
	mv "${OUT_LOG}.1" "${OUT_LOG}"

	scp -q "$OUT_LOG" "$MAILER_HOST:$REMOTE_OUT_LOG"
	scp -q "$SYNC_LOG" "$MAILER_HOST:$REMOTE_SYNC_LOG"
	if [ $SCRUBBED = "yes" ]; then
		scp -q "$SCRUB_LOG" "$MAILER_HOST:$REMOTE_SCRUB_LOG"
	fi

	ssh $MAILER_HOST -- "( printf \"$TEXT\" \"$HOST\" \"$DATE\" \"$SCRUBBED\"; cat \"$REMOTE_OUT_LOG\"; ) | $MAIL_CMD; rm -f \"$REMOTE_SYNC_LOG\" \"$REMOTE_SCRUB_LOG\" \"$REMOTE_OUT_LOG\""
fi

