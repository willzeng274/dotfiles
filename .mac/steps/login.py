"""Apps that open at login"""
from pathlib import Path

from helpers import by_hand, expect, system_events

APPS = ["AeroSpace", "Control", "Clop", "Homerow", "Raycast", "Shottr", "Notion"]


def up(mac):
    now = login_items()
    for app in installed_apps():
        if app not in now:
            system_events(f'make login item with properties {{path:"/Applications/{app}.app", hidden:false}}')
    remind()


def down(mac):
    for app in APPS:
        system_events(f'delete login item "{app}"')


def check(mac):
    now = login_items()
    for app in installed_apps():
        expect(f"{app} opens at login", app in now)
    remind()


def login_items():
    items = system_events("get the name of every login item")
    if items is None:
        raise SystemExit('Click Allow on the "System Events" pop-up on this Mac\'s screen, then run this again.')
    return items.split(", ")


def installed_apps():
    return [app for app in APPS if Path(f"/Applications/{app}.app").exists()]


def remind():
    by_hand("Privacy & Security > Accessibility: AeroSpace, borders, Control, Homerow, Raycast, Shottr, Clop")
    by_hand("Privacy & Security > Screen Recording: AeroSpace, Shottr, Rex")
