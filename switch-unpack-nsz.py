#!/usr/bin/env python3
#vim:fileencoding=utf-8
import sys
import argparse
import colorama
from colorama import Fore, Style, init as colorama_init
from pathlib import Path

def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument('-n', '--dry-run', action='store_true',
        help="Print what would happen, but don't actually do anything")
    parser.add_argument('path', metavar='PATH',
        help="Path to the top-level folder containing all NSZ files")
    return parser.parse_args()

def cprint(msg, colour, **kwargs):
    print(f'{colour}{msg}{Style.RESET_ALL}', **kwargs)

def eprint(msg, **kwargs):
    cprint(msg, Fore.RED, file=sys.stdout, **kwargs)

def rmfile(path):
    if path.exists():
        path.unlink()
        print(f'Removed {path}')

def decompress(*args): pass

def entry_point(fn):
    args = parse_args()
    def decorator():
        try:
            exit(fn(args))
        except Exception as ex:
            eprint(ex)
            exit(1)
        except KeyboardInterrupt:
            exit(255)
    return decorator

@entry_point
def main(args):
    colorama_init()

    # Convert all NSZ files in the path (recursive)
    for nsz in Path(args.path).rglob('*.nsz'):

        if not args.dry_run:
            from nsz.NszDecompressor import decompress

        cprint(f'\n{nsz}', Fore.YELLOW)
        nsp = nsz.with_suffix('.nsp')
        if args.dry_run:
            print(f'(DRY RUN) Convert {nsz} -> {nsp}')
            continue

        # Decompress NSZ to NSP. Delete target file on error
        try:
            print(decompress(nsz, nsz.parent, (dict(), 0)))
        except Exception as ex:
            eprint(ex)
            rmfile(nsp)
            continue
        except KeyboardInterrupt:
            print()
            rmfile(nsp)
            return 255

        # Remove source NSZ
        try:
            nsz.unlink()
            print(f'Removed file: {nsz}')
        except IOError as ex:
            eprint(ex)

    return 0

if __name__ == '__main__':
    main()
