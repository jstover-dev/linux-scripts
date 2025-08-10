#!/bin/sh

CONF="${XDG_CONFIG_HOME}/aria2/aria2.conf"

if [ ! -e "${CONF}" ]; then
    echo >&2 'Unable to find aria2.conf'
    exit 1
fi

sed -n 's/rpc-secret=//p' "${CONF}"
