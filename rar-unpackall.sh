#!/bin/sh
export V=

find . -mindepth 1 -maxdepth 1 -type f -iname '*.rar' \
    -not \( -iname '*.part2' -o -iname '*.part3' -o -iname '*.part4' -o -iname '*.part5'  -o -iname '*.part6' -o -iname '*.part7' \)  \
    | sed 's/\.rar$//' \
    | while read -r rarname; do
        name=$(echo "$rarname" | sed 's/\.part[0-9]//')
        RAR="${rarname}.rar";
        printf '\n%s\n' '======================================='
        echo "RAR=$RAR"
        $V mkdir -vp "$name"
        if ( $V cd "$name" && $V unrar -o- x "../${RAR}" ); then
            $V rm -v "${name}"*.rar
        else
            $V rm -vr "$name"
        fi
    done

