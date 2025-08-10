#!/usr/bin/env python
# vim:fileencoding=utf-8
import requests
from requests.exceptions import RequestException

try:
    from localsettings import http_status_checker
except ImportError:
    http_status_checker = {
        'sites': []
    }


def main():
    for site in http_status_checker['sites']:
        try:
            r = requests.head(site, timeout=5)
            status = r.status_code
        except RequestException as ex:
            status = ex.message
            print(ex)
            print(ex.request.__dict__)

        print('%s -> %s' % (site, status))



if __name__ == '__main__':
    main()
