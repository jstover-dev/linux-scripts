#!/usr/bin/env python3
# vim:fileencoding=utf-8
import os
import sys
import logging
import fcntl
from argparse import ArgumentParser
from configparser import ConfigParser
from collections import OrderedDict
from pathlib import Path
from subprocess import Popen, CalledProcessError, PIPE, STDOUT

# Example logrotate entry

#/home/me/gdrive-sync.log {
#        size 50M
#        create 644 me me
#        rotate 1
#        notifempty
#        compress
#}



class RCloneTarget(object):
    def __init__(self, source, target,
                 exclude=None,
                 action='copy',
                 dry_run=False,
                 verbosity=0,
                 bwlimit=0):

        if exclude is None:
            exclude = []
        if source.startswith('~'):
            source = str(Path(source).expanduser())
        if target.startswith('~'):
            target = str(Path(target).expanduser())
        self.source = source
        self.target = target
        self.exclude = exclude
        self.action = action
        self.bwlimit = bwlimit
        self.dry_run = dry_run
        self.verbosity = verbosity

        assert action in ('copy', 'sync'), "Only 'copy' and 'sync' are supported for now."

    def __repr__(self):
        return '<RCloneTarget [%s]>' % (" ".join(self.argv),)

    def update(self, values):
        for k, v in values.items():
            if hasattr(self, k) and v is not None:
                setattr(self, k, v)

    @property
    def argv(self):
        _argv = ['rclone']

        if self.verbosity > 0:
            _argv += ['--verbose=' + str(self.verbosity)]

        if self.dry_run:
            _argv += ['--dry-run']

        if self.bwlimit:
            _argv += ['--bwlimit=' + str(self.bwlimit)]

        if self.exclude:
            _argv += ['--exclude={%s}' % (s,) for s in self.exclude]

        _argv += [self.action, self.source, self.target]
        return _argv

    def run(self):
        proc = Popen(self.argv,
                     stdout=PIPE,
                     stderr=STDOUT,
                     universal_newlines=True)
        for stdout_line in iter(proc.stdout.readline, ''):
            yield stdout_line
        proc.stdout.close()
        return_code = proc.wait()
        if return_code:
            raise CalledProcessError(return_code, self.argv)


def xdg_config_path(name):
    home_cfg = Path.home() / '.config'
    try:
        xdg_cfg = Path(os.environ['XDG_CONFIG_HOME']) / name
    except KeyError:
        if home_cfg.exists():
            xdg_cfg = home_cfg / name
        else:
            xdg_cfg = Path.home() / ('.' + str(name))

    xdg_cfg.mkdir(exist_ok=True)
    return xdg_cfg


def parse_list(option_string):
    r""" List options can be parsed by using a | character to separate values
        To input a literal |, escape it with a \ like so: \|
    """
    opt_list = []
    opt = ''
    _escaped = False
    for c in option_string:
        if _escaped:
            opt += c
            _escaped = False
        elif c == '\\':
            _escaped = True
        elif c == '|':
            opt_list += [opt]
            opt = ''
        else:
            opt += c
    if opt:
        opt_list += [opt]
    return opt_list


def read_config(fname):
    fpath = xdg_config_path(Path(__file__).stem) / fname
    parser = ConfigParser()
    parser.read(str(fpath))
    listvars = ['exclude']
    cfg = OrderedDict()
    for section in parser.sections():
        cfg[section] = {}
        for k, v in parser[section].items():
            if k in listvars:
                v = parse_list(v)
            cfg[section][k] = v

    return OrderedDict((k, RCloneTarget(**v)) for k, v in cfg.items())


def parse_args():
    parser = ArgumentParser()
    parser.add_argument('--dry-run', action='store_true', default=None)
    parser.add_argument('--bwlimit', default=None)
    parser.add_argument('--action', default=None)
    parser.add_argument('-v', dest='verbosity', type=int, default=None)
    return parser.parse_args()


def get_logger():
    logger = logging.getLogger('gdrive_sync')
    logger.setLevel(logging.DEBUG)
    formatter = logging.Formatter('%(asctime)s: %(levelname)-6s | %(message)s')

    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(logging.DEBUG)
    #ch.setFormatter(formatter)

    fh = logging.FileHandler(str(Path.home() / 'gdrive-sync.log'))
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(formatter)

    logger.addHandler(ch)
    logger.addHandler(fh)

    return logger


def single_instance(fn):
    pid_file = str(Path.home() / '.gdrive-sync.pid')
    try:
        fp = open(pid_file, 'w')
        try:
            fcntl.lockf(fp, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except IOError:
            return
        fn()
    except KeyboardInterrupt:
        pass
    try:
        os.remove(pid_file)
    except OSError:
        pass


def main():
    args = parse_args()
    targets = read_config('targets.cfg')
    log = get_logger()

    if len(targets) == 0:
        log.warning('No targets found. Create a targets.cfg in your $XDG_CONFIG_HOME (~/.config/gdrive-sync)')
    else:
        log.debug('============================== gdrive-sync ==============================')

    for name, target in targets.items():
        target.update(vars(args))

        log.info(str(target))
        try:
            for output in target.run():
                lines = [line.strip() for line in output.split('\n')]
                for line in lines:
                    if line:
                        log.debug('\t' + line)
        except CalledProcessError as ex:
            log.error(ex)


if __name__ == '__main__':
    single_instance(main)
