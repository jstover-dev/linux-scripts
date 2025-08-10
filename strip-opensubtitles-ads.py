#!/usr/bin/env python3
#vim:fileencoding=utf-8
from functools import reduce
from pathlib import Path
from shutil import copy
from tempfile import TemporaryDirectory
from argparse import ArgumentParser
from typing import List
import srt


def flow(*args):
    if not args:
        return lambda x: x
    return reduce(lambda acc, fn: fn if acc is None else lambda x: fn(acc(x)),
                  args, None)


def subtitle_filter(subs: List[srt.Subtitle]):
    for sub in subs:
        content = sub.content.lower()
        if 'opensubtitle' in content:
            print(f'>----> Striping Sub #{sub.index}: {repr(sub.content)}')
        else:
            yield sub


def strip_ads(path: Path) -> str:
    return flow(srt.parse, subtitle_filter, srt.compose)(path.read_text())


def parse_args():
    parser = ArgumentParser()
    parser.add_argument('files', nargs='+', type=Path)
    return parser.parse_args()


if __name__ == '__main__':
    args = parse_args()

    with TemporaryDirectory() as tempdir:
        tempdir = Path(tempdir)

        for path in args.files:
            path: Path
            if not path.is_file():
                continue

            print(f'\n{path}')
            bytes_in = len(path.read_bytes())

            data = strip_ads(path)

            outfile = tempdir / path.name
            with outfile.open('w') as out:
                out.write(data)
            bytes_out = len(outfile.read_bytes())

            if bytes_in == bytes_out:
                print('No changes')

            else:
                response = input('Overwrite with these lines removed? [y/N] ')
                if response.lower() == 'y':
                    copy(outfile, path)

                print(f'IN : {bytes_in}')
                print(f'OUT: {bytes_out}')

