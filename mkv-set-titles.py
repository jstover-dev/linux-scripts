#!/usr/bin/env python3
#vim:fileencoding=utf-8
import subprocess
from collections import namedtuple
from pathlib import Path


MOVIES_DIR = Path('/data/movies/')

MOVIE_FORMATS = ['.mp4', '.mkv']


Movie = namedtuple('Movie', 'path title')


class Progress(object):
    def __init__(self):
        self.last_width = 0

    def __call__(self, msg):
        msg = str(msg)
        width = self.last_width
        text = (' ' * width) + ('\b' * width) + msg + ('\b' * len(msg))
        print(text, end='', flush=True)
        self.last_width = len(msg)


def find_movies():
    for item in MOVIES_DIR.glob('*'):
        if item.is_dir():
            for f in item.glob('*.*'):
                if f.suffix in MOVIE_FORMATS:
                    if '-trailer' not in f.name:
                        yield Movie(path=str(f), title=item.name)
                        break


def main():
    progress = Progress()
    n = 0
    updated = 0
    nonzero = 0
    for movie in find_movies():
        n += 1
        progress(n)
        propedit = ['echo', 'mkvpropedit', movie.path,
                '--edit', 'info', '--set', f'title={movie.title}']

        proc = subprocess.run(propedit, capture_output=True)
        if proc.returncode != 0:
            nonzero += 1
            if proc.stdout:
                print('---------- STDOUT ----------\n' + proc.stdout)
            if proc.stderr:
                print('---------- STDERR ----------\n' + proc.stderr)

        else:
            updated += 1

    status = f'Updated {updated} movies OK.'
    if nonzero > 0:
        status += ' {nonzero} movies ended with non-zero exit code'
    else:
        status += ' No errors'


if __name__ == '__main__':
    main()

