#!/usr/bin/env python3
# vim:fileencoding=utf-8
import sys
import os
import errno
import hashlib
import subprocess
import requests

UPDATE_INDEX_URL = 'https://plex.tv/pms/downloads/5.json'

PLATFORM = 'Linux'

BUILD = 'linux-x86_64'

DISTRO = 'debian'

DOWNLOAD_TARGET = '~/Downloads/plexupdate.deb'

UPDATE_COMMAND = ['sudo', 'dpkg', '-i']

POST_UPDATE_COMMAND = ['sudo', 'systemctl', 'restart', 'plexmediaserver']


class ErrorCodes(object):
    KEY_NOT_FOUND = 1
    RELEASE_NOT_FOUND = 2
    MULTIPLE_RELEASES = 3
    INSTALL_FAILED = 4


def error_no_releases():
    print('No matching release found for %s %s (%s)' % (
        PLATFORM, BUILD, DISTRO), file=sys.stderr)
    exit(ErrorCodes.RELEASE_NOT_FOUND)


def error_multiple_releases():
    print('More than one matching release found for %s %s (%s)' % (
        PLATFORM, BUILD, DISTRO), file=sys.stderr)
    exit(ErrorCodes.MULTIPLE_RELEASES)


def run_cmd(argv):
    print('%r' % (argv))
    proc = subprocess.Popen(argv,
                            stdout=subprocess.PIPE,
                            universal_newlines=True)
    for line in proc.stdout:
        yield line
    proc.stdout.close()
    return_code = proc.wait()
    if return_code:
        print('Command "%s" returned non-zero exit status %d' % (
            ' '.join(argv), return_code), file=sys.stderr)
        exit(ErrorCodes.INSTALL_FAILED)


def release_wanted(rls):
    return rls['build'] == BUILD and rls['distro'] == DISTRO


def get_update_release():
    print('GET %s' % UPDATE_INDEX_URL)
    response = requests.get(UPDATE_INDEX_URL)
    response.raise_for_status()
    releases = []
    try:
        releases = response.json()['computer'][PLATFORM]['releases']
        releases = [(r['url'], r['checksum']) for r in releases if release_wanted(r)]
    except KeyError as ex:
        print(ex, file=sys.stderr)
        exit(ErrorCodes.KEY_NOT_FOUND)

    if len(releases) < 1:
        error_no_releases()

    if len(releases) > 1:
        error_multiple_releases()

    return releases[0]


def download_update(release):
    url, checksum = release

    target = os.path.expanduser(DOWNLOAD_TARGET)
    os.makedirs(os.path.dirname(target), exist_ok=True)

    print('GET %s' % url)
    response = requests.get(url)
    response.raise_for_status()
    try:
        os.remove(target)
    except OSError as ex:
        if ex.errno != errno.ENOENT:
            raise

    with open(target, 'wb') as f:
        for chunk in response.iter_content(chunk_size=256 * 1024):
            if chunk:
                f.write(chunk)

    print('Saved %s (%d bytes)' % (target, os.path.getsize(target)))

    sha1 = hashlib.sha1()
    with open(target, 'rb') as f:
        while True:
            chunk = f.read(2**16)
            if not chunk:
                break
            sha1.update(chunk)

    file_cksum = sha1.hexdigest()
    if checksum == file_cksum:
        print('Checksum OK (%s)' % (file_cksum))
    else:
        print('Checksum FAILED (%s) should be (%s)' % (file_cksum, checksum))

    return target


def install_update(fpath):
    print('Applying update...')
    for line in run_cmd(UPDATE_COMMAND + [fpath]):
        print(line, end='')

    for line in run_cmd(POST_UPDATE_COMMAND):
        print(line, end='')


def main():
    release = get_update_release()
    updatepkg = download_update(release)
    install_update(updatepkg)


if __name__ == '__main__':
    main()
