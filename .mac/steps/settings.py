"""macOS settings, listed in settings.py"""
import json
import plistlib
import subprocess

from helpers import STATE, by_hand, expect, run, system_events, works
from settings import SETTINGS, SETTINGS_THIS_MAC

BEFORE = STATE / "settings-before.json"      # values from before the first `up`
SHORTCUTS_BEFORE = STATE / "shortcuts-before.plist"
SHORTCUTS = "com.apple.symbolichotkeys"
ACCESSIBILITY = "com.apple.universalaccess"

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
    if not works("defaults", "write", ACCESSIBILITY, "reduceMotion", "-bool", "true"):
        by_hand("System Settings > Accessibility > Motion > Reduce Motion on")
    show_now()
    remind()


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
    restart_dock_and_finder()


def check(mac):
    for where, name, value, options in all_settings():
        now = read(where, options).get(name)
        expect(f"{where} {name}" + ("" if same(now, value) else f" is {now}, should be {value}"), same(now, value))
    expect("Reduce Motion", same(read(ACCESSIBILITY, []).get("reduceMotion"), True))
    remind()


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


def show_now():
    """Make the new settings visible without logging out."""
    works("/System/Library/PrivateFrameworks/SystemAdministration.framework/Resources/activateSettings", "-u")
    dark = system_events("tell appearance preferences to set dark mode to true")
    if dark is None:
        by_hand("log out and in, so dark mode and the hidden menu bar show up")
    else:
        # Off and on again, otherwise the bar sits too low.
        system_events("tell dock preferences to set autohide menu bar to false")
        system_events("tell dock preferences to set autohide menu bar to true")
    restart_dock_and_finder()


def restart_dock_and_finder():
    works("killall", "Dock", "Finder", "SystemUIServer", "ControlCenter")


def remind():
    by_hand("System Settings > Menu Bar > Show menu bar background, off then on")
    by_hand("System Settings > Keyboard > Input Sources, add Pinyin")
