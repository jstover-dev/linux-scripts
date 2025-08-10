#!/bin/bash
#
# internode
# display data usage from Australian ISP Internode
#
# Copyright (c) 2014 Josh Stover
# 
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
# 
# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.
# 
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.
###############################################################################

# Internode Username
USERNAME=

# Internode Password
PASSWORD=

# Cache is refreshed every 90 minutes
CACHE_DIR=/tmp/internode

################################################################################

API_HOST=customer-webtools-api.internode.on.net
API_VERSION=v1.5
API_URL=https://$API_HOST/api/$API_VERSION
SCRIPT_VERSION=1.0

showBytesUsed=false
showQuota=false

scriptUsage() {
    echo "Usage: $0 [OPTION]"
    echo "Options:"
    printf "\t-u\tShow this interval's usage (in bytes)\n"
    printf "\t-q\tShow the interval quota\n"
    printf "\t-s\tShow Service Details\n"
    exit
}

_get() {
    if [ ! -f $CACHE_DIR/$2 ] || test `find $CACHE_DIR/$2 -mmin +90 -or -size 0c`; then
        echo Fetching $API_URL$1 1>&2
        [ ! -d $CACHE_DIR ] && mkdir $CACHE_DIR
        curl -s -u $USERNAME:$PASSWORD $API_URL$1 > $CACHE_DIR/$2
    fi
    cat $CACHE_DIR/$2
}
export -f _get

_xml_extract(){
    field=$1; shift
    printf "%s" `echo $@ | xmlstarlet sel -t -m "//$field" -v . -n`
}
export -f _xml_extract

getUsage(){
    data=""
    while [ "$data" = "" ]; do
        data=`_get /usage/$serviceID/usage usage.xml`
    done

    _xml_extract $1 $data
}

getServiceDetails(){
    data=`_get /usage/$serviceID/service service-detail.xml`
    
    id=`_xml_extract id $data`
    username=`_xml_extract username $data`
    quota=`_xml_extract quota $data`
    quota_units=`_xml_extract quota/@units $data`
    plan=`_xml_extract plan $data`
    carrier=`_xml_extract carrier $data`
    speed=`_xml_extract speed $data`
    usage_rating=`_xml_extract usage-rating $data`
    rollover=`_xml_extract rollover $data`
    excess_charged=`_xml_extract excess-charged $data`
    excess_shaped=`_xml_extract excess-shaped $data`
    excess_restrict_access=`_xml_extract excess-restrict-access $data`
    plan_interval=`_xml_extract plan-interval $data`
    plan_cost=`_xml_extract plan-cost $data`

    [ "$excess_charged" = "yes" ] && excess="$excess|Charged"
    [ "$excess_shaped" = "yes" ]  && excess="$excess|Shaped"
    [ "$excess_restrict" = "yes" ] && excess="$excess|Restrict"
    excess=`echo $excess|sed 's/^|//'`

    echo "ID:       $id"
    echo "Username: $username"
    echo "Quota:    $quota $quota_units"
    echo "Plan:     $plan"
    echo "Carrier:  $carrier" 
    echo "Speed:    $speed"
    echo "Usage:    $usage_rating"   
    echo "Rollover: $rollover" 
    echo "Interval: $plan_interval"
    echo "Cost:     $plan_cost"
    echo "Excess:   $excess"
}

################################################################################

if [ $# -eq 0 ]; then scriptUsage; fi

serviceID=`_get / service.xml | xmlstarlet sel -t -m '//service' -v . -n`

for arg in $@; do case $arg in
    -u) getUsage traffic; exit 0 ;;
    -q) getUsage @quota;  exit 0 ;;
    -s) getServiceDetails; exit 0;;
    *) scriptUsage ;;
esac; done

################################################################################

