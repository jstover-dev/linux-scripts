#!/bin/sh
#
# video-clip.sh
#
# Extract a section from a video file to individual frames and reencode.
# Good for making meme bullshit
#
#
# === EXAMPLE
#
# Extract a 4.5 second clip from input.mkv starting at timestamp 0:37:59.000
#     video-clip.sh cut input.mkv 0:37:59.000 4.5 mymeme
#
# (delete/add/edit frame images in mymeme/ to make funny shit)
#
# Encode the images to mp4
#     video-clip.sh prepare mymeme
#     video-clip.sh encode mymeme mp4
#

# Format to use when extracting frames
FRAME_EXT='png'

# Valid commands for this script
COMMANDS="cut prepare encode"

ERROR_ARGLENGTH=1
ERROR_CMD_UNKNOWN=2
ERROR_CMD_ARGLENGTH=3
ERROR_CMD_ARGFORMAT=4

#
# Extract a section of a video file.
# Individual frames will be saved as ${FRAME_EXT} files in the given directory
#
cmd_cut()(
    cmd_usage(){
        echo "Usage: $0 cut [FILENAME] [START] [DURATION] [DIR]"
        echo "Extract a section of video into individual frames"
    }
    if [ $# -ne 5 ]; then cmd_usage; return ${ERROR_CMD_ARGLENGTH}; fi

    set -x
    [ -d "$5" ] || mkdir "$5"
    ffmpeg -y -i "$2" "$(ffprobe 2>&1 "$2" | awk '/Stream/ && /subrip/' | perl -pe 's/^\s*Stream\s#(\d+):(\d+)\((\w+)\):.*$/-map \1:\2 '"$5"'\/subtitle-\2.\3.srt/' | paste -sd' ' -)"
    ffmpeg -y -ss "$3" -t "$4" -i "$2" "$5/frame-%04d.${FRAME_EXT}"
    set -x
    return $?
)


#
# Rename all frame files in the directory to a sequential numbering
#
cmd_prepare(){
    cmd_usage(){
        echo "Usage: $0 prepare [DIR]"
        echo "Prepare the directory of extracted frames for encoding"
    }
    if [ $# -ne 2 ]; then cmd_usage; return ${ERROR_CMD_ARGLENGTH}; fi

	# its bad to loop over files like this but i dont care
    N=0
    for f in "$2"/*".${FRAME_EXT}"; do
        N=$((N+1))
        target="$(printf '%s/frame-%04d.'"${FRAME_EXT}" "$2" $N)"
        [ "$f" = "$target" ] || mv -v "$f" "$target"
    done
}


#
# Encode the directory full of images into a single file
#
cmd_encode()(
    cmd_usage(){
        echo "Usage: $0 encode [DIR] [FORMAT]"
        echo "Encode the directory of frames into an image or video format {mp4,avi,gif}"
    }
    if [ $# -ne 3 ]; then cmd_usage; return ${ERROR_CMD_ARGLENGTH}; fi

    outfile="$2/$2.$3"
    case $3 in
        mp4)
            (set -x; ffmpeg -y -i "$2/frame-%04d.${FRAME_EXT}" "${outfile}")
            return $?;;
        avi)
            (set -x; ffmpeg -y -i "$2/frame-%04d.${FRAME_EXT}" -c:v huffyuv -pix_fmt rgb24 "${outfile}")
            return $?;;
        gif)
            echo "WARNING: If you get errors like 'cache resources exhausted' or 'memory allocation failed', you may want to increase the limits in /etc/ImageMagick-6/policy.xml"
            (set -x; convert -monitor "$2/*.${FRAME_EXT}" "${outfile}")
            return $?;;
        *)
            echo 1>&2 "Unknown output format: $3"
            return ${ERROR_CMD_ARGFORMAT}
    esac
)


print_usage(){
    printf "Usage: %s" "$0"
    for cmd in ${COMMANDS}; do printf " [%s]" "${cmd}"; done
    printf '\n'
}

# ===== MAIN =====

# Script requires at least 1 argument
if [ $# -lt 1 ]; then print_usage; exit ${ERROR_ARGLENGTH}; fi

# First argument must be a valid command
for cmd in ${COMMANDS}; do
    if [ "$1" = "${cmd}" ]; then
        if type "cmd_${cmd}" >/dev/null; then
            # Run the cmd_ function matching the first argument
            "cmd_${cmd}" "$@"
            ret=$?
        else
            # Need to define a cmd_ function. This error is always the script devs fault
            echo >&2 "error: function for command \"${cmd}\" not defined. Blame script author for being shit"
        fi
        exit $ret
    fi
done

# If we get here, the first argument was not in COMMANDS
echo >&2 "error: invalid command: \"$1\""; exit ${ERROR_CMD_UNKNOWN}

