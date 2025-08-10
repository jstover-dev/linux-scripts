#!/usr/bin/env python
from __future__ import print_function
from collections import Counter
import os
import sys
import json
import requests
import argparse

def pretty_print_POST(req):
    print('{}\n{}\n{}\n\n{}'.format(
        '-----------START-----------',
        req.method + ' ' + req.url,
        '\n'.join('{}: {}'.format(k, v) for k, v in req.headers.items()),
        req.body,
    ))


class KodiHTTP(object):
    def __init__(self, hostname, port, username, password):
        self.host = hostname
        self.port = port
        self.auth = (username, password)
        self.session = requests.Session()

    def request(self, method, params=None, id=1):
        if params is None:
            data = {'jsonrpc':'2.0', 'id':id, 'method':method}
        else:
            data = {'jsonrpc':'2.0', 'id':id, 'method':method, 'params': params}

        r = requests.Request(
            method='POST',
            url='http://%s:%d/jsonrpc' % (self.host, self.port),
            headers={'content-type': 'application/json'},
            data=json.dumps(data),
            auth=self.auth)
        return r.prepare()

    def send(self, request, params=None, id=1):
        # Accept method name strings as well as request objects
        if isinstance(request, str):
            request = self.request(request, params, id)

        r = self.session.send(request)
        try:
            response = r.json()
            error = response.get('error', None)
            if error is not None:
                raise ValueError('%s (%s)' % (error['message'], error['code']))

            return response.get('result', None)

        except ValueError as e:
            print('[%r] Error: %s' % (type(e), e.message), file=sys.stderr)
            print('Content Length = %d' % len(r.content), file=sys.stderr)


    def notify(self, message):
        req = self.request('GUI.ShowNotification', params={
            'title': os.path.basename(__file__),
            'image': '/usr/share/icons/python-512.png',
            'message': message})
        pretty_print_POST(req)
        self.send(req)


    @property
    def is_playing(self):
        try:
            return bool(self.send('Player.GetActivePlayers'))
        except requests.exceptions.ConnectionError:
            return False


    def GetMovies(self):
        return self.send('VideoLibrary.GetMovies')





# thank you https://stackoverflow.com/questions/15008758
def str2bool(s):
    s = s.lower()
    if s in ('yes', 'true', 't', 'y', '1'):
        return True
    if s in ('no', 'false', 'f', 'n', '0'):
        return False
    else:
        raise argparse.ArgumentTypeError('Boolean value expected.')


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument('-p', '--playing', type=str2bool, metavar='[y/n]',
        help='Check the current Kodi player status.\n' +
             'If true, exit status will be 1 when kodi IS NOT playing.\n' +
             'If false, exit status will be 1 when kodi IS playing.\n' +
             'true/yes/y/t/1 = true, false/no/n/f/0 = false')
    parser.add_argument('--notify', metavar='STRING',
        help='Shows a GUI notification')
    parser.add_argument('--get-duplicate-movies', dest='get_duplicate_movies', action='store_true')
    return parser.parse_args()


if __name__ == '__main__':

    args = parse_args()
    Kodi = KodiHTTP('htpc.home.catsoup.net', 8080, 'kodi', 'kodi')

    # --playing=[true,false]
    if args.playing is not None:
        if args.playing == Kodi.is_playing:
            exit(0)
        else:
            exit(1)

    if args.get_duplicate_movies:
        movies = Counter([(m['movieid'], m['label']) for m in Kodi.GetMovies()['movies']])
        potentials = [m for m in movies if movies[m] > 1]
        print(potentials)


    if args.notify is not None:
        Kodi.notify(args.notify)

