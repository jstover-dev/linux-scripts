#!/usr/bin/env python
import logging
import ftplib
import os
from argparse import ArgumentParser
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from shutil import make_archive
from typing import Optional

logging.basicConfig()
logger = logging.getLogger('ftp-mirror')
logger.setLevel(logging.INFO)

DEFAULT_USERNAME = os.environ.get('FTP_MIRROR_USERNAME', 'anonymous')
DEFAULT_PASSWORD = os.environ.get('FTP_MIRROR_PASSWORD', '')


@dataclass
class ProgramArguments:
    host: str
    port: int
    user: str
    password: str
    archive: Optional[Path]
    remote_path: str
    local_path: Path


def parse_args() -> ProgramArguments:
    parser = ArgumentParser()
    parser.add_argument('--host', required=True)
    parser.add_argument('--port', type=int, default=21)
    parser.add_argument('--user', default=DEFAULT_USERNAME)
    parser.add_argument('--password', default=DEFAULT_PASSWORD)
    parser.add_argument('--archive', type=Path)
    parser.add_argument('remote_path', nargs='?', default='/')
    parser.add_argument('local_path', type=Path, nargs='?', default=Path('.'))
    return ProgramArguments(**parser.parse_args().__dict__)


@contextmanager
def ftp_client(host: str, port: int, user: str, password: str) -> ftplib.FTP:
    client = ftplib.FTP()
    logger.info(f'Connecting to {host}:{port} ...')
    client.connect(host, port)
    logger.info(f'Logging in as {user} ...')
    client.login(user, password)
    try:
        yield client
    finally:
        client.close()
        logger.info('Connection closed.')


def is_directory(ftp: ftplib.FTP, path: str):
    current_dir = ftp.pwd()
    try:
        ftp.cwd(path)
        return True
    except (ftplib.error_proto, ftplib.error_perm):
        return False
    finally:
        ftp.cwd(current_dir)


def download_file(ftp: ftplib.FTP, remote_path: str, destination: Path):
    destination.parent.mkdir(parents=True, exist_ok=True)
    try:
        with destination.open('wb') as f:
            ftp.retrbinary(f'RETR {remote_path}', f.write)
    except Exception as ex:
        logger.error(f'Error while downloading {remote_path}: {ex}')
        raise
    logger.info(f'Saved {destination}')


def download_directory(ftp: ftplib.FTP, remote_path: str, local_path: Path):
    for item in ftp.nlst(remote_path):
        path = f'{remote_path}/{item}'
        destination = local_path / path
        if is_directory(ftp, path):
            download_directory(ftp, path, local_path)
        else:
            download_file(ftp, path, destination)


def ensure_unique_path(target: Path):
    """Append version suffix to a path if it already exists to ensure unique file name"""
    path = target
    version = 1
    while path.exists():
        path = target.parent / f'{target.stem}.{version}{target.suffix}'
    return path


def main(
    ftp_host: str,
    ftp_port: int,
    ftp_user: str,
    ftp_password: str,
    remote_path: str,
    local_path: Path,
    archive: Optional[Path],
):
    with ftp_client(ftp_host, ftp_port, ftp_user, ftp_password) as ftp:
        ftp.cwd(remote_path)
        download_directory(ftp, '.', local_path)
    if archive is not None:
        archive = ensure_unique_path(archive)
        zip_name = str(archive.parent / archive.stem)
        logger.info(f'Writing archive: {zip_name}.zip')
        make_archive(zip_name, 'zip', local_path)


if __name__ == '__main__':
    args = parse_args()
    main(
        ftp_host=args.host,
        ftp_port=args.port,
        ftp_user=args.user,
        ftp_password=args.password,
        remote_path=args.remote_path,
        local_path=args.local_path,
        archive=args.archive,
    )
