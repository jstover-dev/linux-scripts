#!/bin/sh
set -eu

_unpack(){
    echo "Unpacking file: $1"

    INPUT_DIR="$(dirname "$1")"
    INPUT_FILE="$(basename "$1")"

    OUTPUT_DIR="$(echo "$INPUT_FILE" | sed 's/\.zip$//; s/\.rar$//')"

    CWD="$(pwd)"

    cd "$INPUT_DIR"

    if [ -d "$OUTPUT_DIR" ]; then
        echo "  > Output directory exists: $OUTPUT_DIR"
    else
        mkdir "$OUTPUT_DIR"
        case "$1" in
            *.zip)
                echo "  > file type: zip"
                ( set -x; unzip "$INPUT_FILE" -d "$OUTPUT_DIR" )
                ;;
            *)
                echo "  > unsupported file type"
                ;;
        esac
    fi

    echo ''
    cd "$CWD"
}

if [ $# -gt 0 ]; then
    for filepath in "$@"; do
        if [ -f "$filepath" ]; then
            _unpack "$filepath"
        fi
    done
fi

