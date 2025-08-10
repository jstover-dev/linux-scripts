#/bin/sh
if [ "$1" = "" ]; then
    echo "Strip all subtitles out of an MKV and save it with .nosubs.mkv extension in the same location"
    echo "$0 [MKV]";
    exit 1
fi

set -eu

OUT="$(echo $1 | sed 's/\.\([^.]*\)$/.nosubs.\1/')"

set -x
mkvmerge --no-subtitles "$1" -o "$OUT"

