#!/bin/sh

VNC_DISPLAY=:5

tmux new-session -d -s fluxbox "Xvfb $VNC_DISPLAY -screen 0 1024x768x16"
tmux new-window "x11vnc -display $VNC_DISPLAY -nopw -forever -listen 127.0.0.1 -xkb"
killall fluxbox 2>/dev/null
tmux split-window -h "DISPLAY=$VNC_DISPLAY startfluxbox"
#tmux attach-session -t fluxbox

