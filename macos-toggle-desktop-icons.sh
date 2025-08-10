#!/bin/sh

if [ "$(defaults read com.apple.finder CreateDesktop)" -eq 0 ]; then
	defaults write com.apple.finder CreateDesktop -bool true
else
	defaults write com.apple.finder CreateDesktop -bool false
fi

killall Finder

