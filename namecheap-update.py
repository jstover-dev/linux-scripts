#!/usr/bin/env python
#
# namecheap-update
# update DNS hosts for domains registered through namecheap.com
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

from __future__ import print_function
import urllib2
import sys
import xml.etree.ElementTree as ET


update_url = "dynamicdns.park-your-domain.com/update"


try:
    from local_settings import namecheap_domains
except ImportError:
    namecheap_domains = [{
        'name': 'example.com',
        'password': 'xxxx_apikey_xxxx',
        'hosts': [ 'home', 'host1.home', 'host2' ]
    }]


def num(s):
    try:
        return int(s)
    except ValueError:
        return float(s)


def get_errors(data):
    et = ET.fromstring(data)
    count = num(et.find('ErrCount').text)
    errors = et.find('errors')
    return [ e.text for e in errors ] if errors is not None else []


def get_responses(data):
    et = ET.fromstring(data)
    count = num(et.find('ResponseCount').text)
    responses = et.find('responses')
    return [ ( num(r.find('ResponseNumber').text), r.find('ResponseString').text) for r in responses ] if responses is not None else []



###############################################################################


if __name__ == '__main__':
    
    for domain in namecheap_domains:
        for host in domain['hosts']:
    
            target = "https://{0}?domain={1}&password={2}&host={3}".format(
                update_url, domain['name'], domain['password'], host)
            u = urllib2.urlopen(target)
            
            msg = "{0}: [{1}] {2}::{3}".format( __file__, u.getcode(), domain['name'], host )
            print(msg, file=sys.stderr)

            data = u.read()

            responses = get_responses(data)
            for i, r in responses:
                print("{0}: {1}\n".format(i, r))
            errors = get_errors(data)

            for e in errors:
                print("ERROR: {0}\n".format(e))
 
            if (len(errors) > 0):
                print(u.info())
                print("="*79)
                print(data)
                break

