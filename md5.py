#!/usr/bin/env python3
from os import cpu_count
from os.path import isfile
from argparse import ArgumentParser
from hashlib import md5
from concurrent.futures import ProcessPoolExecutor


def parse_args():
    parser = ArgumentParser()
    parser.add_argument('action', choices=['create', 'verify'])
    parser.add_argument('files', nargs='+')
    return parser.parse_args()

def create_checksum(path: str):
    cksum = md5()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(65536), b''):
            cksum.update(block)
    return cksum.hexdigest(), path

def verify_checksum(check: tuple[str, str]):
    result = 'OK' if create_checksum(check[1])[0] == check[0] else 'FAILED'
    return check[1], result


def create(paths: list[str]):
    files = (f for f in paths if isfile(f))
    with ProcessPoolExecutor(max_workers=cpu_count()) as executor:
        for result in executor.map(create_checksum, files):
            print(' '.join(result))

def verify(file: str):
    with open(file) as f:
        lines = f.readlines()
    checks = (line.strip().split(' ', 1) for line in lines if line)
    with ProcessPoolExecutor(max_workers=cpu_count()) as executor:
        for result in executor.map(verify_checksum, checks):
            print(': '.join(result))

def main():
    args = parse_args()
    if args.action == 'create':
        create(args.files)
    elif args.action == 'verify':
        for file in args.files:
            verify(file)

if __name__ == '__main__':
    main()

