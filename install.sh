#!/bin/bash
STATUS_OK=0
STATUS_NOT_ROOT=1
STATUS_INSTALL_FAIL=2

if [[ $EUID -ne 0 ]]; then
    echo "Must be root"
    exit $STATUS_NOT_ROOT
fi

MANXLIB=/usr/lib/manx/
MANXBIN=/usr/bin/
MANXCFG=/etc/manx/
SYSTEMD=/etc/systemd/

trap 'echo "Installation failed at line $LINENO: $BASH_COMMAND"; exit $STATUS_INSTALL_FAIL' ERR

# Source paths below are relative to the project root
cd "$(dirname "${BASH_SOURCE[0]}")"

echo "Installing library files to $MANXLIB"
mkdir -p "$MANXLIB"
install -m 644 src/*.py "$MANXLIB"

echo "Installing executables to $MANXBIN"
install -m 755 bin/manx "$MANXBIN"
install -m 744 bin/manx-daemon "$MANXBIN"

mkdir -p "$MANXCFG"
for cfg in blocklist.txt whitelist.txt; do
    if [[ -e "$MANXCFG$cfg" ]]; then
        echo "Keeping existing $MANXCFG$cfg"
    else
        echo "Installing default $MANXCFG$cfg"
        install -m 644 "$cfg" "$MANXCFG"
    fi
done

echo "Installing systemd units to $SYSTEMD"
cp -r --update systemd/* "$SYSTEMD"

echo "Enabling and starting manx.timer"
systemctl daemon-reload
systemctl enable manx.timer
systemctl start manx.timer

echo "Manx installed successfully"
exit $STATUS_OK