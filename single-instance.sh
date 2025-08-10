#!/bin/sh

(
  flock -n -x 200 || exit 1

  # Do stuff

) 200>/run/lock/.myapp.lock

