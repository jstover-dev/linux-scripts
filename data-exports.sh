#!/bin/bash
#
# data-exports
# generate exports file for NFS
#
# Joshua Stover, 2014
###############################################################################

EXPORTS_HOST=10.1.1.0/255.255.255.0

EXPORT_OPTS="rw,sync,no_subtree_check,no_root_squash"

# Individual directories to export
EXPORT_DIRS="/scripts/"

# Path to a directory of links data shares
SHARES_PREFIX=/data

# blacklist of link names
SHARES_EXCLUDE="home tv-backup"

# exctra options for data shares
SHARES_OPTS=${EXPORT_OPTS},nohide,insecure


rsync_opt_exclude=""; x=0
for e in ${SHARES_EXCLUDE}; do x=$(($x + 1));
	if [ $x -gt 1 ]; then
		rsync_opt_exclude+="-and "
	fi
	rsync_opt_exclude+="-not -name ${e} "
done

#if [ ! "$USER" = "root" ]; then SUDO=$(bash -c 'type -p sudo'); [ -z ${SUDO} ] && SUDO='su -c'; ${SUDO} $0; exit $?; fi

for e in ${EXPORT_DIRS}; do
	printf "%-32s\t%s(%s)\n" "${e}" "${EXPORTS_HOST}" "${EXPORT_OPTS}"
done

find "${SHARES_PREFIX}/" -mindepth 1 -type l ${rsync_opt_exclude} \
	-exec printf "%-32s\t%s(%s)\n" "{}" "${EXPORTS_HOST}" "${EXPORT_OPTS}" \; | sort

# /usr/sbin/exportfs -a
