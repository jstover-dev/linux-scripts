#!/bin/bash


source /scripts/movie-functions.sh

movie_list | while read movie; do
	_bitrate=$(mediainfo --Inform="Video;%BitRate%" "${movie}")
	if [ ${_bitrate} -gt 5000000 ]; then
		echo ":=Y=: ${movie}"
	else
		echo ":=N=: ${movie}" 
	fi
done
