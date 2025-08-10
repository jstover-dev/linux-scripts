#!/usr/bin/env python
#vim:fileencoding=utf-8
import sys
import json
import textwrap
from datetime import datetime as dt
from pathlib import Path

import requests
from tabulate import tabulate


URL = 'https://digitalapi.auspost.com.au/consignmentapi/v1/consignments'

HEADERS = {
    'api-key': 'nzsET4kyTEOBfkEZZ2ew2OGOby8GwNPa'
}


def http_get(url, tmpfile=None):
    req = requests.get(url, headers=HEADERS)
    req.raise_for_status()
    if tmpfile:
        tmpfile = Path(tmpfile)
        if tmpfile.exists():
            with open(tmpfile) as f:
                return json.load(f)
        else:
            with open(tmpfile, 'w') as f:
                f.write(req.text)
    return req.json()


def get_consignments(consignment_ids):
    q = ','.join(x.strip() for x in consignment_ids)
    cons = http_get(f'{URL}?q={q}')

    for con in cons['consignments']:
        articles = http_get(con['articles']['href'])
        percentage = con['progressPercentage']
        milestone = con['milestone']
        description = textwrap.fill(con['milestoneDescription'] or '', 40)
        estimated = articles['consignment']['estimatedDeliveryOn']
        estimated = dt.fromisoformat(estimated).strftime('%Y-%m-%d @ %H:%M')
        tracking = articles['consignment']['latestTrackingEvent'] or ''
        try:
            location = f'{tracking["location"]} ({tracking["on"]})'
        except KeyError:
            location = str(tracking)

        yield {
            'Consignment': con['code'],
            'Status': f'({percentage}%) {milestone}',
            'Description': description,
            'Location': location,
            'Estimated Delivery': estimated,
        }


if __name__ == '__main__':
    consignments = list(get_consignments(sys.argv[1:]))
    print(tabulate(consignments, tablefmt='fancy_grid', headers='keys'))

