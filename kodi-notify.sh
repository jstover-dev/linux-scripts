#!/bin/sh

###############################################################################
CURL=curl
KODI_USER=
KODI_PASS=
KODI_ADDR=192.168.0.11
KODI_PORT=
###############################################################################

if [ $# -lt 1 -o $# -gt 2 ]; then
    echo >&2 Usage: $0 [TITLE] [MSG];
    exit 1;
fi

TITLE=$( ( [ $# -eq 1 ] && echo "$0" ) || ( [ $# -eq 2 ] && echo "$1" ) )
TEXT=$(  ( [ $# -eq 1 ] && echo "$1" ) || ( [ $# -eq 2 ] && echo "$2" ) )

HEADERS="Content-Type: application/json"

PARAMS='{"title":"'${TITLE}'","message":"'${MSG}'"}'

DATA='{"jsonrpc":"2.0","method":"GUI.ShowNotification","params":'${PARAMS}',"id":1}' 

# Add auth and port parts to the URL if set
[ -z "${KODI_USER}" ] || AUTH="${KODI_USER}:${KODI_PASS}@"
[ -z "${KODI_PORT}" ] || PORT=":${KODI_PORT}"

# Do the request
${CURL} -X POST -H "${HEADERS}" -d "${DATA}" http://${AUTH}${KODI_ADDR}${PORT}/jsonrpc

