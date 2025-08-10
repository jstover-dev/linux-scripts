#!/usr/bin/env python
from enum import Enum
from argparse import ArgumentParser
from pathlib import Path

import pandas


URL = 'https://darthsternie.net/switch-firmwares/'

MD5_OUTPUT_DIR = Path.cwd()


class RegionTables(Enum):
    GLOBAL = 0
    CHINA = 1



TABLE_INDEX = {
    'global': 0,
    'china': 1,
}

URL_COLUMNS = {'MEGA', 'Archive.org'}

def main(url: str = URL, region: str = 'global'):
    if region not in TABLE_INDEX:
        raise ValueError(f'Region must be one of: {TABLE_INDEX.keys()}')

    table = pandas.read_html(url, extract_links='body')[TABLE_INDEX[region]]

    url_columns = list(URL_COLUMNS)
    non_url_columns = list(set(table.columns) - URL_COLUMNS)

    table[non_url_columns] =table[non_url_columns].applymap(lambda x: x[0])
    table[url_columns] = table[url_columns].applymap(lambda x: x[1])

    table = table.rename(columns={'MD5 Hash': 'MD5'})

    breakpoint()

    # Generate MD5 Files in the current directory
    for _, row in table[['Version', 'MD5']].iterrows():
        if not row.MD5:
            continue
        md5_file = Path(MD5_OUTPUT_DIR) / f'{row.Version.strip()}.zip.md5'
        md5_file.write_text(row.MD5)

    #print('\n'.join(table['MEGA']))
    print()


def parse_args():
    parser = ArgumentParser()
    parser.add_argument('--region', '-r', default='global', choices=TABLE_INDEX.keys())
    return parser.parse_args()


if __name__ == '__main__':
    args = parse_args()
    main(url=URL, region=args.region)

