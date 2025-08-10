#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os

SCAN_DIRS = [
#    ('TV', '/data/tv'),
#    ('Movies', '/data/movies'),
    ('Pixar', '/data/movies-hd/Pixar'),
    ('Dreamworks', '/data/movies-hd/Dreamworks'),
    ('Disney', '/data/movies-hd/Disney'),
    ('Studio Ghibli', '/data/movies-hd/Studio Ghibli'),
]

ARTWORK_TYPES = [
    'banner',
    'clearart',
    'clearlogo',
    'disc',
    'fanart',
    'folder',
    'logo',
    'poster',
    'thumb',
]

ARTWORK_EXTENSIONS = ['.jpg', '.png']

class MediaItem(object):

    @staticmethod
    def FindAll(root):
        for name in os.listdir(root):
            path = os.path.join(root, name)
            if os.path.isdir(path):
                yield MediaItem(name, path)


    def __init__(self, name, path):
        self.name = name
        self.path = path

        self.banner = None
        self.poster = None
        self.fanart = None

        self.items = {t:None for t in ARTWORK_TYPES}
        self._scan()

    def _scan(self):
        for f in os.listdir(self.path):
            name, ext = os.path.splitext(f)

            if ext not in ARTWORK_EXTENSIONS:
                continue

            if name in ARTWORK_TYPES:
                self.items[name] = os.path.join(self.path, f)

    def has_item(self, item_type):
        item = self.items.get(item_type)
        return os.path.exists(item) if item is not None else False

    def __repr__(self):
        return "<MediaItem path={0}>".format(self.path)



class ArtworkScanner(object):

    def __init__(self, name, path):
        self.name = name
        self.path = path
        self.missing = {t:[] for t in ARTWORK_TYPES}
        self.scanned = False

    def scan(self):
        for m in MediaItem.FindAll(self.path):
            for item_type in ARTWORK_TYPES:
                if not m.has_item(item_type):
                    self.missing[item_type] += [m]
        self.scanned = True

    def report(self):
        if not self.scanned:
            self.scan()

        print("="*79)
        print("*** Artwork report: %s (%s)" % (self.name, self.path))
        print("="*79)

        for t in ARTWORK_TYPES:
            miss = len(self.missing[t])
            print("Missing %-15s: %d" % (t, miss))
            if miss > 0:
                print("    " + "\n    ".join([m.name for m in self.missing[t]]))
                print("")



if __name__ == '__main__':
    for name, path in SCAN_DIRS:
        scanner = ArtworkScanner(name, path)
        scanner.report()
