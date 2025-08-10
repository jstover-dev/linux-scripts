#!/usr/bin/env python3
#vim:fileencoding=utf-8
import os
from datetime import datetime
import pickle

from bs4 import BeautifulSoup
import pandas
import requests

URLS = [
    'https://en.wikipedia.org/wiki/List_of_Nintendo_Switch_games',
    'https://en.wikipedia.org/wiki/List_of_Nintendo_Switch_games_(M%E2%80%93Z)'
]

TABLE_COLUMNS = [
    'Title',
    'Genre(s)',
    'Developer(s)',
    'Publisher(s)',
    'Release Date (JP)',
    'Release Date (NA)',
    'Release Date (PAL)',
]

LIST_COLUMNS = {1, 2, 3}

DATE_COLUMNS = {4, 5, 6}


def http_get(url):
    print(f'GET {url}')
    req = requests.get(url)
    req.raise_for_status()
    return req.text

def convert_date(text):
    text = text.strip()
    if not text or text == 'Unreleased':
        return None
    try:
        return datetime.strptime(text, '%B %d, %Y').date()
    except ValueError:
        return text

def get_games():
    games = []
    for url in URLS:
        html = http_get(url)
        soup = BeautifulSoup(html, features='lxml')

        # first table on the page
        table = soup.find('tbody')

        # skip first 2 header rows
        for row in table.find_all('tr')[2:]:
            # wikipedia uses 'th' for the first column. Use first 7 columns
            columns = row.find_all(['th', 'td'])[:7]

            for c in LIST_COLUMNS:
                elements = columns[c].find_all('li')
                if elements:
                    columns[c] = [e.text.strip() for e in elements]
                else:
                    columns[c] = [columns[c].text.strip()]

            for c in DATE_COLUMNS:
                columns[c] = convert_date(columns[c].text.strip())

            for c in set(range(len(columns))) - (LIST_COLUMNS | DATE_COLUMNS):
                columns[c] = columns[c].text.strip()

            games.append(columns)

    return pandas.DataFrame(data=games,
                            columns=TABLE_COLUMNS)


if __name__ == '__main__':

    #games = get_games()
    #with open('GAMES.pickle', 'wb') as f:
    #    pickle.dump(games, f)
    with open('GAMES.pickle', 'rb') as f:
        games = pickle.load(f)

    breakpoint()


