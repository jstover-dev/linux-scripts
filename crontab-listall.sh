#!/bin/sh
#
# List all cron jobs for all users on the system

if [ $(id -u) -ne 0 ]; then sudo $0 $@; exit $?; fi

while read -r line; do
	user=$(echo "${line}" | cut -f1 -d:)
	if crontab -u "${user}" -l 2>&1 | grep -v1 "no crontab " >/dev/null; then
		printf '\n==================== %s ====================\n' "${user}"
		crontab -u "${user}" -l
	fi
done < /etc/passwd

