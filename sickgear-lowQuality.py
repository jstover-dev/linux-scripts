#!/usr/bin/env python3
# vim:fileencoding=utf-8
from collections import namedtuple
from colorama import init as colorama_init, Fore, Style
from tabulate import tabulate
import requests

SG_PROTOCOL = 'http'
SG_HOST = 'localhost'
SG_PORT = 8081
SG_APIKEY = 'c328f944f0542430de839a176f7b05ca'

SG_URLBASE = f'{SG_PROTOCOL}://{SG_HOST}:{SG_PORT}/api/{SG_APIKEY}'

Show = namedtuple('Show', 'name quality missing lq')

clear_line = ('\b' * 80) + (' ' * 80) + ('\b' * 80)


class ApiException(Exception): pass

def print_exception(ex):
    print(f'{Fore.RED}{ex}{Style.RESET_ALL}')

def print_line(msg=''):
    print(clear_line + msg, end='', flush=True)

def api_query(cmd, **parameters):
    parameters['cmd'] = cmd
    params = '&'.join(f'{k}={parameters[k]}' for k in parameters)
    url = f'{SG_URLBASE}?{params}'
    r = requests.get(url)
    r.raise_for_status()
    data = r.json()
    if data['result'] != 'success':
        raise ApiException(f'{data["message"]} ({url})')
    return data['data']


def simplify_quality(quality):
    quality = quality.lower()
    for q in ['2160p', '1080p', '720p', 'Custom', 'SD']:
        if q.lower() in quality:
            return q
    return quality


def get_shows():
    print('Finding Shows...')
    shows = api_query('sg.shows')
    complete_shows = 0

    show_counter = 0
    total_shows = len(shows.keys())

    print('Scanning episode qualities...')
    for showid, show in shows.items():

        show_counter += 1
        print_line(f'{show_counter} / {total_shows}')

        show_quality = simplify_quality(show['quality'])

        # can't deal with custom quality yet
        if show_quality == 'Custom':
            continue

        seasons = api_query('sg.show.seasons', indexer=show['indexer'], indexerid=show['indexerid'])

        data = {
            'name': show['show_name'],
            'quality': show_quality,
            'missing': 0,
            'lq': 0,
        }

        for season_number in seasons.keys():
            if season_number == '0':
                continue

            season = seasons[season_number]
            for episode in season.values():
                status = episode['status'].lower()
                episode_quality = simplify_quality(episode['quality'])

                if status == 'unaired':
                    continue

                elif status != 'downloaded':
                    data['missing'] += 1

                elif episode_quality != show_quality:
                    data['lq'] += 1

        if data['missing'] + data['lq'] > 0:
            yield Show(**data)
        else:
            complete_shows += 1

    print_line()

if __name__ == '__main__':
    colorama_init()

    try:
        shows = sorted(get_shows(), key=lambda e: e.name)
        print(tabulate(shows, headers='keys', tablefmt='fancy_grid'))

    except ApiException as ex:
        print_exception(ex)
        exit(1)
