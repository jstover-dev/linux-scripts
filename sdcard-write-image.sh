#/bin/sh

IMAGE=$1
DEVICE=$2

USE_DIALOG=1

usage(){ echo "$0 [IMAGE] [DEVICE]"; }


if [ ! -e "$IMAGE" ] || [ ! -r "$IMAGE" ]; then usage >&2; echo 'Error: IMAGE does not exist or is not readable'; exit 1; fi
#if [ ! -b "$DEVICE" ]; then usage >&2; echo 'Error: DEVICE must be a path to a block device'; exit 1; fi

do_write(){
    echo 'Calculating file size ...'
    FILESIZE="$(du -b "$IMAGE" | cut -f1)"
    echo 'Writing ...'
    ( dd if="$IMAGE" ibs=32M | pv -n -s "$FILESIZE" | sudo dd of="$DEVICE" bs=4M conv=notrunc,noerror oflag=direct iflag=fullblock ) 2>&1
}


# Prime sudo
sudo whoami >/dev/null


if [ $USE_DIALOG -eq 1 ]; then
    do_write | dialog --gauge "Writing $(basename "$IMAGE") to $DEVICE ..." 10 70 0
else
    do_write
fi


