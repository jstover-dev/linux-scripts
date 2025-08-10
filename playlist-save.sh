#!/bin/sh

MIX_DIR="${MIX_DIR:-/media/storage/music-mixes/}"

FILE="$1"

yesno(){
    while true; do
        printf '%s [y/n]: ' "$1"; read -r yn
        case $yn in
            [Yy]*) return 0 ;;
            [Nn]*) return 1 ;;
        esac
    done
}

clean(){ sed 's,/,_,' ;}

_title() { metaflac --export-tags-to=- "$FILE" | sed -n 's/^TITLE=//p ' | clean ; }
_artist(){ metaflac --export-tags-to=- "$FILE" | sed -n 's/^ARTIST=//p' | clean ; }
_album() { metaflac --export-tags-to=- "$FILE" | sed -n 's/^ALBUM=//p'  | clean ; }

NAME="$(printf '%s (%s) - %s.flac' "$(_artist)" "$(_album)" "$(_title)")"


PLAYLIST_DIR="${MIX_DIR}/$(date +%Y)"
mkdir -p "${PLAYLIST_DIR}"

TARGET="$PLAYLIST_DIR/$NAME"

if yesno "Copy \"$(basename "$FILE")\" to ${TARGET}?"; then
    cp -v "$FILE" "$TARGET"
fi
