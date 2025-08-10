#!/bin/sh

INSTALL_PACKAGES="git vim curl rsync unrar unzip openssh-server most dialog screen"

apt-get install -y ${INSTALL_PACKAGES}

mkdir /skel/{.ssh,Documents,bin}

git clone https://jmstover@bitbucket.org/jmstover/linux-scripts.git /scripts

git clone https://jmstover@bitbucket.org/jmstover/dotfiles.git /opt/dotfiles