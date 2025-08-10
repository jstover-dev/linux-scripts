#!/usr/bin/env python
#vim:fileencoding=utf-8
import fileinput

BLACK, RED, GREEN, YELLOW, BLUE, MAGENTA, CYAN, WHITE = [f'\033[1;3{x}m' for x in range(8)]
RESET = '\033[0m'

COLOURMAP = (
    ('ERROR', RED),
    ('WARNING', YELLOW),
    ('DEBUG', CYAN),
    ('INFO', BLUE),
)

if __name__ == '__main__':
    for line in fileinput.input():
        for level, colour in COLOURMAP:
            if level in line:
                line = f'{colour}{line}{RESET}'

        print(line, end='', flush=True)

