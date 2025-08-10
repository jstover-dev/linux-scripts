#!/bin/bash
#
# probe-host
# probe a network host for open port information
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

PROBE_OPTIONS="-P0 -T4 -O -sF -vv"

NMAP=$(command -v nmap)

if [ "$NMAP" = "" ]; then echo >&2 "nmap is required, but could not be found.  Aborting."; exit 1; fi
if [ $# -lt 1 -o $# -gt 2 ]; then echo >&2 "$0 [target]"; echo >&2 "Scan network [target] for running network services"; exit 2; fi


TARGET=$1; shift
LOG=$1; shift

echo ${NMAP} ${PROBE_OPTIONS} ${TARGET} -oA ${LOG}

