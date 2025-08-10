#!/bin/bash
################################################################################

# Directory containing goodset folders
GOODSET_DIR=/server1/data/emulation/Roms/GoodSets

#output ISO directory
ISO_DIR=/server1/data/emulation

# default ISO label
GOOD_ISO_LABEL=GoodSet-Archive

################################################################################

PAD=$(printf '%0.1s' "."{1..60})

usage(){
	printf "Usage: $0 <subcommand>\n"
	printf "GoodTools utility script 1.0\n"
	printf "\nAvailable subcommands:\n"
	printf "\t unmerge\t Unpack *Merge directories\n"
	printf "\t missing\t Show missing headers of systems with missing roms\n"
	printf "\t missing raw\t Show raw missing headers\n"
	printf "\t missing list\t Show all missing roms\n"
	printf "\t archive update\t Create the GoodSYS-vX.XX.7z archives\n"
	printf "\t archive test\t Test the GoodSYS-vX.XX.7z archives\n"
	printf "\t archive mkiso\t Create an ISO from the comrpessed archives\n"
	printf "\n"
}

unmerge(){
	read -p "Unpack *Merge directories into *Unmerge directories? <Y/N> " r
    case $r in
		y|Y);;
        *) exit 1 ;;
    esac

	find $GOODSET_DIR -mindepth 2 -maxdepth 2 -type d -name '*Merge' -not -path '*/_*' | while read dir; do
		SYSDIR=`dirname "$dir"`
		PREFIX=`ls "$SYSDIR" | grep 'Merge$' | sed 's/Merge.*//g'`
		UNPACKDIR="$SYSDIR/$PREFIX"Unmerge
		echo $UNPACKDIR
		[ -d "$UNPACKDIR" ] || mkdir -p "$UNPACKDIR" || exit 1
		find "$dir" -name '*.7z' -exec 7zr e -aos "{}" -o"$UNPACKDIR" \;
	done
}


# missing		: show missing headers of systems with missing roms
# missing all	: show all missing headers
# missing list  : show all missing roms
missing(){
	F=$1;
	[ ! "$F" = "" ] && shift
	missing_$F $@
}

