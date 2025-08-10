#!/usr/bin/env python
# vim:fileencoding=utf-8
import os
import pwd
from datetime import datetime

try:
    from local_settings import backup_settings
except ImportError:
    backup_settings = {
        'snapshot_path': '/data/backup/rbackup/snapsnot',
        'backup_path': '/data/backup/rbackup/backup',

        # list of user names to backup or '*' for all.
        'home_users': ['josh', 'autossh', 'xbox', 'mirror'],

        # system directories to backup
        'system_directories': ['/etc', '/var', '/srv', '/root', '/boot']
    }

snapshot_path = backup_settings.get('snapshot_path')
backup_path = backup_settings.get('backup_path')
home_users = backup_settings.get('home_users', [])
system_directories = backup_settings.get('system_directories', [])


def user_exists(uname):
    try:
        pwd.getpwnam(uname)
        return True
    except KeyError:
        return False


def get_user_directories():

    for user in pwd.getpwall():
        if user.pw_uid >= 1000 and user.pw_name != 'nobody':
            if "*" in home_users or user.pw_name in home_users:
                print(user)

    return
    users = []
    for user in backup_settings.get('home_users', []):
        if not user_exists(user):
            print("User '%s' does not exist on this system" % user)
        else:
            users.append(user)

    for user in users:
        yield user, os.path.expanduser("~%s" % user)


def backup_tar(src, dst):
    print(src, dst)


if __name__ == '__main__':
    backup_path = backup_settings.get('backup_path')
    if backup_path is None:
        print("backup_path has not been configured.")
        exit(1)

    # for snapshots once they exist
    snapshot_path = backup_settings.get('snapshot_path')
    if snapshot_path is None:
        print("snapshot_path has not been configured. Snapshots will not be available.")

    datecode = datetime.now().strftime("%Y%m%d.%H%M%S")
    backup_path = os.path.join(backup_path, datecode)
    if os.path.exists(backup_path):
        print("A backup path already exists for this timecode (%s).")
        print("This is probably because another instance of the script was run at the same time as this one")
        exit(2)

    for user, userdir in get_user_directories():
        tarfile = os.path.join(backup_path, 'home', user + '.tar.gz')
        backup_tar(userdir, tarfile)

    for sys in backup_settings.get('system_directories', []):
        name = sys if sys[0] != '/' else sys[1:]
        name = name.replace("-", "--").replace("/", "-")
        backup_tar(sys, os.path.join(backup_path, name + '.tar.gz'))
