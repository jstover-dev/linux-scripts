#!/bin/bash
#
# This script performs data synchronisation
# me0w
#
# Copyright (c) 2015 Josh Stover
###############################################################################
#set -x

RSYNC_HOST=localhost

RSYNC_PORT=${RSYNC_PORT:=873}

RSYNC_BWLIMIT=${RSYNC_BWLIMIT:=250K}

RSYNC_OPTIONS="-vrzPltD --chmod=F664 --group --groupmap=*:users"

LOCAL_PATH=/data/download/rsync

VALID_MOUNTS=(TV Download)

###############################################################################

# super-informative help
print_usage(){
    echo >&2 "$0 [mount]"
    echo >&2 "synchronise with the cat"
}

print_variables(){
  echo "==============================================================================="
  echo "MOUNT=${MOUNT}"
  echo "TARGETPATH=${TARGETPATH}"
  echo "LOGPATH=${LOGPATH}"
  echo "PIDFILE=${PIDFILE}"
  echo "OUTFILE=${OUTFILE}"
  echo "ERRFILE=${ERRFILE}"
  echo "LSFILE=${LSFILE}"
  echo "PAUSE_FILE=${PAUSE_FILE}"
  echo "RSYNC_HOST=${RSYNC_HOST}"
  echo "RSYNC_PORT=${RSYNC_PORT}"
  echo "RSYNC_BWLIMIT=${RSYNC_BWLIMIT}"
  echo "RSYNC_OPTIONS=${RSYNC_OPTIONS}"
  echo "LOCAL_PATH=${LOCAL_PATH}"
  echo "==============================================================================="
}

# 10/10 clean exit
_exit() {
    # remove our PID from the pidfile, if it's there
    [ -f "${PIDFILE}" ] && [ "`cat ${PIDFILE}`" = "$$" ] && printf '' > ${PIDFILE}
    exit $1
}

# argc is 1-3
if [ $# -lt 1 -o $# -gt 3 ]; then print_usage; exit 1; fi

# -n:   dry run
if [ "$1" = "-n" ]; then RSYNC_OPTIONS="-n ${RSYNC_OPTIONS}"; shift; fi

# -t:   test mode (infite loop instead of transfer, ^C to kill)
if [ "$1" = "-t" ]; then TEST_MODE=1; shift; else TEST_MODE=0; fi

# last parameter is the mount name
for m in ${VALID_MOUNTS[@]}; do
    [ "$1" = "${m}" ] && mount=${m} && TARGETPATH="${LOCAL_PATH}/${m}"; done

# or not
[ "${mount}" = "" ] && print_usage && _exit 1


MOUNT=${mount}
TARGETPATH=${TARGETPATH}
LOGPATH="${LOCAL_PATH}/log"
PIDFILE="${LOGPATH}/${MOUNT}.pid"
OUTFILE="${LOGPATH}/${MOUNT}.log"
ERRFILE="${LOGPATH}/${MOUNT}.err"
LSFILE="${LOGPATH}/${MOUNT}.ls"
PAUSE_FILE="${TARGETPATH}/.paused"

###############################################################################


# wear a mask (664)
umask 113

# ^C^C^C^C^C^C^C^C
trap "_exit 255" INT

# there can be only one
[ -f ${PIDFILE} ] && pid=$(cat ${PIDFILE})
if [ ! -z ${pid} ]; then
    if `ps -p ${pid} >/dev/null`; then
        echo >&2 "sync script already running"
        _exit 1
    else
        echo >&2 "found stale pid file...";
        echo '' >${PIDFILE}
    fi
fi; printf "%s" $$ > ${PIDFILE}

# good golf
exec 1> >(tee -i ${OUTFILE})
exec 2> >(tee -i ${ERRFILE})

print_variables

# always looking forward
if [ `netstat -lnt4 | grep -c :${RSYNC_PORT}` -eq 0 ]; then
    echo >&2 "No service is litening on port ${RSYNC_PORT}"
    _exit 2
fi

# we all pretend
if [ ${TEST_MODE} -eq 1 ]; then
    echo script running...; while true; do sleep 5; done; exit 0;
fi

# what you got
(rsync --port=${RSYNC_PORT} ${RSYNC_HOST}::${MOUNT}/ | awk '{
    if ($5!="."){ print substr($0, index($0,$5)) }
}') > ${LSFILE}

# gets me hot
[ -f ${PAUSE_FILE} ] || rsync --port=${RSYNC_PORT} --bwlimit=${RSYNC_BWLIMIT} ${RSYNC_OPTIONS} ${RSYNC_HOST}::${MOUNT}/ ${TARGETPATH}/

# set permissions (better to use rsync --chmod)
find ${TARGETPATH}/ -type d -writable -exec chmod ug+wx,o+x {} \;

# unpack it up
if [ ! -f ${TARGETPATH}/.no_unpack ]; then
    #unrarall -nc --clean=sfv ${TARGETPATH}
    unrarall -nc ${TARGETPATH}
fi

echo "Success ($(date))"

# i'll miss you
_exit 0
