#!/usr/bin/env python
# vim:fileencoding=utf-8
import feedparser

tags = ['sale', 'holiday']

rss = feedparser.parse('https://blog.jetbrains.com/feed/')
for e in rss.entries:
    for tag in tags:
        if tag in [t['term'].lower() for t in e.tags]:
            print('%s: %s (%s)' % (tag, e.title, e.link))

