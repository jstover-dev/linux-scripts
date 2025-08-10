#!/usr/bin/env python3
import sys
from configparser import ConfigParser
from fnmatch import fnmatch
from argparse import ArgumentParser
from pathlib import Path
from contextlib import contextmanager
from typing import Optional

PUBLIC_READ_WRITE = {
    'public': 'yes',
    'read only': 'no',
}

PUBLIC_READ_ONLY = {
    'public': 'yes',
    'read only': 'yes',
}

# Directories matching these patterns will not be included
BLACKLIST = [
    'home',
    '*-backup',
]

# Anything not listed here will use PUBLIC_READ_ONLY
SHARES = {
    'public': PUBLIC_READ_WRITE
}


@contextmanager
def file_writer(arg: Optional[str] = None):
    if arg is None or arg == '-':
        yield sys.stdout
    else:
        with Path(arg).open('w') as fp:
            yield fp


def parse_args():
    parser = ArgumentParser()
    parser.add_argument('data_dir')
    parser.add_argument('-o', '--outfile', default=file_writer(), type=file_writer)
    return parser.parse_args()


def main():
    args = parse_args()
    conf = ConfigParser()
    for path in Path(args.data_dir).glob('*'):
        real_path = path.resolve()
        if real_path.is_dir() and not any(fnmatch(real_path.name, b) for b in BLACKLIST):
            share_config = SHARES.get(real_path.name, PUBLIC_READ_ONLY)
            conf[real_path.name] = {'path': str(real_path), **share_config}
    with args.outfile as fp:
        conf.write(fp)


if __name__ == '__main__':
    main()
