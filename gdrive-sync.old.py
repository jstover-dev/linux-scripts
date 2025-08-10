#!/usr/bin/env python
# vim:fileencoding=utf-8
import yaml
from argparse import ArgumentParser
from collections import namedtuple
from subprocess import Popen, CalledProcessError, PIPE


class RCloneTarget(object):
    def __init__(self, localpath, remotepath,
                 exclude=[],
                 action='copy',
                 dry_run=False,
                 verbosity=0,
                 bwlimit=None):

        self.localpath = localpath
        self.remotepath = remotepath
        self.exclude = exclude
        self.action = action
        self.bwlimit = bwlimit
        self.dry_run = dry_run
        self.verbosity = verbosity

    @property
    def argv(self):
        _argv = ['rclone']

        if self.verbosity > 0:
            _argv += ['--verbose=%d' % self.verbosity]

        if self.dry_run:
            _argv += ['--dry-run']

        if self.bwlimit is not None:
            _argv += ['--bwlimit=%s' % self.bwlimit]

        if self.exclude:
            _argv += ['--exclude=%s' % s for s in self.exclude]

        _argv += [self.action, self.localpath, self.remotepath]
        return _argv

    def run(self):
        proc = Popen(self.argv, stdout=PIPE, universal_newlines=True)
        for stdout_line in iter(proc.stdout.readline, ''):
            yield stdout_line
        proc.stdout.close()
        return_code = proc.wait()
        if return_code:
            raise CalledProcessError(return_code, cmd)

def parse_args():
    parser = ArgumentParser()
    parser.add_argument('--bwlimit', default=None)
    parser.add_argument('--action', default='copy')
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('-v', dest='verbosity', type=int, default=0)
    return parser.parse_args()

TARGETS = [
    [
    RCloneTarget(
        localpath='/home/rt/complete/movie',
        remotepath='gdrive:seed/privatehd-movies',
        exclude=['Plex Versions/**'],
    ),
    RCloneTarget(
        localpath='/home/rt/complete/books',
        remotepath='gdrive:seed/books',
    ),
    ],[
    RCloneTarget(
        localpath='/home/rt/complete/tv-seasons',
        remotepath='gdrive:seed/privatehd-tv',
        action='sync',
    ),
    ]
]

if __name__ == '__main__':

    with open('gdrive-sync.yaml', 'w') as f:
        yaml.dump(TARGETS, f)

    exit(1)

    args = parse_args()

    for target in TARGETS:
        target.bwlimit = args.bwlimit
        target.action = args.action
        target.dry_run = args.dry_run
        target.verbosity = args.verbosity

        print(target.argv)
#        for line in target.run():
#            print(line)

