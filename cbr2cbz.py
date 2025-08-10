#!/usr/bin/env python3
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import contextmanager
from typing import ContextManager
from subprocess import run, DEVNULL
from shutil import make_archive

@contextmanager
def chdir(path: Path):
    cd = os.getcwd()
    os.chdir(path)
    yield
    os.chdir(cd)


def convert(cbr_file: Path, target: Path = None):

    if target is None:
        target = cbr_file.with_suffix('.cbz')

    if target.exists():
        print(f'[SKIP] {target} exists')
        return 1

    with TemporaryDirectory() as temp:
        with chdir(temp):
            run(['unrar', 'x', str(cbr_file)], stdout=DEVNULL)
            make_archive(str(target.with_suffix('')), 'zip')
            target.with_suffix('.zip').rename(target)
    print(f'[CREATED] {target}')


if __name__ == '__main__':
    main(Path(sys.argv[1]))