missing_(){
    PAD_LENGTH=70

    find $GOODSET_DIR -mindepth 1 -maxdepth 1 -type d | while read system; do
        MISS_FILE=`ls "$system"/*Miss.txt`
        MISS_COUNT=`head -n1 "$MISS_FILE" | awk '{print $4}'`
        TOTAL_COUNT=`head -n1 "$MISS_FILE" | awk '{print $6}'`
        VERSION=`head -n1 "$MISS_FILE" | sed -e 's,.*(V\?\(.*\)).*,\1,' -e 's/ BETA/b/'`
        SYSTEM=`head -n1 "$MISS_FILE" | sed 's,.*[0-9]\sknown \(.*\) \(ROMS\|Images\).*,\1,'` 
        GOODTOOL="Good`basename \"$MISS_FILE\" | sed 's/Miss\.txt$//'` $VERSION"

        printf '%d|%s' $MISS_COUNT "$SYSTEM"
        printf '%*.*s' 0 $((PAD_LENGTH - ${#SYSTEM} - ${#GOODTOOL} )) "$PAD"
        printf '%s\t%d' "$GOODTOOL" $TOTAL_COUNT

        if [ $MISS_COUNT -gt 0 ]; then
            printf '\t Missing %d' $MISS_COUNT
        fi
        printf '\n'
    done | sort -n | sed 's,^.*|\s\?,,'


}

missing_raw(){
	find $GOODSET_DIR -mindepth 2 -maxdepth 2 -type f -name '*Miss.txt' -not -path '*/_*' | while read file; do
		printf "%s|" `head -n1 "$file" | awk '{print $4}'`
		head -n1 "$file"
	done | sort -n | sed 's/^.*|\s\?//g'
}

missing_list(){
	find $GOODSET_DIR -mindepth 2 -maxdepth 2 -type f -name '*Miss.txt' -not -path '*/_*' | while read file; do
		if ! `grep -q 'missing 0 of' "$file"`; then
			echo "--------------------------------------------------------------------------------"
			printf "\n"
			cat "$file"
			printf "\n"
		fi
	done
}


################################################################################
# Archive management                                                           #
################################################################################

archive(){
	F=$1;
	[ ! "$F" = "" ] && shift
	archive_$F $@
}
archive_(){
	archive_test
}


# create an ISO of something....
archive_mkiso(){
	[ $# -gt 0 ] && GOOD_ISO_LABEL=$1
	cd $GOODSET_DIR
    echo genisoimage -r -f -jcharset UTF-8 -V $GOOD_ISO_LABEL -o "$ISO_DIR/$GOOD_ISO_LABEL.iso" -m '*Ren' -m '*Merge' -m '*.log' .
	cd -
}

# Create the GoodSYS-vX.XX.7z archives
archive_update(){
	find $GOODSET_DIR -maxdepth 1 -mindepth 1 -type d | while read line; do
		SYSTEM_NAME=`basename "$line"`
		GOOD_REN=`find "$line" -type d -name '*Ren' | head -n1`
		GOOD_MISS=`find "$line" -maxdepth 1 -name '*Miss.txt' -exec head -n1 "{}" \;| awk '{print $4}'`
		GOOD_VERSION=`head -n1 "$line"/*Miss.txt | sed 's/.*(V\?//;s/).*//;s/\s/./g'`
		GOOD_PREFIX=`basename "$GOOD_REN" | sed 's/Ren$//'`

		OUTPUT="$line/Good$GOOD_PREFIX-v$GOOD_VERSION"
		[ ! $GOOD_MISS -eq 0 ] && OUTPUT="$OUTPUT[miss$GOOD_MISS]"
		echo $OUTPUT

		7zr u -t7z -mmt -mx9 -md=1m "$OUTPUT".7z "$GOOD_REN/../*.txt" "$GOOD_REN"
		echo ""

	done
}

archive_test(){
	find $GOODSET_DIR -maxdepth 1 -mindepth 1 -type d | while read dir; do
	    ARCHIVE=`find "$dir" -maxdepth 1 -mindepth 1 -name '*.7z' |head -n1`
	    MISS=`find "$dir" -maxdepth 1 -name '*Miss.txt' | head -n1`
	    printf "[%35s]\t" "`basename \"$dir\"`"
	    if [ ! -f "$ARCHIVE" ]; then
			printf "Could not find $ARCHIVE\n"
	    elif [ ! -f "$MISS" ]; then
	        printf "Could not find *Miss.txt\n"
	    else
	        HAVE_COUNT=`head -n1 "$MISS" | awk '{print $6-$4+2}'`
	        MISS_COUNT=`head -n1 "$MISS" | awk '{print $4}'`
	        ARCHIVED=`7zr l "$ARCHIVE" | tail -n1 | sed 's/.*\s\([0-9]*\)\sfiles.*/\1/'`
			if [ "$HAVE_COUNT" = "$ARCHIVED" ]; then
				printf "OK"  #`basename "$ARCHIVE"`
			elif `echo "$ARCHIVED" | grep -q '^Errors:'`; then
				printf "Error while reading %s" `basename "$ARCHIVE"`
			else
				printf "archive contains ($ARCHIVED) Roms, expecting ($HAVE_COUNT)"
			fi
	        printf '\n'
	    fi
	done

	printf "\n\tSystems:    %d" `find $GOODSET_DIR -maxdepth 1 -mindepth 1 -type d | grep '' -c`
	printf "\n\tArchives:   %d" `find $GOODSET_DIR -maxdepth 2 -mindepth 2 -name 'Good*-v*.7z' | grep '' -c`
	printf "\n\tTotal Size: %s" "`find $GOODSET_DIR -maxdepth 2 -mindepth 2 -name '*.7z' -ls | awk '{s+=$7}END{print s/1024/1024/1024" GB"}'`"
	printf "\n"
}

if [ ! -d $GOODSET_DIR ]; then
	echo "GOODSET_DIR does not exist [$GOODSET_DIR]"
	exit 1
elif [ $# -gt 0 ]; then
	FUNCTION=$1; shift
	$FUNCTION $@
else
	usage
fi
