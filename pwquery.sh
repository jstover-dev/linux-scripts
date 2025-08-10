#!/bin/sh

PASSWORD_FILE=$HOME/random.dat.gpg

print_usage(){
	echo "Usage: $0 [query]"
	echo "Search the password file for [query]"
}

if [ ! $# -eq 1 ]; then print_usage; exit 1; fi

gpg --pinentry-mode loopback -d "${PASSWORD_FILE}" | grep -i "$1"

