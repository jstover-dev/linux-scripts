#!/bin/sh

GOG_DIR=/data/games/GOG

LGOGDOWNLOADER=/usr/local/bin/lgogdownloader

usage(){ echo "Usage: $0 [ACTION [ACTION...]]"; }

if [ $# -lt 1 ]; then usage ; exit 1; fi

for x in "$@"; do ACTIONS="${ACTIONS} --${x}"; done

set -x
${LGOGDOWNLOADER} ${ACTIONS} --directory="${GOG_DIR}" --report="${GOG_DIR}/lgogdownloader-report.log" --create-xml=automatic\
    --include-hidden-products --language=all --platform=all --no-color --no-unicode #--game "^[v]"

