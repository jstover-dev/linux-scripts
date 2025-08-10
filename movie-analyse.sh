#!/bin/bash

print_usage(){ echo "usage: $0 [path]"; }

if [ $# -ne 1 ]; then print_usage >&2; exit 1; fi

MOVIES_DIR=$1

MOVIE_EXTENSIONS="avi mkv mp4"

FIND_MOVIE_ARGS="\( -iname '*.${MOVIE_EXTENSIONS// /\' -or -iname \'*.}' \)"

FIND_FILTER_EXTENSIONS='( -iname *.mkv -or -iname *.avi -or -iname *.mp4 -or -iname *.m4v )'

FIND_EXCLUDE_SAMPLES='( -not -iname *-sample.* -or -size +50M )'


find ${MOVIES_DIR} -mindepth 1 -maxdepth 1 -type d -print0 | while read -d $'\0' -r movie_dir; do
	movie_file=$(find "${movie_dir}" ${FIND_FILTER_EXTENSIONS} ${FIND_EXCLUDE_SAMPLES})

	echo ${movie_file}
	mediainfo --Info-Parameters "${movie_file}"
	break
done

