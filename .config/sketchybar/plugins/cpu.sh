#!/bin/bash

cores=$(sysctl -n hw.logicalcpu) || exit 1
percent=$(LC_ALL=C ps -A -o %cpu= | LC_ALL=C awk -v cores="$cores" '{ sum += $1 } END { printf "%.0f", sum / cores }')
sketchybar --set "$NAME" label="$percent%"
