#!/usr/bin/env python3
#vim:fileencoding=utf-8
import os
import re
import math
import shutil
import subprocess

from pathlib import Path
from typing import Iterator

BLKID_PARSE_RE = re.compile(r'(?:\s([A-Z_]*)=\"([^\"]*)\")')


def standard_paths() -> Iterator[Path]:
    usr = Path('/usr')
    local = Path('/local')
    bins = [Path('/bin'), Path('/sbin')]
    for p in bins:
        yield p
        yield usr / p
        yield usr / local / p


def find_executable(name):
    cmd = shutil.which(name)
    if cmd:
        return Path(cmd).resolve()
    for path in standard_paths():
        cmd = path / name
        if cmd.is_file and os.access(cmd, os.X_OK):
            return cmd.resolve()


def run_command(command):
    if isinstance(command, str):
        command = str(find_executable(command))
    #print(f'> {command}')
    return subprocess.run(command,
                          stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE,
                          universal_newlines=True)


class Disk(object):
    def __init__(self, name):
        self._name = name
        self.type = None
        self.uuid = None
        self.partuuid = None
        self.mount = None
        self.size = None

    @property
    def name(self): return self._name

    def __repr__(self):
        return f'Disk("{self.name}")'

    def __str__(self):
        out = [self._name]
        keys = sorted(self.__dict__.keys())
        for key in keys:
            if key.startswith('_'):
                continue
            value = self.__getattribute__(key)

            if key == 'size':
                value = f'{value} ({human_readable(value)})'
            out.append(f'\t{key}: {value}')
        return '\n'.join(out)


def getsize(device):
    proc = run_command(['lsblk', '-ndb', '-oSIZE', device])
    if proc.returncode == 0:
        return int(proc.stdout.strip())


def human_readable(n):
    if n == 0:
        return '0B'
    suffix = ('B', 'KB', 'MB', 'GB', 'TB', 'PB', 'EB', 'ZB', 'YB')
    i = int(math.floor(math.log(n, 1000)))
    p = math.pow(1000, i)
    s = round(n / p, 2)
    return f'{s} {suffix[i]}'


def find_disks():
    disks = {}
    proc = run_command('blkid')
    for line in proc.stdout.split('\n'):
        name = line.split(':', 1)[0]
        if name.startswith('/dev/sd'):
            disk = Disk(name)
            for attr in BLKID_PARSE_RE.findall(line):
                attr_name = attr[0].lower()
                if attr_name in disk.__dict__:
                    disk.__setattr__(attr_name, attr[1])

            disk.size = getsize(name)

            disks[disk.name] = disk

    with open('/proc/mounts') as f:
        mounts = f.readlines()

    for line in mounts:
        mount = line.split(' ', 2)[:2]
        try:
            disks[mount[0]].mount = mount[1]
        except KeyError:
            continue

    return disks.values()


def main():
    disks = sorted(find_disks(), key=lambda x: x.mount or 'Z')
    for disk in disks:
        print(f'{disk}\n')


if __name__ == '__main__':
    main()


