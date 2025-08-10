#!/bin/sh

# Wanted trigger timeout in milliseconds.
IDLE_TIME=$((1*60*1000))

if ! command -v termsaver >/dev/null 2>&1; then echo >&2 "termsaver not found!."; exit 1; fi

# Sequence to execute when timeout triggers.
trigger_cmd() {
    echo -e "\e[1;32m"
    termsaver matrix -g20 -k -z -d0.1
    echo -e "\e[0m"
}

sleep_time=$IDLE_TIME
triggered=false

# ceil() instead of floor(
while sleep $(((sleep_time+999)/1000)); do
    idle=$(xprintidle)
    if [ $idle -ge $IDLE_TIME ]; then
        if ! $triggered; then
            trigger_cmd
            triggered=true
            sleep_time=$IDLE_TIME
        fi
    else
        triggered=false
        # Give 100 ms buffer to avoid frantic loops shortly before triggers.
        sleep_time=$((IDLE_TIME-idle+100))
    fi
done
