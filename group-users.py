#!/usr/bin/env python
#
# group-users.py
# list all UNIX groups and the users which are members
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

import subprocess

GROUPS = {}

def _process(command):
    return subprocess.Popen(command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)

p = _process('getent passwd')
users = [ x.replace('\n','').split(':') for x in p.stdout.readlines() ]

#G = [ (user[0], _process('id -Gn '+user[0]).stdout.readline().split(' ')) for user in users ]
#for groups in G:
#    print groups[0], [g.replace('\n', '') for g in groups[1]]

for user in users:
    p = _process('id -Gn '+user[0])
    groups = [ g.replace('\n', '') for g in p.stdout.readline().split(' ') ]
    
    for g in groups:
        if g not in GROUPS:
            GROUPS[g] = []
        if user[0] not in GROUPS[g]:
            GROUPS[g].append(user[0])
    
grp_length = len(max(GROUPS, key=len))+4

for group in sorted(GROUPS):
    print '{g:<{fill}}: {u}'.format(g=group, u=GROUPS[group], fill=grp_length)
