"""Apps that open at login"""
from pathlib import Path

from helpers import expect, output, run, say, system_events

APPS = ["AeroSpace", "Control", "Clop", "Homerow", "Raycast", "Shottr", "Notion"]
TAILSCALE = "io.tailscale.ipn.macsys"  # manages its own login item and deletes ours


def up(mac):
    now = login_items()
    for app in installed_apps():
        if app not in now:
            system_events(f'make login item with properties {{path:"/Applications/{app}.app", hidden:false}}')
    if mac.restarts_alone:
        run("defaults", "write", TAILSCALE, "TailscaleStartOnLogin", "-bool", "true")
        say("Tailscale uses this the next time it opens")


def down(mac):
    for app in APPS:
        system_events(f'delete login item "{app}"')


def check(mac):
    now = login_items()
    for app in installed_apps():
        expect(f"{app} opens at login", app in now)
    if mac.restarts_alone:
        expect("Tailscale opens at login", output("defaults", "read", TAILSCALE, "TailscaleStartOnLogin") == "1")


def login_items():
    items = system_events("get the name of every login item")
    if items is None:
        raise SystemExit('Click Allow on the "System Events" pop-up on this Mac\'s screen, then run this again.')
    return items.split(", ")


def installed_apps():
    return [app for app in APPS if Path(f"/Applications/{app}.app").exists()]

