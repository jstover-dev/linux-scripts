#!/bin/sh

N=$(find . -mindepth 1 -maxdepth 1 -type f | wc -l);
n=0;
for d in *; do
    n=$((n + 1))
	V=echo
	( cd "$d" &&
		RAR=$(find . -name '*.rar' | head -n1)
		SFV=$(ls ./*.sfv )
		NAME=$(basename "$(pwd)")
		printf '\n%s\n\t  N: %s / %s\n\tRAR: %s\n\tSFV: %s\n' "$NAME" $n "$N" "$RAR" "$SFV"
		if [ -z "$RAR" ]; then
			echo "Skipping due to missing RAR(s)"; exit
		elif [ -z "$SFV" ]; then
			echo "Skipping due to missing SFV"; exit
        fi
		$V mkdir -p "$NAME"
		$V cksfv -f"$SFV"
		( cd "$NAME" && $V unrar x -o- -c- "../$RAR" ) &&
		( $V rm -v ./*.r[0-9a][0-9r] "$SFV"
		  $V mv "$NAME"/* ./
		  $V rmdir "$NAME"
        )
	)
done
