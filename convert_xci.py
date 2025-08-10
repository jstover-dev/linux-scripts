#!/usr/bin/env python3
# vim:fileencoding=utf-8
import sys
import re
from pathlib import Path
from shutil import which, move
from subprocess import Popen, PIPE, CalledProcessError

KEYFILE = str(Path('~/switch.keys').expanduser())

OUT_DIR = Path('/data/switch/Carts-NSP')

NSP_REGEX = re.compile(r'(\w+) NSP:? (\d+): ([0-9a-fA-F]*)\.nsp')


def get_4nxci(keyfile=None):
    path = which('4nxci')
    if path is None:
        raise Exception('Cannot find 4nxci in PATH')

    def quote(s):
        return '"' + s + '"' if ' ' in s else s

    def execute(argv):
        proc = Popen(argv, stdout=PIPE, stderr=PIPE, universal_newlines=True)
        for line in iter(proc.stdout.readline, ""):
            yield line
        proc.stdout.close()
        error = proc.wait()
        stderr = proc.stderr.readlines()
        if stderr:
            print('===== stderr =====')
            print(stderr, file=sys.stderr)
        if error:
            raise CalledProcessError(error, argv)

    def wrapper(*args, **kwargs):
        argv = [path]
        if keyfile is not None:
            argv += ['-k', keyfile]
        for k, v in kwargs.items():
            argv += ['-' + k, v]
        argv += args
        converted_nsps = []
        print('\n> ' + ' '.join((quote(x) for x in argv)))
        for line in execute(argv):
            print('\t' + line, end='')
            m = NSP_REGEX.match(line.strip())
            if m:
                converted_nsps += [(m.group(1), int(m.group(2)), m.group(3))]
        return converted_nsps

    return wrapper


if __name__ == '__main__':
    convert = get_4nxci(keyfile=KEYFILE)

    if not OUT_DIR.exists():
        print('OUTPUT_DIR (' + str(OUT_DIR) + ') does not exist')
        exit(1)

    for xci_path in sys.argv[1:]:

        nsp_path = OUT_DIR / Path(xci_path).stem

        try:
            nsp_path.mkdir()
        except FileExistsError:
            print(str(nsp_path) + ' exists.')
            continue

        nsps = convert(xci_path)
        if not nsps:
            print('Unable to find any NSPs in 4NXCI output')
            exit(1)

        for nsp_type, n, title_id in nsps:
            source = Path(title_id + '.nsp')
            title_id = title_id.upper()
            name = '%s NSP %d (%s).nsp' % (nsp_type, n, title_id)
            target = nsp_path / name

            if target.exists():
                print('NSP already exists, not overwriting (%s) with %s' % (str(target), str(source)))
                continue

            source = str(source)
            target = str(target)
            print('\t%s -> %s' % (source, target))
            move(source, target)
