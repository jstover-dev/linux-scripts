#!/usr/bin/env python2
import os
import json
import urllib2

import youtube_dl

try:
    from local_settings import youtube_offline
except ImportError:
    youtube_offline = {
        'destination': os.path.join(os.path.expanduser("~"), "youtube"),
        'channels': [
            {
                'name': "Red Letter Media",
                'id': "UCrTNhL_yO3tPTdQ5XgmmWjA",
                'playlists': [
                    {'id': "PL34C1F26D03F5F9B8",                 'name': "Half in the Bag"},
#                    {'id': "PLJ_TJFLc25JR3VZ7Xe-cmt4k3bMKBZ5Tm", 'name': "Best of the Worst"},
#                    {'id': "PLJ_TJFLc25JTq_lP-ajxB3OQJnDsK9M0-", 'name': "Previously Recorded"},
                ]
            },
#            {
#                'name': "Escapist",
#                'playlists': [
#                    {'id': "PLJ_TJFLc25JTq_lP-ajxB3OQJnDsK9M0-", 'name': "Zero Punctuation"},
#                    {'id': "PLAbMhAYRuCUgRhWcNEpIT2QmX4zIZNkYb", 'name': "Judging by the Cover"},
#                ]
#            },
#            {
#                'name': "Crash Course",
#                'id':   "UCX6b17PVsYBQ0ip5gyeme-Q"
#            },
        ]
    }

class YoutubeLogger(object):
    def debug(self, msg):
        print(msg)
    def warning(self, msg):
        print(msg)
    def error(self, msg):
        print(msg)
    def __repr__(self):
        return "<{0}:{1}>".format(type(self).__name__, hex(id(self)))


ydl_opts = {
    "format": "bestvideo+bestaudio",
    "merge_output_format": "mkv",
    "continuedl": True,
    "noprogress": True,
    "logger": YoutubeLogger(),
    "download_archive": "archive.list",
    "include_ads": True,
    "writedescription": True,
    "writethumbnail": True,
    "writeinfojson": True,
    "writeannotations": True,
    "skip_download": False
}


def pprint(d, indent=4):
    print("{")
    _spacing = " " * indent
    for (key, value) in sorted(d.items()):
        print("%s%s: %s," % (_spacing, key, value))
    print("}")
    return


def mkdir_p(path):
    import os, errno
    try:
        os.makedirs(path)
        print("MKDIR: {0}".format(path))
    except OSError as e:
        if not os.path.isdir(path) or e.errno != errno.EEXIST:
            raise


def chdir_playlist(playlist_name):
    destination = os.path.join(youtube_offline.get('destination'), playlist_name)
    mkdir_p(destination)
    os.chdir(destination)


# YouTube API playlist search URL
API_PLAYLIST_URL = "https://www.googleapis.com/youtube/v3/playlists"

# kodi account API key
API_KEY = "AIzaSyBmqzqCZYojAx0FIj-xDJd8mcPvHud1UTM"


def all_playlists(channel_id):
    """ generator to retrieve all playlists for a channel, fetches the next page as required"""

    def _extract_snippet(url):
        data = json.load(urllib2.urlopen(url))
        return [ (item['id'], item['snippet']) for item in data['items'] ], data.get('nextPageToken', False)

    url = initial_url = "{0}?part=snippet&channelId={1}&key={2}".format(API_PLAYLIST_URL, channel_id, API_KEY)
    nextPage = True

    while nextPage:
        items, nextPage = _extract_snippet(url)
        for (pid, snippet) in items:
            yield {'name': snippet['title'], 'id': pid}
        url = "{0}&pageToken={1}".format(initial_url, nextPage)


def download_playlist(playlist_id, name):
    print("-" * 79)
    print("Downloading playlist...")
    chdir_playlist(name)
    print("Playlist ID : {0}".format(playlist_id))
    print("Directory   : {0}".format(os.getcwd()))
    with youtube_dl.YoutubeDL(ydl_opts) as ydl:
        ydl.download([playlist_id])


if __name__ == '__main__':
    try:
        print("*** youtube-sync, Joshua Stover 2016")
        print("-" * 79)
        print("youtube-dl options")
        pprint(ydl_opts)
        targets = []

        for channel in youtube_offline['channels']:
            if channel.has_key('playlists'):
                playlists = channel['playlists']
            else:
                playlists = all_playlists(channel['id'])

            for playlist in playlists:
                _name = "{0} - {1}".format(channel['name'], playlist['name'])
                _id = playlist['id']
                targets += [{'name':_name, 'id':_id}]

        for playlist in targets:
            download_playlist(playlist['id'], playlist['name'])

    except KeyboardInterrupt:
        print("-" * 79)
        print("Stopped.")
        exit(1)
