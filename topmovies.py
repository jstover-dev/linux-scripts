#!/usr/bin/env python
from __future__ import print_function
import sys
import string
import argparse
import subprocess
import requests
import tmdbsimple as tmdb

try:
    from localsettings import topmovies
except ImportError:
    topmovies = {
        'API_KEY': None,
    }

def backend_tmdb(args):
    return tmdb_top_movies(limit=args.limit, skip_pages=args.skip/20)


def backend_imdb(args):
    return imdb_top_movies(limit=args.limit, skip_movies=args.skip)


TOPMOVIES_VERBOSE = False

TOPMOVIES_BACKEND = {
    'tmdb': backend_tmdb,
    'imdb': backend_imdb,
}


def tmdb_top_movies(limit=100, skip_pages=0, **kwargs):
    ''' Fetch the top movies from themoviedb.org

        The download is (always?) done in chunks of 20 movies.
    '''
    movies_api = tmdb.Movies()
    response = movies_api.top_rated()

    found = 0
    for page in range(1 + skip_pages, response['total_pages']):
        response = movies_api.top_rated(page=page, **kwargs)
        for movie in response['results']:
            yield (20 * skip_pages + found, movie)
            found += 1
            if found >= limit:
                return

def imdb_top_movies(limit=100, skip_movies=0, **kwargs):
    ''' Fetch the top movies from IMDB.com
        Screen scrape since it's easier
    '''
    #r = requests.get('https://www.imdb.com/chart/top?ref_=nv_mv_250')
    #html = r.text
    html = open('/tmp/top250.html').read()

    p = subprocess_piped(['pup', '.titleColumn a text{}'])
    titles = p.communicate(input=html)[0].split("\n")

    p = subprocess_piped(['pup', '.titleColumn span text{}'])
    years = p.communicate(input=html)[0].replace('(', '').replace(')', '').split("\n")

    assert len(titles) == len(years), "Parse Error, Different number of titles/years"

    for i, title in enumerate(titles[skip_movies:skip_movies + limit]):
        yield i + 1, {'title': title, 'release_date': years[i]}


def strip_punctuation(s):
    stripped = s.strip(string.whitespace + string.punctuation)
    for c in string.punctuation:
        stripped = stripped.replace(c, '')
    return stripped


def subprocess_piped(argv):
    return subprocess.Popen(
        argv,
        stdout=subprocess.PIPE,
        stdin=subprocess.PIPE,
        stderr=subprocess.STDOUT)


def find_movie(title):
    pargs = ['find-movie', '*'.join([strip_punctuation(s) for s in title.split(' ')])]
    if TOPMOVIES_VERBOSE:
        print(pargs)
    pout = subprocess.check_output(pargs).decode().strip().split('\n')
    return [r.strip() for r in pout if len(r.strip()) > 0]


def parse_args():
    '''Define command line arguments'''
    parser = argparse.ArgumentParser()
    parser.add_argument('-s', '--skip', type=int, default=0)
    parser.add_argument('-n', dest='limit', type=int, default=100)
    parser.add_argument('-v', '--verbose', action='store_true')
    parser.add_argument('-b', '--backend', default='tmdb', choices=TOPMOVIES_BACKEND.keys())
    return parser.parse_args()


def cprint(text, colour='white', bold=False, **kwargs):
    ''' Colour Print '''
    if not sys.stdout.isatty():
        return text
    attr = []
    colourmap = {
        'black': 30,
        'red': 31,
        'green': 32,
        'yellow': 33,
        'blue': 34,
        'magenta': 35,
        'cyan': 36,
        'white': 37,
    }
    if colour in colourmap:
        attr.append(str(colourmap[colour]))
    if bold:
        attr.append('1')
    print('\x1b[%sm%s\x1b[0m' % (';'.join(attr), text), **kwargs)


if __name__ == '__main__':

    argv = parse_args()

    TOPMOVIES_VERBOSE = argv.verbose

    tmdb.API_KEY = topmovies['API_KEY']

    for i, m in TOPMOVIES_BACKEND[argv.backend](argv):
        found_local = find_movie(m['title'])

        msg = '\n%03d\t%s (%s)' % (i+1, m['title'], m['release_date'][:4])

        colour = 'green'
        if len(found_local) < 1:
            colour = 'red'
        cprint(msg, colour)
        print("\t" + "\n\t".join(found_local))

# vim:fileencoding=utf-8
