#!/usr/bin/env python
# vim:fileencoding=utf-8
import os
import argparse


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument('-H', '--homedir', action='store_true')
    parser.add_argument('-u', '--username', action='store_true')
    return parser.parse_args()


def read_passwd():
    return [s.split(':') for s in open('/etc/passwd').readlines()]


def homedir_exists(row):
    return os.path.exists(row[-2])

if __name__ == '__main__':
    args = parse_args()
    passwd = read_passwd()

    if args.homedir:
        for homedir in sorted(set(row[-2] for row in passwd if homedir_exists(row))):
            print(homedir)

    if args.username:
        for username in sorted(row[0] for row in passwd):
            print(username)
