#!/usr/bin/env python
import os
import re

MUSIC_DIR = "/data/music-lossless/"

FORMAT_REGEX = re.compile("(.*)\[(.*)\]$")

if __name__ == '__main__':

    albums = {}

    for artist in os.listdir(MUSIC_DIR):
        for album in os.listdir(os.path.join(MUSIC_DIR, artist)):

            match = FORMAT_REGEX.match(album)
            if match:
                a = match.group(1)
                fmt = match.group(2)
                if fmt not in albums:
                    albums[fmt] = []
                albums[fmt].append("%s - %s" % (artist, a))

    for fmt, albs in albums.items():
        print("%-20s%d" % (fmt, len(albums)))
        for a in albs:
            print("\t%s" % a)
        print("")
