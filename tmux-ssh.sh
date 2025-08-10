#!/bin/sh

WHIPTAIL_COLOURS='
	root=,black
	actsellistbox=black,brightblue
	button=black,brightblue
'

TMUX_SESSION='ssh'

_STARTED=0

#tmux new-session -d -s "ssh"; tmux set-option -t ssh default-command $SHELL; tmux kill-window -t ssh:0;


# Start tmux detached if not already running ssh session
if ! tmux ls | grep -q "^${TMUX_SESSION}:"; then
	tmux new-session -d -s "${TMUX_SESSION}"; _STARTED=1
	tmux set-option -t "${TMUX_SESSION}" default-command $SHELL
	tmux new-window -t "${TMUX_SESSION}"
	tmux kill-window -t "${TMUX_SESSION}:0"
fi

# Allow the --new-window argument, useful for the initial SSH connection.
for arg in "$@"; do case $arg in
	new-window)
		if [ $_STARTED -eq 0 ]; then tmux new-window -t "${TMUX_SESSION}"; fi
esac; done

tmux attach -t "${TMUX_SESSION}"

action=$(NEWT_COLORS="$WHIPTAIL_COLOURS" whiptail --notags --title "Confirm Exit" --menu "Go ahead and leave. See if I care." 10 40 2 exit "Get me the fuck out of here" shell "Exit to shell" 3>&1 1>&2 2>&3)
if [ $? -gt 0 ]; then
	action="run_again"
fi

# easier to deal with bashrc using return codes since stdout gets messy
case "${action}" in
	run_again) 	exit 0 ;;
	exit) 	 	exit 1 ;;
	shell) 		exit 2 ;;
esac
