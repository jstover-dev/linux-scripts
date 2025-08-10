#!/bin/sh
#
###############################################################################

SOURCES="/media/storage/media /media/storage/data"

DATA="/data"

if [ ! "$USER" = "root" ]; then
    SUDO=$(bash -c 'type -p sudo'); [ -z "$SUDO" ] && SUDO='su -c'
    $SUDO "$0"; exit $?
fi

# shellcheck disable=2086
makelinks(){
    find "$1" -mindepth 1 -maxdepth 1 -type d \
		-not -name 'lost+found' \
		-not -name '.Trash' \
		-not -name '.Trash-1000' \
		-not -name '*_union' \
		-not -name 'squid_cache*' \
		-not -name 'System?Volume?Information' \
	-exec ln -sv {} "$2" \;
}

set -x

find "$DATA/" -mindepth 1 -maxdepth 1 -type l -exec rm -vf {} \;

for src in $SOURCES; do
	#makelinks "$src" "$DATA"
    find "$src" -mindepth 1 -maxdepth 1 -type d \
		-not -name 'lost+found' \
		-not -name '.Trash' \
		-not -name '.Trash-1000' \
		-not -name '*_union' \
		-not -name 'squid_cache*' \
		-not -name 'System?Volume?Information' \
	-exec ln -sv {} "$DATA" \;
done

ls -l --color=always "${DATA}/"

