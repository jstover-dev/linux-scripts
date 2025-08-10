#!/usr/bin/env python3
# vim:fileencoding=utf-8
import os
import sys
from fnmatch import fnmatch
from collections import OrderedDict
from argparse import ArgumentParser


STANDARD = OrderedDict([
    ('valid users', '@users'),
    ('force group', '+users'),
    ('create mask', '0644'),
    ('directory mask', '0755'),
    ('write list', '@smbusers'),
])

RESTRICTED = OrderedDict([
    ('valid_users', '@users'),
    ('force group', '+users'),
    ('create mask', '0644'),
    ('directory mask', '0755'),
    ('write list', 'josh'),
])

PUBLIC = OrderedDict([
    ('valid_users', '@users'),
    ('force group', '+users'),
    ('read only', 'no'),
    ('create mask', '0644'),
    ('directory mask', '0755'),
])

GUEST = OrderedDict([
    ('read only', 'no'),
    ('guest ok', 'yes'),
    ('force user', 'nobody'),
])


# Anything not listed here will use STANDARD
SHARES = {
    'movies-hd':    RESTRICTED,
    'public':       PUBLIC,
    'shared':       PUBLIC,
    'PS2':          GUEST,
}

# Directories matching these patterns will not be included
BLACKLIST = [
    'home',
    '*-backup',
]


class OutputWriter(object):
    def __init__(self, fname):
        self.fname = fname
        self.fp = None

    def __enter__(self):
        if self.fname == '-':
            return sys.stdout
        else:
            self.fp = open(self.fname, 'w')
            return self.fp

    def __exit__(self, *args):
        if self.fp:
            self.fp.close()


def parse_args():
    parser = ArgumentParser()
    parser.add_argument('data_dir')
    parser.add_argument('-o', '--outfile', default='-', type=OutputWriter)
    return parser.parse_args()


def find_targets(path):
    """
        Scan path for folders and symlinks. Excludes BLACKLIST matches
    """
    for name in sorted(os.listdir(path)):
        share_path = os.path.realpath(os.path.join(path, name))
        if os.path.isdir(share_path) and not any(fnmatch(name, b) for b in BLACKLIST):
            yield name, share_path

def config_block(target):
    """
        Return the SMB configuration block for a given target name
    """
    name, path = target
    opts = SHARES.get(name, STANDARD)
    opts['path'] = path
    opts.move_to_end('path', last=False)
    opts = ''.join((f'\t{k} = {v}\n' for k, v in opts.items()))
    return f'''[{name}]\n{opts}'''


def main():
    args = parse_args()
    with args.outfile as out:
        out.write('\n'.join(map(config_block, find_targets(args.data_dir))))

if __name__ == '__main__':
    main()

