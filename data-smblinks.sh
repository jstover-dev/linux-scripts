#!/bin/sh
#
# data-smblinks
# create symlinks with name names for sharing over smb
#
# Copyright (c) 2013 Josh Stover
###############################################################################

RW_DATA=/data
RO_DATA=/pub
SMB=/srv/smb

DATADIR=/data
SMBDIR=/srv/smb

if [ ! "$USER" = "root" ]; then
    SUDO=$(bash -c 'type -p sudo'); [ -z ${SUDO} ] && SUDO='su -c'
    ${SUDO} $0; exit $?
fi

cleanup(){
    [ -d ${SMB}/Shares ] || mkdir ${SMB}/Shares
    [ -d ${SMB}/Public ] || mkdir ${SMB}/Public
    find ${SMB}/ -type l -delete
}

makelink(){
    #ln -sv "$DATADIR/$1" "$SMBDIR/$2"
    ln -sv "${RW_DATA}/$1" "${SMB}/Shares/$2"
    ln -sv "${RO_DATA}/$1" "${SMB}/Public/$2"

}


cleanup

find $DATADIR/ -maxdepth 1 -type l \
    -not -name 'tmp' \
    -not -name '_*' \
    -not -name '*-backup' \
    -not -name 'home' \
    -printf "%f\n" | while read line; do makelink $line $line; done;
