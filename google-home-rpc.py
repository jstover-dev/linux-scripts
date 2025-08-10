#!/usr/bin/env python3
# vim:fileencoding=utf-8
import sys
import argparse
import requests
import colorama
from colorama import Fore, Style


URLS = {
    'reboot': {
        'path': '/setup/reboot',
        'data': {'params': 'now'},
    },
    'speedtest': {
        'path': '/setup/test_internet_download_speed',
        'data': {'url': 'https://storage.googleapis.com/reliability-speedtest/random.txt'},
    },
    'ssdp_info': {
        'path': '/ssdp/device-desc.xml',
    },
    'eureka_info': {
        'path': '/setup/eureka_info',
    },
    'wlan_list': {
        'path': '/setup/configured_networks',
    },
    'wlan_reset': {
        'path': '/setup/forget_wifi',
        'data': {'wpa_id': 0}
    },
}


class ArgumentParser(argparse.ArgumentParser):
    def __init__(self):
        super().__init__()

        actions = self.add_argument_group('Actions')

        actions.add_argument(
            '-r', '--reboot', action='store_true',
            help='Reboot the target device')

        actions.add_argument(
            '-i', '--info', action='store_true',
            help='Get SSDP and Eureka information from target device')

        actions.add_argument(
            '-s', '--speedtest', action='store_true',
            help='Perform a speedtest on the target device')

        self.add_argument(
            'target', metavar='TARGET',
            help='IP/Host of the target device. \'*\' targets the whole network')

        self.add_argument(
            '-v', '--verbose', action='store_true',
            help='Noisier output')

    @classmethod
    def parse_args(cls, *args, **kwargs):
        C = cls()
        parsed = super(cls, C).parse_args(*args, **kwargs)
        if not (parsed.reboot or parsed.info or parsed.speedtest):
            C.error("At least one action must be specified")
        return parsed

    def error(self, message):
        self.print_help(sys.stderr)
        self.exit(2, '\n%s: error: %s\n' % (self.prog, message))


def do_action(target, action):
    path = URLS[action]['path'].strip('/')
    data = URLS[action].get('data', None)
    url = 'http://%s:8008/%s' % (target, path)

    try:
        if data is not None:
            headers = {'Content-Type': 'application/json'}
            req = requests.post(url, data=data, headers=headers)
        else:
            req = requests.get(url)
        print(req)
        print(f'[{Fore.GREEN}{Style.BRIGHT}✓{Style.RESET_ALL}] %s' % url)
    except requests.exceptions.RequestException as e:
        print(f'[{Fore.RED}{Style.BRIGHT}✗{Style.RESET_ALL}] %s (%s)' % (url, e.request.method))


def print_args(args):
    print("{")
    for item in args.__dict__.items():
        print("  %-12s: %s" % item)
    print("}")


if __name__ == '__main__':
    colorama.init()

    ARGS = ArgumentParser.parse_args()
    if ARGS.verbose:
        print_args(ARGS)

    if ARGS.target == '*':
        raise Exception("Network target (*) not yet implemented :(")

    TARGETS = [ARGS.target]

    for target in TARGETS:
        if ARGS.info:
            do_action(target, 'ssdp_info')
            do_action(target, 'eureka_info')
        if ARGS.speedtest:
            do_action(target, 'speedtest')
        if ARGS.reboot:
            do_action(target, 'reboot')

    colorama.deinit()
