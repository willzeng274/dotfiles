"""Keep AI files out of Spotlight

Spotlight has no command for this. The list is a file macOS only reads when the indexer
starts, so the indexer is restarted right after the edit.
"""
import plistlib
import subprocess
import time

from helpers import HOME, by_hand, expect, run, say

LIST = "/System/Volumes/Data/.Spotlight-V100/VolumeConfiguration.plist"
FOLDERS = [
    ".ai-proxy",
    ".claude",
    ".codex",
    ".colima",
    ".local/share/claude",
    ".local/share/models",
    "Documents/Codex",
    "Library/Application Support/Claude",
    "Library/Application Support/Codex",
    "Library/Application Support/OpenAI",
    "Library/Application Support/com.openai.codex",
    "usage-dashboard",
]


def existing_folders():
    return {str(HOME / folder) for folder in FOLDERS if (HOME / folder).is_dir()}


def read(*sudo_options):
    result = subprocess.run(["sudo", *sudo_options, "cat", LIST], capture_output=True)
    return plistlib.loads(result.stdout) if result.returncode == 0 else None


def write(config, excluded):
    config["Exclusions"] = sorted(excluded)
    run("sudo", "tee", LIST, input=plistlib.dumps(config), stdout=subprocess.DEVNULL)
    run("sudo", "killall", "-9", "mds")
    time.sleep(10)
    if set(read()["Exclusions"]) != excluded:
        raise SystemExit("Spotlight put its old list back, run this step again")
    run("sudo", "mdutil", "-E", "/System/Volumes/Data")  # otherwise old entries stay searchable


def up(mac):
    run("sudo", "-v")
    config = read()
    before = set(config.get("Exclusions", []))
    if existing_folders() <= before:
        say("already hidden")
        return
    write(config, before | existing_folders())


def down(mac):
    run("sudo", "-v")
    config = read()
    write(config, set(config.get("Exclusions", [])) - {str(HOME / folder) for folder in FOLDERS})


def check(mac):
    config = read("-n")
    if config is None:
        by_hand("run `sudo -v` first to check Spotlight")
        return
    for folder in sorted(existing_folders()):
        expect(f"Spotlight skips {folder}", folder in config.get("Exclusions", []))
