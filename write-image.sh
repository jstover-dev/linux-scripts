#!/bin/bash

IMAGE="$1"

SCRIPT_PATH="$(cd "$(dirname "$(readlink "$0")")" && pwd)"

ZENITY="zenity --title=ImageWriter"

SUDO="sudo -A --"

TEMP_DIR=$(mktemp -d 2>/dev/null || mktemp -d -t 'debian-live-image-writer')

usage(){ echo "Usage: $0 [IMAGE]"; }

cleanup(){
    rm -r "$TEMP_DIR"
}
trap cleanup EXIT

setup_sudo(){
    # Use zenity dialog as askpass program
    cat << EOF > "$TEMP_DIR/askpass.sh"
#!/bin/sh
$ZENITY --entry --title 'sudo' --text 'Root privileges are required to write images\nEnter password:' --hide-text
EOF
    chmod +x "$TEMP_DIR/askpass.sh"
    export SUDO_ASKPASS="$TEMP_DIR/askpass.sh"
}

# Show messages in a zenity error dialog. Useful in process substitution
errormsg(){ msg=$(cat -); if [ -n "$msg" ]; then zenity --error --text="$msg"; fi; }

# Ensure all dependencies are installed and in PATH
check_dependencies(){
    local missing_dependencies=0
    for cmd in "$@"; do
        if ! type "$cmd" >/dev/null 2>&1; then
            echo "ERROR: Missing dependency '$cmd'" | errormsg
            missing_dependencies=1
        fi
    done
    if [ $missing_dependencies -ne 0 ]; then exit 1; fi
}

# Prompt the user for the target USB drive
get_target_device(){
    local devices
    devices=$(for dev in $(lsblk -p -S -n -o TRAN,NAME | grep "^usb" | awk '{print $2}'); do echo "$dev"; lsblk -no MODEL "$dev" | tr ' ' '_'; lsblk -Sno SIZE "$dev"; done)
    # shellcheck disable=SC2086
    $ZENITY --list --title 'Select device' --column Device --column Model --column Size $devices
}

# Confirmation dialog
confirm(){
    if $ZENITY --question --default-cancel --icon-name=dialog-warning --text "$1"; then return 0; else return 1; fi
}

# Write an image to target device. Print status percent to stdout
write_image(){
    # $1 = Image file
    # $2 = Target device
    ( dd if="$1" 2> >(errormsg) status=none | pv -n --size "$(stat -c %s "$1")" | $SUDO dd of="$2" conv=notrunc status=none 2> >(errormsg) ) 2>&1 && return 0 || return 1
}

# Display a progress bar and read stdin for progress percentage updates
progressbar(){
    local message="$1"; shift 1
    $ZENITY --text "$message" --percentage=0 --progress --auto-close --auto-kill "$@"
}


# ----- main -----
setup_sudo

check_dependencies zenity lsblk dd

if [ -z "$IMAGE" ]; then usage; exit 1; fi
if [ ! -f "$IMAGE" ]; then echo "File not found: $IMAGE"; exit 1; fi

TARGET_DEVICE=$(get_target_device)
if [ -z "$TARGET_DEVICE" ]; then exit 1; fi
TARGET_MODEL=$(lsblk -Sno MODEL "$TARGET_DEVICE")
TARGET_SIZE=$(lsblk -Sno SIZE "$TARGET_DEVICE" | sed 's/^[[:blank:]]*//')

if ! confirm "<b>Warning:</b> All data will be deleted from the device:\n\n\t$TARGET_MODEL ($TARGET_SIZE) on $TARGET_DEVICE \n\nAre you sure you want to proceed?"; then
    exit 1
fi

write_image "$IMAGE" "$TARGET_DEVICE" | progressbar "Writing $(basename "$IMAGE") to $TARGET_DEVICE" --time-remaining

if [ ${PIPESTATUS[0]} -eq 0 ]; then
    $ZENITY --info --text='Process complete'
fi

