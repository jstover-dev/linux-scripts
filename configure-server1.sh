#!/bin/bash

SRC=$HOME/src

PACKAGES_ESSENTIAL="curl git most lynx rsync screen tmux vim-nox wget zip unzip wget"

PACKAGES_DEV="build-essential autoconf automake build-essential cmake cscope gdb mercurial subversion r-base valgrind"

PACKAGES_APPS="autossh bmon ffmpeg htop iftop imagemagick jq pdftk poppler-utils nethogs mutt jupyter-notebook texlive-latex-base"

PACKAGES_SYS="ntfs-3g nodejs-legacy"

PACKAGES_PYTHON="python python3 \
python3-ipywidgets \
python3-matplotlib \
python3-numpy \
python3-pip \
python3-scipy \
python3-seaborn \
python3-sklearn \
python3-virtualenv \
python-pip \
python-virtualenv \
"

PACKAGES_SERVICES="openssh-server samba apache2 libapache2-mod-php"

apt install ${PACKAGES_ESSENTIAL}
apt install ${PACKAGES_SYS}
apt install ${PACKAGES_DEV}
apt install ${PACKAGES_APPS}
apt install ${PACKAGES_PYTHON}
apt install ${PACKAGES_SERVICES}

echo "==================== PACKAGE INSTALL FINISHED ===================="
echo ""
echo " Generating SSH keypair ...."
echo ""
ssh-keygen -t ed25519 -a 100
echo ""
echo " Public Key: $(cat "$HOME/.ssh/id_ed25519.pub")"
echo ""
echo "Add the public key to Bitbucket, then press Enter to continue... "
read x
echo ""
[ -d "${SRC}" ] || mkdir "${SRC}"
(cd "${SRC}" && (
	git clone git@bitbucket.org:jmstover/dotfiles.git
	git clone git@bitbucket.org:jmstover/linux-scripts.git
	git clone git@bitbucket.org:jmstover/kenji-sync.git
))

echo "FINISHED!"
echo "=================================================================="
echo " > Run ${SRC}/dotfiles/install.sh to configure dotfiles"

