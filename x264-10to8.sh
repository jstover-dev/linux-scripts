#!/bin/sh

PRESET=slow
TUNE=animation
OUT=out.mkv
IN=in.mkv

x264 --preset ${PRESET} --tune ${TUNE} --crf 18 -o ${OUT} ${IN}
