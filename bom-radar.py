#!/usr/bin/env python
# vim:fileencoding=utf-8
import os
import errno
import argparse


BOM_RADARS = {
    'cairns': 'IDR192',
    'grafton': 'IDR281',
}

META_LOCATIONS = ['all', 'national']

DOWNLOAD_DIR_DEFAULT = os.path.expanduser("~/Downloads/BOM_Radar")

BOM_URLS = {
    'national': 'http://www.bom.gov.au/products/national_radar_sat.shtml',
    'single': 'http://www.bom.gov.au/products/%s.shtml',
}



def parse_args():
    parser = argparse.ArgumentParser(description='Download the current radar image from BOM')
    parser.add_argument(
        '-d', dest='outdir', default=DOWNLOAD_DIR_DEFAULT,
        help='Directory where radar images will be saved')
    parser.add_argument(
        dest='location',
        choices=META_LOCATIONS + sorted(BOM_RADARS.keys()),
        help="Radar location to use for download")
    return parser.parse_args()



def mkdir_p(path):
    ''' Create directory recursively, equivilant to the command `mkdir -p`'''
    try:
        print('Creating %s ...' % path)
        os.makedirs(path, mode=0o755)
    except OSError as e:
        if e.errno != errno.EEXIST:
            raise



def download_radar_image(location, outdir):
    dest = os.path.join(outdir, location)
    mkdir_p(dest)

    if location == 'national':
        url = BOM_URLS['national']
    else:
        url = BOM_URLS['single'] % (BOM_RADARS[location],)

    # Time to download
    print('Fetching %s ...' % url)
    pass



if __name__ == '__main__':
    args = parse_args()

    if args.location == 'all':
        for location in ['national'] + sorted(BOM_RADARS.keys()):
            download_radar_image(location, args.outdir)
    else:
        download_radar_image(args.location, args.outdir)


