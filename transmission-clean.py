#!/usr/bin/env python
#
# transmission-clean.py
# remove torrents from a remote transmission instance
#
# Copyright (c) 2015 Josh Stover
###############################################################################

from __future__ import print_function

import os
import sys

from shutil import rmtree
from datetime import date
from collections import namedtuple
from tempfile import gettempdir
from transmissionrpc import Client
from transmissionrpc.error import TransmissionError, HTTPHandlerError


def _stderr(*objs):
    print(__file__+':', *objs, file=sys.stderr)

try:
    from local_settings import transmission_daemons
except ImportError, e:
    _stderr("{0}, using script defaults".format(e))
    transmission_daemons = [{
        'enabled': True,
        'host': 'localhost',
        'port': 9091,
        #'user': "transmission",
        #'password': "transmission",
        #'protocol': "http",
        #'rpc_path': "/transmission/rpc"
        'local_path': os.path.join(os.path.expanduser("~"), "Downloads")
    }]


""" LocalCopy holds stats on the local data"""
LocalCopy = namedtuple('Local', 'path exists size')

TorrentStat = namedtuple('Torrent', 'name totalSize age')


""" omgwtf are you doing? """
if sys.version_info >= (2, 7, 9):
    import ssl
    ssl._create_default_https_context = ssl._create_unverified_context


def local_stat(torrent, download_path):
    """get local copy stats. returns a LocalCopy object"""
    try:
        local_path = os.path.join(download_path, torrent.name)
        if os.path.isfile(local_path):
            local_size = os.path.getsize(local_path)
        else:
            local_size = 0
            for dirpath, dirs, files in os.walk(local_path):
                local_size += sum([ os.path.getsize(os.path.join(dirpath, f)) for f in files ])

        return LocalCopy(path=local_path, exists=os.path.exists(local_path), size=local_size)
    except OSError:
        return LocalCopy(path=local_path, exists=False, size=0)


def tc_connect(daemon):
    """ connect to a daemon and return a transmissionrpc.Client object"""
    d_user = daemon['user'] if 'user' in daemon else None
    d_pass = daemon['password'] if 'password' in daemon else None
    d_port = daemon['port'] if 'port' in daemon else 9091
    d_addr = "{0}://{1}:{2}{3}".format(
        daemon['protocol'] if 'protocol' in daemon else 'http',
        daemon['host'],
        daemon['port'],
        daemon['rpc_path'] if 'rpc_path' in daemon else '/transmission/rpc'
    )
    try:    
        return Client(address=d_addr, port=d_port, user=d_user, password=d_pass)
    except TransmissionError,e:
        raise e
        if isinstance(e.original, HTTPHandlerError):
            _stderr("{0} ({1})".format(e.original, d_addr))
        else:
            _stderr("{0}".format(e))
        return None                
    

def remove_torrents(tc, daemon):
    """remove completed torrents from a torrent client, return removed count"""
    torrent_list = [ (t, local_stat(t, daemon['local_path'])) for t in tc.get_torrents() ]
    removed,ignored = [],[]
    today = date.today()
    for torrent, local in torrent_list:

        if torrent.percentDone==1.0:
            age = today - date.fromtimestamp(torrent.doneDate)
            #print("")
            #print({'torrent': torrent.name, 'totalSize':torrent.totalSize})
            #print(TorrentStat(name=torrent.name, totalSize=torrent.totalSize, age=age.days))
            #print("TotalSize=%s"%torrent.totalSize)
            #print(local)
            if age.days >=14 and local.exists and local.size >= torrent.totalSize:
                try:
                    rmtree(local.path)
                    print("[deleted] %s"%local.path)
                    tc.remove_torrent(torrent.hashString, delete_data=True)
                except OSError, e:
                    print(">>> Error removing file: %s"%e)
                removed += [torrent]
                continue
        ignored += [torrent]

    return removed,ignored


def get_transmission_instance():
    """retrieve the next enabled transmission client from settings"""
    for d in transmission_daemons:
        if d['enabled']:
            tc = tc_connect(d)
            if tc is not None: yield (d, tc)



if __name__ == '__main__':

    for daemon, tc in get_transmission_instance():

        print("="*79)
        print("{0}:{1}".format(daemon['host'], daemon['port']))
        print("="*79)

        removed, ignored = remove_torrents(tc, daemon)

        print("Ignored ({0})".format(len(ignored)))
        for t in ignored:
            print("\t{0}".format(t.name))
        
        print("Removed ({0})".format(len(removed)))
        for t in removed:
            print("\t{0}".format(t.name))
        
        print()


