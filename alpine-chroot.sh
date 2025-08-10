#/bin/sh

CHROOT_DIR=$1

usage(){ echo "$0 [CHROOT_DIR]"; }

if [ ! -d ${CHROOT_DIR} ]; then usage; exit 1; fi

mknod -m 666 ${CHROOT_DIR}/dev/full c 1 7
mknod -m 666 ${CHROOT_DIR}/dev/ptmx c 5 2
mknod -m 644 ${CHROOT_DIR}/dev/random c 1 8
mknod -m 644 ${CHROOT_DIR}/dev/urandom c 1 9
mknod -m 666 ${CHROOT_DIR}/dev/zero c 1 5
mknod -m 666 ${CHROOT_DIR}/dev/tty c 5 0

mount -t proc none ${CHROOT_DIR}/proc
mount -o bind /sys ${CHROOT_DIR}/sys

cp -L /etc/resolv.conf ${CHROOT_DIR}/etc/

