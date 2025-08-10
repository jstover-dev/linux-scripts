#!/bin/sh

VERBOSE=0

STREAM_FIELDS=width,height,avg_frame_rate,bit_rate,codec_name

FORMAT_FIELDS=filename,duration


# start with -v as first argument to enable verbose printing on stderr
if [ "$1" = "-v" ]; then VERBOSE=1; shift; fi


# the rest of the argument should be treated as a file path
input="$@"
if [ ! -f "$@" ]; then
    echo >&2 "$@ is not a file!"
    exit 1
fi


eval $(ffprobe -v error \
    -select_streams v:0 \
    -show_entries stream=${STREAM_FIELDS} \
    -show_entries format=${FORMAT_FIELDS} \
    -sexagesimal \
    -of flat=s=_ "${input}" \
)

width=${streams_stream_0_width}
height=${streams_stream_0_height}
framerate=${streams_stream_0_avg_frame_rate}
codec=${streams_stream_0_codec_name}
bitrate=${streams_stream_0_bit_rate}
duration=${format_duration}
filename=${format_filename}

if [ ${VERBOSE} -eq 1 ]; then
    echo >&2 ${fields}
    echo >&2 "Width....... ${width}"
    echo >&2 "Height...... ${height}"
    echo >&2 "Framerate... ${framerate}"
    echo >&2 "Duration.... ${duration}"
    echo >&2 "Codec....... ${codec}"
    echo >&2 "Bitrate..... $(( ${bitrate} / 1024 )) kbps" 
fi

cat <<EOF
{
  "filename":"${filename}",
  "codec":"${codec}",
  "bitrate":${bitrate},
  "height":${height},
  "width":${width},
  "framerate":"${framerate}",
  "duration":"${duration}"
}
EOF
