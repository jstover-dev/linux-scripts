#!/usr/bin/env python
# vim:fileencoding=utf-8
import requests
import time
from datetime import datetime

KIMSUFI_IDS = [
    '1801sk12',
    '1801sk13',
]

KIMSUFI_URL = 'https://ca.ovh.com/engine/api/dedicated/server/availabilities?country=we'

def check_available(kimsufi_ids):
    r = requests.get(KIMSUFI_URL)
    availability = {k: [] for k in kimsufi_ids}
    servers = [s for s in r.json() if s['hardware'] in kimsufi_ids]
    for server in servers:
        for dc in server['datacenters']:
            if dc['availability'] == 'available':
                availability[server['hardware']].append(str(dc['datacenter']))
    for hardware, locations in availability.items():
        if len(locations) > 0:
            print('Found available hardware (%s) in %d locations: %s' % (
                hardware, len(locations), locations))


if __name__ == '__main__':
    while True:
        print('[%s]' % datetime.now())
        check_available(KIMSUFI_IDS)
        time.sleep(10)

