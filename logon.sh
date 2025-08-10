#!/bin/sh
#
# logon
# display system storage stats
#
# Copyright (c) 2013 Josh Stover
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

ECHO="echo -n"

_spacer(){ ${ECHO} "\n"; }

_hr(){ ${ECHO} "-------------------------------------------------------------------------------\n"; _spacer; }

_date(){ ${ECHO} "$(date) [$(uname -nro)]\n"; }

_diskinfo(){ diskinfo; _spacer; }

_ls(){
    DISKS=`mount | grep -v '/mnt/disk' | sed -n '/\/disk\/.\s/p' | sed 's/\/.*disk\//\/disk\//g;s/\stype.*//p' | uniq`
    for disk in $DISKS; do
        echo $disk
        ls --color='always' --hide='lost+found' $disk
        _spacer
    done
	if [ -d /nas/Shares ]; then
	    echo /nas/Shares
	    ls --color='always' --hide='*CLOUDBOX-HELP.url' /nas/Shares
	    _spacer
	fi
}

_data_check(){
    if [ `data-check list fail | grep '' -c` -gt 0 ]; then
        _hr
        echo 'The following files have changed!'
        data-check list fail | sed 's/^\[FAIL] /\t/g'
        _spacer
    fi
}

###############################################################################

clear
_date
_hr
_diskinfo

if [ "`hostname`" = "server1" ]; then
	_hr
	_ls
	_data_check
fi

