#!/bin/sh
#
# dynamic-ip-update.sh
# run a command when the externally visible IP address changes
#
# Copyright (c) 2015 Josh Stover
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

COMMON=/scripts/functions.sh
[ -f $COMMON ] && . $COMMON || { echo $COMMON required.; exit 1; }

CACHE=$HOME/.ip_address

if [ $# -lt 1 ]; then
    echo "$0 <command>"
    echo "Run a command if the IP address has changed"
    exit 1
fi

require_cmd get_wan_ip

require_cmd "$@"

[ -f $CACHE ] && PREV_IP=`cat $CACHE`

IP="`get_wan_ip`"; printf "%s" $IP > $CACHE

if [ ! "$IP" = "$PREV_IP" ]; then
    # IP Address has Changed
    logger -s "IPv4 changed from ($PREV_IP) to ($IP), running $@"
    $@
fi

