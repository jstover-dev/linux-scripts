#!/usr/bin/env python2
# vim:fileencoding=utf-8
import os
import urllib
import hashlib
import argparse


defaults = {
    "download_server": "http://httpredir.debian.org",
    "arch": ["amd64", "i386"],
    "releases": ["oldstable", "stable", "unstable"],
}

valid_archs = ["amd64", "arm64", "i386", "ppc64e"]

valid_releases = ["oldstable", "stable", "unstable"]


ISO_FILENAME_FMT = "debian_%s_%s.iso"

IMAGES_URL_FMT = "%s/debian/dists/%s/main/installer-%s/current/images"

RELEASE_FILE_URL_FMT = "%s/debian/dists/%s/Release"

PXELINUX_HEADER = """DEFAULT vesamenu.c32
MENU BACKGROUND /pxelinux.cfg/boot.jpg
MENU COLOR BORDER 37;47 #00000000 #00000000 none
TIMEOUT 0
"""

PXELINUX_ENTRY = """
LABEL debian_%s_%s
MENU LABEL Debian %s (%s) %s
KERNEL memdisk
INITRD iso/%s
APPEND iso raw
"""

VERBOSE = False


class DebianRelease(object):
    def __init__(self, name, arch, params):
        self.name = name
        self.arch = arch
        self.params = params
        self.images_url = IMAGES_URL_FMT % (params.server, name, arch)
        self.mini_iso_url = "%s/netboot/mini.iso" % (self.images_url,)
        self.sha256sums_url = "%s/SHA256SUMS" % (self.images_url,)
        self.local_iso_filename = ISO_FILENAME_FMT % (self.name, self.arch)

        self.local_iso_file = None
        self.sha256sum = None

        print_msg("Fetching info for Debian %s %s..." % (self.name, self.arch))
        if params.iso_path is not None:
            local_iso = os.path.join(params.iso_path, self.local_iso_filename)
            self.local_iso_file = local_iso
            self.sha256sum = self._get_sha256()

    def download_iso(self):
        iso = urllib.urlopen(self.mini_iso_url)
        outfile = os.path.join(self.params.iso_path, self.local_iso_filename)
        if iso.getcode() == 200:
            with open(outfile, 'wb') as out:
                while True:
                    data = iso.read(4096)
                    if data:
                        out.write(data)
                    else:
                        break
        else:
            print("HTTP response %d recieved" % (iso.getcode(),))

    def _get_sha256(self):
        iso_fname = "./netboot/mini.iso"
        response = urllib.urlopen(self.sha256sums_url)
        if response.getcode() == 200:
            for line in response:
                values = line.split(" ", 1)
                if len(values) > 1:
                    fname = values[1].strip()
                    if fname == iso_fname:
                        return values[0].strip()


class DebianDistro(object):
    def __init__(self, release_name, params):
        self.release_name = release_name
        self.server = params.server
        self.codename = self._get_codename()
        self.releases = [
            DebianRelease(self.release_name, a, params) for a in params.arch
        ]

    def _get_codename(self):
        url = RELEASE_FILE_URL_FMT % (self.server, self.release_name,)
        rf = urllib.urlopen(url)
        if rf.getcode() == 200:
            for line in rf:
                values = line.replace("\n", "").split(":")
                if values[0].lower().strip() == "codename" and len(values) > 1:
                    return values[1].strip()
        else:
            raise Exception("HTTP response %d recieved" % (rf.getcode(),))


def print_msg(msg):
    global VERBOSE
    if VERBOSE:
        print(msg)


def sha256sum(fname):
    sha256 = hashlib.sha256()
    with open(fname, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            sha256.update(chunk)
    return sha256.hexdigest()


def update_pxelinux_menu(args, distros):
    if os.path.isdir(args.pxe_path):
        pxe_menu = os.path.join(args.pxe_path, "debian.menu")
    else:
        pxe_menu = args.pxe_path

    with open(pxe_menu, 'w') as menufile:
        menufile.write(PXELINUX_HEADER)
        for distro in distros:
            for release in distro.releases:
                menufile.write(PXELINUX_ENTRY % (
                    release.name, release.arch,
                    release.name, distro.codename, release.arch,
                    release.local_iso_filename
                ))
    print_msg("Updated PXE menu: %s" % (pxe_menu,))


def update_isos(args, distros):
    for distro in distros:
        for release in distro.releases:
            print_msg("Checking Debian %s %s for updates..." % (
                release.name, release.arch)
            )
            if release.sha256sum == sha256sum(release.local_iso_file):
                print_msg("Up to date.")
            else:
                print_msg("Downloading %s" % (release.mini_iso_url,))
                release.download_iso()


def parse_args():
    parser = argparse.ArgumentParser(
        description="Update Debian PXE menu and boot ISO's")

    parser.add_argument(
        "-I", "--iso-path", metavar="PATH",
        help="Download updated netboot ISO's to the given directory")

    parser.add_argument(
        "-P", "--pxe-path", metavar="PATH",
        help="Generate a pxelinux menu file at the given path")

    parser.add_argument(
        "-s", "--server", default=defaults['download_server'], metavar="HOST",
        help="Override the default download server (httpredir.debian.org)")

    parser.add_argument(
        "-a", "--arch", nargs="+", default=defaults['arch'], metavar="ARCH", choices=valid_archs,
        help="Hardware architectures to process, currently supports [%s]. Default is [amd64, i386]" %
        ", ".join(valid_archs))

    parser.add_argument(
        "-r", "--releases", nargs="+", default=defaults['releases'], metavar="REL", choices=valid_releases,
        help="Debian releases to process, must be one or more of: [%s]. Default is all." %
        ", ".join(valid_releases))

    parser.add_argument(
        "-v", "--verbose", action='store_true',
        help="Print status information to the console")

    args = parser.parse_args()

    if not (args.iso_path or args.pxe_path):
        parser.error("-I or -P required.")

    return args


if __name__ == '__main__':

    args = parse_args()

    VERBOSE = args.verbose
    print_msg(args)

    distros = [DebianDistro(r, args) for r in args.releases]

    if args.iso_path:
        print_msg("")
        update_isos(args, distros)

    if args.pxe_path:
        print_msg("")
        update_pxelinux_menu(args, distros)
