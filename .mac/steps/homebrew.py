"""Command Line Tools and Homebrew"""
from pathlib import Path

from helpers import expect, run, works

BREW = Path("/opt/homebrew/bin/brew")
SCRIPTS = "https://raw.githubusercontent.com/Homebrew/install/HEAD"


def up(mac):
    if not works("xcode-select", "-p"):
        run("xcode-select", "--install")
        raise SystemExit("Click Install in the window that opened, then run this again.")
    if not BREW.exists():
        run("/bin/bash", "-c", f'/bin/bash -c "$(curl -fsSL {SCRIPTS}/install.sh)"')


def down(mac):
    run("/bin/bash", "-c", f'/bin/bash -c "$(curl -fsSL {SCRIPTS}/uninstall.sh)"')


def check(mac):
    expect("Command Line Tools", works("xcode-select", "-p"))
    expect("Homebrew", BREW.exists())
