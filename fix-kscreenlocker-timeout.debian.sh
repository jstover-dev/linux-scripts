#!/bin/sh

set -x

sudo apt install build-essential cmake gettext qtbase5-dev qtdeclarative5-dev extra-cmake-modules libkf5xmlgui-dev libkf5declarative-dev libkf5crash-dev libkf5idletime-dev libkf5kcmutils-dev libkf5notifications-dev pkg-config libxcb-keysyms1-dev libxcb-xtest0-dev libqt5x11extras5-dev libkf5wayland-dev libwayland-dev libpam0g-dev libseccomp-dev libxi-dev

SRC=~/src/kscreenlocker5

mkdir $SRC; cd $SRC

apt source kscreenlocker
cd kscreenlocker-5.*/

vim greeter/authenticator.cpp

mkdir build
cd build

cmake ..

sudo make install
