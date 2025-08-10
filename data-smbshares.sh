#!/bin/bash
#
# data-smbshares
# create samba share configuration for each mounted data disk
#
# Copyright (c) 2017 Josh Stover
###############################################################################

_valid_users=@users
_write_list=@smbusers
_create_mask=0664
_directory_mask=0775
_force_group=+users
_read_only=no

# public options
_public=yes


CONF_DIR=/etc/samba

FIND_DATA_EXCLUDE="-not -name public -not -name home"

INCLUDE_DISKS=yes
INCLUDE_DATA=yes

CONF_DISKS=${CONF_DIR}/smb-disks.conf
CONF_DATA=${CONF_DIR}/smb-data.conf

checkroot(){
    if [ ! "${USER}" = "root" ]; then
        SUDO=$(bash -c 'type -p sudo'); [ -z ${SUDO} ] && SUDO='su -c'
        CMD="$(cd $(dirname $0) && pwd)/$(basename "$0")"
        echo ${CMD}
        ${SUDO} "${CMD}" $@; exit $?
    fi
}

mkoption(){
    printf '\t%s = %s\n' "$(echo $1 | sed 's/_/ /g;s/^ //')" "${!1}"
}

mkshare(){
    local _visibility=$1
    local _path=$2
    local _name=$3
    printf '[%s]\n' "${_name}"
    mkoption _path
    mkoption _valid_users
    mkoption _create_mask
    mkoption _directory_mask
    mkoption _force_group
    case ${_visibility} in
        private)
            mkoption _write_list
            ;;
        public)
            mkoption _public
            mkoption _read_only
            ;;
    esac
    printf '\n'
}

checkroot $@

if [ "${INCLUDE_DISKS}" = "yes" ]; then
    printf "Writing /etc/samba/smb-disks.conf ... \n"
    find /mnt/disk/ -mindepth 1 -maxdepth 1 -type d | sort | while read disk; do
        printf >&2 "\t%s\n" "${disk}"
        mkshare private ${disk} "Disk $(basename ${disk} | tr [:lower:] [:upper:])"
    done > "${CONF_DISKS}" && printf "OK\n"
else
    [ -f "${CONF_DISKS}" ] && /bin/rm "${CONF_DISKS}"
fi

# 
if [ "${INCLUDE_DATA}" = "yes" ]; then
    printf "Writing /etc/samba/smb-data.conf ... \n"
    find /data/ -mindepth 1 -maxdepth 1 -type l ${FIND_DATA_EXCLUDE} -exec readlink {} \; | while read data; do
        printf >&2 "\t%s\n" "${data}"
        mkshare private ${data} "$(basename ${data})"
    done > ${CONF_DATA} && printf "OK\n"
else
    [ -f "${CONF_DATA}" ] && /bin/rm "${CONF_DATA}"
fi

