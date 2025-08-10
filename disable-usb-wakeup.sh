#!/bin/sh
#
# Disable wake triggers from all USB devices
set -eux

DEVICE_NAMES="EHC1 EHC2 XHC1"

PROC_ACPI_WAKEUP=/proc/acpi/wakeup

for DEV in $DEVICE_NAMES; do
    if grep -q "^${DEV}.*enabled\s.*" $PROC_ACPI_WAKEUP ; then
        echo "$DEV" > $PROC_ACPI_WAKEUP
    fi
done

