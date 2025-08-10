#!/usr/bin/env python3
#vim:fileencoding=utf-8
import argparse
import subprocess
from subprocess import PIPE, STDOUT
from pathlib import Path
from pprint import pprint
from colorama import init as colorama_init, Fore, Style

DRY_RUN = False

class Subtitle(object):
    def __init__(self, name, language, filepath, forced=False, default=False):
        self.name = name
        self.language = language
        self.filepath = filepath
        self.flag_forced = 1 if forced else 0
        self.flag_default = 1 if default else 0

    def __repr__(self):
        return f'{self.name:20}:\t{self.filepath}'


class EnglishSubtitle(Subtitle):
    def __init__(self, filepath, sdh=False, forced=False):
        name = 'English'
        if sdh:
            name += ' (SDH)'
        if forced:
            name += ' (Forced)'
        super().__init__(name, 'eng', filepath, forced=forced, default=forced)


def parse_args():
    global DRY_RUN
    parser = argparse.ArgumentParser()
    parser.add_argument('input', type=Path)
    parser.add_argument('-w', '--overwrite', action='store_true')
    parser.add_argument('-P', '--preserve-existing', action='store_true')
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--eng')
    parser.add_argument('--eng-sdh')
    parser.add_argument('--eng-forced')
    args = parser.parse_args()
    if all((arg is None for arg in [args.eng, args.eng_sdh, args.eng_forced])):
        parser.error('At least one subtitle option must be given.')
    DRY_RUN = args.dry_run
    return args


def cprint(msg, colour):
    print(f'{colour}{msg}{Style.RESET_ALL}')


def run(argv):
    global DRY_RUN
    if DRY_RUN:
        cprint('(dry run) $ ' + ' '.join(argv), Fore.YELLOW)
        return 0
    cprint('$ ' + ' '.join(argv), Fore.YELLOW)
    proc = subprocess.Popen(argv, stdout=PIPE, stderr=STDOUT)
    for line in iter(proc.stdout.readline, b''):
        print('    > ' + line.decode(), end='', flush=True)
    proc.wait()
    colour = Fore.GREEN if proc.returncode == 0 else Fore.RED
    cprint(f'Exited with return code {proc.returncode}', colour)
    return proc.returncode


def mkvmerge(infile, subtitles, outfile, preserve_existing=False):
    argv = ['mkvmerge']
    if not preserve_existing:
        argv.append('--no-subtitles')
    argv.append(str(infile))
    argv += [s.filepath for s in subtitles]
    argv += ['-o', str(outfile)]
    return run(argv) == 0


def mkvpropedit(infile, subtitles):
    cmd = ['mkvpropedit', str(infile)]
    for i, subtitle in enumerate(subtitles):
        cmd += [
            '--edit', f'track:s{i + 1}',
            '--set', f'language={subtitle.language}',
            '--set', f'name={subtitle.name}',
            '--set', f'flag-forced={subtitle.flag_forced}',
            '--set', f'flag-default={subtitle.flag_default}',
        ]
    return run(cmd) == 0


def remux(infile, subtitles, overwrite=False, preserve_existing=False):

    subtitles = [s for s in subtitles if s.filepath is not None]
    outfile = infile.with_suffix('.REMUX.mkv')
    if outfile.exists() and not overwrite:
        cprint(f'Output file exists ({infile}). Use -w to overwrite', Fore.YELLOW)
        return 1
    cprint('Subtitles:', Fore.WHITE)
    cprint('\t' + '\n\t'.join(map(str, subtitles)), Fore.WHITE)
    if mkvmerge(infile, subtitles, outfile, preserve_existing=preserve_existing):
        if mkvpropedit(outfile, subtitles):
            return 0
    return 1


if __name__ == '__main__':
    colorama_init()
    args = parse_args()

    # Order specified here is the order that subtitles tracks will be added
    exit(
        remux(
            args.input,
            [
                EnglishSubtitle(args.eng_forced, forced=True),
                EnglishSubtitle(args.eng),
                EnglishSubtitle(args.eng_sdh, sdh=True),
            ],
            overwrite=args.overwrite,
            preserve_existing=args.preserve_existing,
        )
    )
