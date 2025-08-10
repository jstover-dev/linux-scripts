#!/usr/bin/env python3
import os
import sys
import subprocess
import shutil
import getpass
import socket
import smtplib

from pathlib import Path
from functools import wraps
from argparse import ArgumentParser
from email.mime.text import MIMEText

DISKS_PATH = '/media/disk/'

class SmartCtlException(Exception):
    pass


def parse_args():
    parser = ArgumentParser()
    parser.add_argument('-e', '--email')
    parser.add_argument('sc_args', metavar='SC_ARG', nargs='+')
    args = parser.parse_args()
    return args


def send_email(text, address):
    fqdn = socket.getfqdn()
    username = getpass.getuser()
    me = f'{username}@{fqdn}'
    msg = MIMEText(text)
    msg['Subject'] = f'SMART Report for {fqdn}'
    msg['From'] = me
    msg['To'] = address
    smtp = smtplib.SMTP('localhost')
    smtp.sendmail(me, [address], msg.as_string())
    smtp.quit()


def require_exe(name):
    search_dirs = [
        '/bin', '/sbin',
        '/usr/bin', '/usr/sbin',
        '/usr/local/bin', '/usr/local/sbin']

    def search(name):
        for d in search_dirs:
            path = (Path(d) / name).resolve()
            if path.exists():
                return str(path)

    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if 'exe' not in kwargs:
                exe = shutil.which(name)
                if exe is None:
                    exe = search(name)
                    if exe is None:
                        raise SmartCtlException(f'Unable to locate required executable: {name}')
                kwargs['exe'] = exe
            return fn(*args, **kwargs)
        return wrapper
    return decorator


def exe_wrapper(exe_name):
    @require_exe(exe_name)
    def wrapper(*args, exe=None):
        proc = subprocess.run([exe, *args], capture_output=True)
        proc.stdout = proc.stdout.decode('utf-8')
        return proc
    return wrapper


def get_smartctl_info():
    smartctl = find_smartctl()

    def fn(dev):
        return smartctl('-a', dev)
    return fn


def get_smartctl_test():
    smartctl = get_smartctl()

    def fn(dev, type='short'):
        return smartctl('-t', type, dev)
    return fn


def get_device_map():
    """
    Return a function which maps a filesystem path to it's device path
    i.e. /home/mypath -> /dev/sda1
    """
    partitions = {}
    with open('/proc/partitions', 'r') as f:
        for line in f:
            parts = line.rstrip().split()
            if len(parts) != 4:
                continue
            if not parts[3].startswith('sd'):
                continue
            try:
                int(parts[0]), int(parts[1])
            except ValueError:
                continue
            partitions[int(parts[0] + hex(int(parts[1]))[2:], 16)] = '/dev/' + parts[3].rstrip('0123456789')

    def partition_map(path):
        return partitions[os.stat(path).st_dev]

    return partition_map


def main(args):
    device_map = get_device_map()
    smartctl = exe_wrapper('smartctl')

    # Find and sort target directories
    targets = []
    for diskname in os.listdir(DISKS_PATH):
        targets += [os.path.join(DISKS_PATH, diskname)]
    targets = sorted(targets)

    # Run smartctl and save results
    results = {}
    for target in sorted(targets):
        device = device_map(target)
        results[target] = smartctl(*args.sc_args, device)

    # Display / Email Results
    msgtext = ''
    for target, v in results.items():
        msgtext += f'{"=" * 79}\n> {target}\n{v.stdout}\n\n'
    print(msgtext)
    if args.email:
        send_email(msgtext, args.email)

    return 0


if __name__ == '__main__':
    try:
        exit(main(parse_args()))
    except Exception as ex:
        print(ex)
        exit(1)
