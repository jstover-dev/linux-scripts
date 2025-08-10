#!/bin/bash

DOWNLOADS_DIR="$HOME/Downloads"

REMOTE_HOST=enceladus

REMOTE_DIR=private/transmission/watch/


if ! test -n "$(find "${DOWNLOADS_DIR}" -mindepth 1 -maxdepth 1 -type f -iname '*.torrent')"; then
	echo "No torrents found in ${DOWNLOADS_DIR}"; exit 0
fi

rsync -pv --remove-source-files \
	--files-from=<(find "${DOWNLOADS_DIR}" -mindepth 1 -maxdepth 1 -type f -iname '*.torrent' -exec chmod 666 {} \; -printf '%f\n') \
	"${DOWNLOADS_DIR}/" "${REMOTE_HOST}:${REMOTE_DIR}"
