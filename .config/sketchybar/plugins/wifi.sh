#!/bin/bash

# Wi-Fi is en0 on a laptop and en1 on a Mac mini.
WIFI="$(networksetup -listallhardwareports | awk '/^Hardware Port: Wi-Fi/ { getline; print $2 }')"
IP="$(ipconfig getsummary "$WIFI" | grep -o "yiaddr = .*" | sed 's/^yiaddr = //')"

ICON=􀙈
HIGHLIGHT=on
if [ -n "$IP" ]; then
    ICON=􀙇
    HIGHLIGHT=off
fi

sketchybar --set "$NAME" icon="$ICON"
