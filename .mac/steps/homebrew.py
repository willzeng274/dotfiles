"""Command Line Tools and Homebrew"""
import re
from pathlib import Path

from helpers import expect, output, run, works

BREW = Path("/opt/homebrew/bin/brew")
ASKED = Path("/tmp/.com.apple.dt.CommandLineTools.installondemand.in-progress")
SCRIPTS = "https://raw.githubusercontent.com/Homebrew/install/HEAD"


def up(mac):
    if not works("xcode-select", "-p"):
        install_tools()
    if not BREW.exists():
        run("/bin/bash", "-c", f'NONINTERACTIVE=1 /bin/bash -c "$(curl -fsSL {SCRIPTS}/install.sh)"')


def install_tools():
    """Without a window. Software Update only offers the tools while this file is there."""
    ASKED.touch()
    try:
        offered = re.findall(r"Label: (Command Line Tools.*)", output("softwareupdate", "--list", timeout=300))
        run("sudo", "softwareupdate", "--install", sorted(offered)[-1])
    finally:
        ASKED.unlink()


def down(mac):
    run("/bin/bash", "-c", f'/bin/bash -c "$(curl -fsSL {SCRIPTS}/uninstall.sh)"')


def check(mac):
    expect("Command Line Tools", works("xcode-select", "-p"))
    expect("Homebrew", BREW.exists())
