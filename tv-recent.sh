#!/bin/sh
#
# tv-recent.sh
# generate symlinks to all recently downloaded tv shows
################################################################################
FIND='find'
MKLINK='ln -v'

TV_INCOMING=/data/download/TV

TV_RECENT=/data/download/tv-new

RECENT_DAYS=21

################################################################################

set -u

[ -d ${TV_RECENT} ] || mkdir ${TV_RECENT}

# Remove old episodes
${FIND} -L ${TV_RECENT} -mtime +${RECENT_DAYS} -delete


# link matching files into the recent directory
find ${TV_INCOMING}/ -type f \( -name '*.mp4' -o -name '*.avi' -o -name '*.mkv' \) \
    -not -iregex '^.*/!?sample/?.*$' \
    -mtime -${RECENT_DAYS} |\
    while read file; do
        filename=$(basename "$file")
        [ -f "${TV_RECENT}/${filename}" ] || ${MKLINK} "${file}" "${TV_RECENT}"
    done

