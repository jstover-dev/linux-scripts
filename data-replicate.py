#!/usr/bin/env python3
# vim:fileencoding=utf-8
import os
import errno
import subprocess

try:
    from localsettings import data_replicate_conf as config
except ImportError:
    config = {
        'targets': []
    }




class ReplicationTarget(object):

    RSYNC_ARGV = ('/usr/bin/rsync', '-vra', '--partial', '--delete')

    def __init__(self, target):
        self.config = target
        self.enabled = target.get('enabled', True)
        try:
            self.name = target['name']
            self.source = os.path.join(os.path.realpath(target['source']), '')
            self.destination = os.path.join(os.path.realpath(target['destination']), '')

        except KeyError as e:
            self.disable('Mandatory field missing from target configuration: %s' % e)

    def replicate(self):
        print('WARNING: DRY RUN')
        _argv = self.RSYNC_ARGV + (self.source, self.destination)
        print(_argv)
        #subprocess.run(self.RSYNC_ARGV + (self.source, self.destination))

    def disable(self, msg):
        print('WARNING: %s, replication target will be disabled' % msg)
        self.enabled = False


    def verify_paths(self):
        if not self.path_mounted(self.source):
            self.disable('Source path is not mounted (%s)' % self.source)
        if not self.path_mounted(self.destination):
            self.disable('Desination path is not mounted (%s)' % self.destination)

    @staticmethod
    def path_mounted(path):
        try:
            os.stat(path)
            return True
        except OSError as e:
            if e.errno == errno.ENOENT:
                return False
            raise




if __name__ == '__main__':

    targets = [ReplicationTarget(t) for t in config.get('targets', [])]

    for target in targets:
        #target.verify_paths()

        if not target.enabled:
            continue

        print()
        print(target.config)

        target.replicate()

