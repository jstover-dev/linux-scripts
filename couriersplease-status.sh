#!/bin/sh
#
# couriersplease-status.sh
# show the tracking information for a consignment with Couriers Please
#
###############################################################################

CP_PROTOCOL='https'
CP_URLBASE='www.couriersplease.com.au'
CP_URLPATH='DesktopModules/EzyTrack/EzyTrackHandler/CPPL_EzyTrackHandler.ashx'

CURL=$(command -v curl)
PYTHON=$(command -v python)

CURL_OPTIONS=-s

if [ $# -gt 2 -o $# -lt 1 ]; then
	echo >&2 "Usage: `basename $0` [-a] [ID]";
	echo >&2 "Show the status of Couriers Please delivery with the tracking number [id]";
	echo >&2 "    -a        Print admin data"
	exit 1;
fi

ADMIN=no
while [ $# -gt 1 ]; do arg=$1; shift;
	if [ "-a" = "$arg" ]; then ADMIN=yes; continue; fi
	echo >&2 "Invalid Argument: $arg"; exit 1
done;

trackingNumber=$1

if [ "$ADMIN" = "yes" ]; then
	etServiceCode=53
	urlParams='Type=trakingJsonAdmin'
else
	etServiceCode=52
	urlParams='Type=trakingJsonServiceUser'
fi
cpWebClientCode=CPPLW


DATA=$( printf '{"strClientCode":"%s","strServiceCode":"%s","strCode":"%s"}' ${cpWebClientCode} ${etServiceCode} ${trackingNumber} )
URL=$( printf '%s://%s/%s?%s' ${CP_PROTOCOL} ${CP_URLBASE} ${CP_URLPATH} ${urlParams} )
printf >&2 "Tracking ID: %s\n" ${trackingNumber}
RESPONSE=$(${CURL} ${CURL_OPTIONS} -d "${DATA}" ${URL})
echo ${RESPONSE} | ${PYTHON} -m json.tool


CONNECTPARCELS_URL='https://api.mpay.com.au/DropPoint/v1/MissedDelivery/Consumer/LocateParcel/cardNumber/'
CONNECTPARCELS_ID=$(echo ${RESPONSE} | grep Action | grep "linked to" | sed 's/^.*parcel has been linked to \(NHCLCON[^"]*\).*$/\1/')
if [ -n "$CONNECTPARCELS_ID" ]; then
	printf >&2 "Card Number: %s\n" ${CONNECTPARCELS_ID}
	${CURL} ${CURL_OPTIONS} ${CONNECTPARCELS_URL}/${CONNECTPARCELS_ID} | python -m json.tool | grep -v ': null'
fi
