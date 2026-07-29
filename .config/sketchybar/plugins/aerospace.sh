#!/usr/bin/env bash

# Single controller: 2 aerospace calls total.
# Updates ALL workspace items + moves status items to focused monitor
# in one batched sketchybar IPC call.

source "$CONFIG_DIR/colors.sh"
source "$CONFIG_DIR/plugins/aerospace_helpers.sh"

CACHE_DIR="/tmp/sketchybar-aerospace"
mkdir -p "$CACHE_DIR"

# SketchyBar can dispatch several subscribed events at once. Only one controller
# may query AeroSpace; overlapping invocations can otherwise pile up indefinitely.
CONTROLLER_LOCK_DIR="$CACHE_DIR/controller.lock"

acquire_controller_lock() {
    if mkdir "$CONTROLLER_LOCK_DIR" 2>/dev/null; then
        printf '%s\n' "$$" > "$CONTROLLER_LOCK_DIR/pid"
        return 0
    fi

    local owner_pid=""
    if [[ -r "$CONTROLLER_LOCK_DIR/pid" ]]; then
        read -r owner_pid < "$CONTROLLER_LOCK_DIR/pid"
    fi

    if [[ "$owner_pid" =~ ^[0-9]+$ ]] && kill -0 "$owner_pid" 2>/dev/null; then
        return 1
    fi

    # Recover a lock left behind by a force-killed controller.
    rm -f "$CONTROLLER_LOCK_DIR/pid"
    rmdir "$CONTROLLER_LOCK_DIR" 2>/dev/null || return 1
    mkdir "$CONTROLLER_LOCK_DIR" 2>/dev/null || return 1
    printf '%s\n' "$$" > "$CONTROLLER_LOCK_DIR/pid"
}

release_controller_lock() {
    rm -f "$CACHE_DIR/workspaces.$$" "$CACHE_DIR/windows.$$"
    rm -f "$CONTROLLER_LOCK_DIR/pid"
    rmdir "$CONTROLLER_LOCK_DIR" 2>/dev/null || true
}

acquire_controller_lock || exit 0
trap release_controller_lock EXIT
trap 'exit 130' HUP INT TERM

# Fetch complete snapshots before changing SketchyBar. A timeout or IPC error
# leaves the current bar state intact and the next event can retry.
workspace_data=""
window_data=""
aerospace_query list-workspaces --all \
    --format "%{workspace}%{tab}%{workspace-is-visible}%{tab}%{workspace-is-focused}%{tab}%{monitor-appkit-nsscreen-screens-id}" \
    > "$CACHE_DIR/workspaces.$$" 2>/dev/null || exit 0
workspace_data="$(< "$CACHE_DIR/workspaces.$$")"
rm -f "$CACHE_DIR/workspaces.$$"
[[ -n "$workspace_data" ]] || exit 0

aerospace_query list-windows --all \
    --format "%{workspace}%{tab}%{app-name}" \
    > "$CACHE_DIR/windows.$$" 2>/dev/null || exit 0
window_data="$(< "$CACHE_DIR/windows.$$")"
rm -f "$CACHE_DIR/windows.$$"

# Store workspace state in parallel indexed arrays. macOS ships Bash 3.2,
# which does not support associative arrays.
WS_IDS=()
WS_VISIBLE=()
WS_FOCUSED=()
WS_MONITOR=()
WS_ICONS=()
focused_ws=""
focused_monitor=""
workspace_count=0
while IFS=$'\t' read -r ws visible focused mid; do
    [[ -n "$ws" ]] || continue

    WS_IDS[$workspace_count]="$ws"
    WS_VISIBLE[$workspace_count]="$visible"
    WS_FOCUSED[$workspace_count]="$focused"
    WS_MONITOR[$workspace_count]="$mid"
    WS_ICONS[$workspace_count]=""

    if [[ "$focused" == "true" ]]; then
        focused_ws="$ws"
        focused_monitor="$mid"
    fi
    workspace_count=$((workspace_count + 1))
done <<< "$workspace_data"

# Write state for hover script (no subshells)
printf '%s\n' "$focused_ws" > "$CACHE_DIR/focused"
: > "$CACHE_DIR/visible"
for ((i = 0; i < workspace_count; i++)); do
    [[ "${WS_VISIBLE[$i]}" == "true" ]] && printf '%s\n' "${WS_IDS[$i]}"
done > "$CACHE_DIR/visible"

# Attach each app icon to its workspace.
while IFS=$'\t' read -r ws app_name; do
    icon=$("$CONFIG_DIR/plugins/icon_map_fn.sh" "$app_name")
    [[ -n "$icon" ]] || continue

    for ((i = 0; i < workspace_count; i++)); do
        if [[ "${WS_IDS[$i]}" == "$ws" ]]; then
            WS_ICONS[$i]="${WS_ICONS[$i]}${icon}  "
            break
        fi
    done
done <<< "$window_data"

# --- Build one batched sketchybar command ---

focused_display="${focused_monitor:-1}"

args=()
focused_item=""

for ((i = 0; i < workspace_count; i++)); do
    sid="${WS_IDS[$i]}"
    visible="${WS_VISIBLE[$i]}"
    focused="${WS_FOCUSED[$i]}"
    monitor="${WS_MONITOR[$i]}"
    icons="${WS_ICONS[$i]}"
    icons="${icons%  }"
    display="${monitor:-1}"

    # Update display assignment only on monitor change
    if [[ "$SENDER" == "aerospace_monitor_change" || "$SENDER" == "display_change" ]]; then
        args+=(--set "space.$sid" display="$display")
    fi

    if [[ "$focused" == "true" ]]; then
        args+=(--set "space.$sid"
            drawing=on
            label="$icons"
            label.color="$BACKGROUND"
            icon.color="$BACKGROUND"
            background.drawing=on
            background.color="$ACCENT_COLOR"
        )
        focused_item="space.$sid"
    elif [[ "$monitor" != "$focused_monitor" ]]; then
        # Unfocused monitor: muted with same visual hierarchy
        if [[ "$visible" == "true" ]]; then
            # Active workspace on unfocused monitor: gray bg
            args+=(--set "space.$sid"
                drawing=on
                label="$icons"
                label.color=0xffcfcfcf
                icon.color=0xffcfcfcf
                background.drawing=on
                background.color=0xff414550
            )
        elif [[ -n "$icons" ]]; then
            # Has windows, not visible, unfocused monitor: gray text, no bg
            args+=(--set "space.$sid"
                drawing=on
                label="$icons"
                label.color=0xff888888
                icon.color=0xff888888
                background.drawing=off
                background.color="$TRANSPARENT"
            )
        else
            args+=(--set "space.$sid" drawing=off)
        fi
    elif [[ -n "$icons" ]]; then
        # Focused monitor, has windows, not visible
        args+=(--set "space.$sid"
            drawing=on
            label="$icons"
            background.drawing=off
            label.color="$ACCENT_COLOR"
            icon.color="$ACCENT_COLOR"
            background.color="$TRANSPARENT"
        )
    else
        args+=(--set "space.$sid" drawing=off)
    fi
done

# Move all status items to the focused monitor's bar
for item in front_app space_separator aerospace_mode calendar volume battery cpu ram wifi caffeinate; do
    args+=(--set "$item" display="$focused_display")
done

[[ ${#args[@]} -gt 0 ]] && sketchybar "${args[@]}"

# Bounce only on workspace switch
if [[ -n "$focused_item" && "$SENDER" == "aerospace_workspace_change" ]]; then
    sketchybar --set "$focused_item" y_offset=8 \
               --animate sin 10 --set "$focused_item" y_offset=0
fi
