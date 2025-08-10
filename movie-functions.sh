
#!/bin/sh
#
# movie-functions.sh
# Created: 21/01/2017
# Author: Joshua Stover
###############################################################################

#searchPaths="/data/movies* /data/download/Download"
searchPaths="/data/movies*"

minFileSize=500M

filenameFormat='%f\n'

fullPathFormat='[\033[1;32m%p\033[0m]\n\n'

_find_opts="-size +$minFileSize -printf %p\n"



movie_list(){ _movie_list | sort ; }

_movie_list(){
	for dir in $searchPaths; do
	    find $dir/ ${_find_opts}
	done
}

export -f movie_list


