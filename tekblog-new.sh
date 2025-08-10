#!/bin/sh

_usage(){
    echo "$0 TITLE"
    echo "Create a new tekblog post with TITLE"
}

if [ $# -lt 1 ]; then _usage; exit 1; fi

TEKBLOG_SRC="$HOME/src/tekblog"

NOW="$(date +%Y-%m-%d)"

FNAME="$(echo "$@" | tr -d '!,' | tr '[:upper:] ' '[:lower:]-')"

POST="${TEKBLOG_SRC}/_posts/${NOW}-${FNAME}.md"

nvim "$POST"
