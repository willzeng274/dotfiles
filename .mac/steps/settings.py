"""macOS settings, listed in settings.py"""
import json
import plistlib
import subprocess
import time
from pathlib import Path

import screen
from helpers import HERE, STATE, by_hand, expect, output, restart_bar, run, works
from settings import DOCK_APPS, SETTINGS, SETTINGS_THIS_MAC

BEFORE = STATE / "settings-before.json"      # values from before the first `up`
SHORTCUTS_BEFORE = STATE / "shortcuts-before.plist"
DOCK_BEFORE = STATE / "dock-before.plist"
SHORTCUTS = "com.apple.symbolichotkeys"
ACCESSIBILITY = "com.apple.universalaccess"
MENU_BAR_PAGE = "x-apple.systempreferences:com.apple.ControlCenter-Settings.extension"

PINYIN = ["com.apple.inputmethod.SCIM", "com.apple.inputmethod.SCIM.ITABC"]

# Screenshots (28, 29, 30, 184), dictation (164) and emoji (176). Shottr takes the screenshots.
SHORTCUTS_OFF = ["28", "29", "30", "164", "176", "184"]
# 31 copies an area to the clipboard. These numbers mean Cmd+Shift+4.
COPY_AREA = {"enabled": True, "value": {"type": "standard", "parameters": [52, 21, 1179648]}}


def up(mac):
    before = json.loads(BEFORE.read_text()) if BEFORE.exists() else {}
    for where, name, value, options in all_settings():
        # Only the first run saves the old value, later runs would save our own.
        before.setdefault(key(where, name, options), read(where, options).get(name))
        write(where, name, value, options)
    BEFORE.write_text(json.dumps(before, indent=1, default=str))

    set_shortcuts()
    set_dock_apps()
    if not works("defaults", "write", ACCESSIBILITY, "reduceMotion", "-bool", "true"):
        by_hand("System Settings > Accessibility > Motion > Reduce Motion on")
    show_now()
    add_pinyin()


def down(mac):
    if BEFORE.exists():
        before = json.loads(BEFORE.read_text())
        for where, name, _, options in all_settings():
            old = before.get(key(where, name, options))
            if old is None:
                works("defaults", *options, "delete", where, name)
            else:
                write(where, name, old, options)
        BEFORE.unlink()
    if SHORTCUTS_BEFORE.exists():
        run("defaults", "import", SHORTCUTS, SHORTCUTS_BEFORE)
        SHORTCUTS_BEFORE.unlink()
    if DOCK_BEFORE.exists():
        run("defaults", "import", "com.apple.dock", DOCK_BEFORE)
        DOCK_BEFORE.unlink()
    restart_dock_and_finder()


def check(mac):
    for where, name, value, options in all_settings():
        now = read(where, options).get(name)
        expect(f"{where} {name}" + ("" if same(now, value) else f" is {now}, should be {value}"), same(now, value))
    expect("Reduce Motion", same(read(ACCESSIBILITY, []).get("reduceMotion"), True))
    expect("menu bar is really hidden, so the bar touches the top", screen.menu_bar_hides())
    expect("dark mode is really on", screen.is_dark())
    expect("Pinyin keyboard", has_pinyin())


# ---- reading and writing one setting ----

def all_settings():
    for where, name, value in SETTINGS:
        yield where, name, value, []
    for where, name, value in SETTINGS_THIS_MAC:
        yield where, name, value, ["-currentHost"]


def key(where, name, options):
    return " ".join([*options, where, name])


def read(where, options):
    """All settings in one place, as a dictionary."""
    result = subprocess.run(["defaults", *options, "export", where, "-"], capture_output=True)
    return plistlib.loads(result.stdout) if result.returncode == 0 else {}


def write(where, name, value, options):
    # bool comes first, because Python also counts True as an int.
    kind = "bool" if isinstance(value, bool) else {int: "int", float: "float", str: "string"}[type(value)]
    text = str(value).lower() if kind == "bool" else str(value)
    run("defaults", *options, "write", where, name, f"-{kind}", text)


def same(now, wanted):
    if isinstance(wanted, bool):
        return str(now).lower() in (("true", "1") if wanted else ("false", "0"))
    return now == wanted or str(now) == str(wanted)


# ---- the parts that need more than one line ----

def set_shortcuts():
    if not SHORTCUTS_BEFORE.exists():
        run("defaults", "export", SHORTCUTS, SHORTCUTS_BEFORE)
    everything = read(SHORTCUTS, [])
    keys = everything.setdefault("AppleSymbolicHotKeys", {})
    for number in SHORTCUTS_OFF:
        keys[number] = {**keys.get(number, {}), "enabled": False}
    keys["31"] = COPY_AREA
    run("defaults", "import", SHORTCUTS, "-", input=plistlib.dumps(everything))


def set_dock_apps():
    if not DOCK_BEFORE.exists():
        run("defaults", "export", "com.apple.dock", DOCK_BEFORE)
    dock = read("com.apple.dock", [])
    dock["persistent-apps"] = [
        {"tile-type": "file-tile", "tile-data": {"file-data": {"_CFURLString": f"file://{app}/", "_CFURLStringType": 15}}}
        for app in DOCK_APPS if Path(app).exists()
    ]
    run("defaults", "import", "com.apple.dock", "-", input=plistlib.dumps(dock))


def show_now():
    """Make the new settings visible without logging out."""
    works("/System/Library/PrivateFrameworks/SystemAdministration.framework/Resources/activateSettings", "-u")
    screen.go_dark()
    screen.hide_menu_bar()
    restart_dock_and_finder()
    # The bar only looks for the menu bar when it starts.
    restart_bar()
    fill_menu_bar()


def fill_menu_bar():
    """Give the menu bar its background, or it is see-through and our bar shines through it.

    The saved setting is not enough. macOS only listens when the switch itself is clicked.
    """
    app, switch = "System Settings", None
    run("open", MENU_BAR_PAGE)
    for _ in range(20):
        time.sleep(0.5)
        switch = beside("Show menu bar background", output("ui", "list", app))
        if switch:
            break
    if not switch:
        by_hand("System Settings > Menu Bar > Show menu bar background, off then on")
        return
    for _ in range(2):
        run("ui", "click", *switch, stdout=subprocess.DEVNULL)
        time.sleep(1.5)
    works("osascript", "-e", f'quit app "{app}"')
    expect("menu bar has a background", same(read("NSGlobalDomain", []).get("SLSMenuBarUseBlurredAppearance"), True))


def beside(label, page):
    """Where the switch is that belongs to a label. It has no name of its own, so it is the one at the same height."""
    places = [(line, line.rsplit(" @ ", 1)[1].split()[0].split(",")) for line in page.splitlines() if " @ " in line]
    height = next((int(y) for line, (_, y) in places if label in line), None)
    if height is None:
        return None
    return next(((x, y) for line, (x, y) in places if line.startswith("CheckBox") and abs(int(y) - height) < 10), None)


def restart_dock_and_finder():
    works("killall", "Dock", "Finder", "SystemUIServer", "ControlCenter")


def add_pinyin():
    run("swift", HERE / "tools/input-sources.swift", *PINYIN)


def has_pinyin():
    return PINYIN[-1] in output("defaults", "read", "com.apple.HIToolbox", "AppleEnabledInputSources")
