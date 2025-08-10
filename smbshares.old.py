#!/usr/bin/env python
# vim:fileencoding=utf-8
from __future__ import print_function
import os
import sys
import argparse
from collections import OrderedDict


conf_common = OrderedDict([
    ('valid users', '@users'),
    ('force group', '+users'),
])

conf_public = OrderedDict([
    ('read only', 'no'),
    ('create mask', '0664'),
    ('directory mask', '0775'),
])

conf_public_group = OrderedDict([
    ('create mask', '0664'),
    ('directory mask', '0775'),
    ('write list', '@users')
])

conf_private_group = OrderedDict([
    ('create mask', '0644'),
    ('directory mask', '0755'),
    ('write list', '@smbusers'),
])

conf_read_only = OrderedDict([
    ('read list', '@users'),
])

conf_admin = OrderedDict([
    ('write list', 'josh'),
])

conf_default = conf_private_group

_shares = {
    'public': ['public', 'shared'],
    'public_group': ['kids'],
    'private_group': [],
    'read_only': ['tv'],
    'admin': ['movies-hd']
}

excluded = [ 'home', 'tv-backup' ]


def get_share_paths(shares_dir):
    for name in sorted(os.listdir(shares_dir)):
        path = os.path.realpath(os.path.join(shares_dir, name))
        if os.path.isdir(path) and not name in excluded:
            yield name, path


def print_smb_option(key, value, file=sys.stdout):
    print("\t%s = %s" % (key, value), file=file)


def get_smb_options(name):
    options = conf_common.copy()

    if name in _shares['public']:
        options.update(conf_public)

    elif name in _shares['public_group']:
        options.update(conf_public_group)

    elif name in _shares['private_group']:
        options.update(conf_private_group)

    elif name in _shares['read_only']:
        options.update(conf_read_only)

    elif name in _shares['admin']:
        options.update(conf_admin)

    else:
        options.update(conf_default)

    return options
    for param in options:
        print_smb_option(param, options[param])


def generate_smb_conf(shares_dir, conf):
    print("Writing %s ..." % conf.name )
    option_format = "\t%s = %s\n"

    for name, path in get_share_paths(shares_dir):
        conf.write("[%s]\n" % name)
        conf.write(option_format % ("path", path))
        for param, value in get_smb_options(name).items():
            conf.write(option_format % (param, value))
        conf.write("\n")


if __name__ == '__main__':

    parser = argparse.ArgumentParser(description='Samba configuration generator')
    parser.add_argument('-o', dest='outfile', metavar='FILE', required=True)
    parser.add_argument('-d', dest='shares_dir', metavar='DIR', required=True)
    args = parser.parse_args()

    if args.outfile is not None:
        if args.outfile == '-':
            generate_smb_conf(args.shares_dir, sys.stdout)
        else:
            with open(args.outfile, 'w') as f:
                generate_smb_conf(args.shares_dir, f)
