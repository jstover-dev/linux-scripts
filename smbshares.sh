#!/bin/sh

DATA_DIR=$1

SMB_CONF=$2

usage(){ echo "$0 [DATA_DIR]"; }

if [ -z "$DATA_DIR" ]; then usage; exit 1; fi

if [ -n "$SMB_CONF" ] && [ ! "$SMB_CONF" = "-" ]; then exec >"$SMB_CONF"; fi


PUBLIC_READ_ONLY_SHARES=""
PUBLIC_READ_ONLY_CONF="\
public = yes
read only = yes
"

PUBLIC_READ_WRITE_SHARES="public"
PUBLIC_READ_WRITE_CONF="\
public = yes
read only = no
"

DEFAULT_CONF=$PUBLIC_READ_ONLY_CONF

write_conf(){
    cat << EOF
[$1]
path = $2
$3

EOF
}


check_share_name(){
    for name in $1; do if [ "$2" = "$name" ]; then return 0; fi; done
    return 1
}


find "$DATA_DIR" -mindepth 1 -maxdepth 1 \( -type d -o -type l \) | while read -r path; do

    share_name="$(basename "$path")"

    if check_share_name "$PUBLIC_READ_ONLY_SHARES" "$share_name"; then
        write_conf "$share_name" "$path" "$PUBLIC_READ_ONLY_CONF";
        continue

    elif check_share_name "$PUBLIC_READ_WRITE_SHARES" "$share_name"; then
        write_conf "$share_name" "$path" "$PUBLIC_READ_WRITE_CONF";
        continue
    fi

    write_conf "$share_name" "$path" "$DEFAULT_CONF"

done
