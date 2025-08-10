#!/bin/bash
while true; do head -c30 /dev/urandom | od -An -w50 -x | grep -E --color "([[:alpha:]][[:digit:]]){2}"; sleep 0.$((RANDOM%2)); done
