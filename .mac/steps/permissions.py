"""Privacy permissions, and the tools to grant them

macOS does not let scripts grant these. Grant Permissions.app shows what is missing, and
the missing apps can be dragged into System Settings in one go.

Once "SSH sessions" has Accessibility, `ui` can click, type and drag on this Mac over SSH.
"""
import subprocess
from pathlib import Path

from helpers import HERE, HOME, by_hand, expect, run

APP = Path("/Applications/Grant Permissions.app")
UI = HOME / ".local/bin/ui"
TOOLS = HERE / "tools"
DATABASE = "/Library/Application Support/com.apple.TCC/TCC.db"
SSH = "/usr/libexec/sshd-keygen-wrapper"

ACCESSIBILITY = {
    "AeroSpace": "bobko.aerospace",
    "borders": "dev.wzeng.borders",
    "Control": "app.crossbar.desktop",
    "Homerow": "com.superultra.Homerow",
    "Raycast": "com.raycast.macos",
    "Shottr": "cc.ffitch.shottr",
    "Clop": "com.lowtechguys.Clop",
    "Rex": "com.superlogical.rex",
    "Codex Computer Use": "com.openai.sky.CUAService",
    "SSH sessions": SSH,
}
SCREEN_RECORDING = {
    "AeroSpace": "bobko.aerospace",
    "Control": "app.crossbar.desktop",
    "Shottr": "cc.ffitch.shottr",
    "Rex": "com.superlogical.rex",
    "Codex Computer Use": "com.openai.sky.CUAService",
}


def up(mac):
    UI.parent.mkdir(parents=True, exist_ok=True)
    run("swiftc", "-O", TOOLS / "ui.swift", "-o", UI)

    program = APP / "Contents/MacOS/GrantPermissions"
    program.parent.mkdir(parents=True, exist_ok=True)
    run("cp", TOOLS / "grant-permissions/Info.plist", APP / "Contents")
    run("swiftc", "-O", "-parse-as-library", TOOLS / "grant-permissions/main.swift", "-o", program)
    run("codesign", "--force", "--sign", "-", APP, capture_output=True)
    run("open", APP)
    by_hand("drag each row of Grant Permissions into System Settings")


def down(mac):
    UI.unlink(missing_ok=True)
    run("rm", "-r", APP)


def check(mac):
    result = subprocess.run(
        ["sqlite3", DATABASE, "select service || ' ' || client from access where auth_value = 2"],
        capture_output=True, text=True)
    if result.returncode != 0:
        by_hand("give this terminal Full Disk Access to check permissions")
        return
    granted = result.stdout
    for name, client in ACCESSIBILITY.items():
        expect(f"{name} has Accessibility", f"kTCCServiceAccessibility {client}" in granted)
    for name, client in SCREEN_RECORDING.items():
        expect(f"{name} has Screen Recording", f"kTCCServiceScreenCapture {client}" in granted)
