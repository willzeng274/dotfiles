"""Privacy permissions, and the tools to grant them

macOS does not let scripts grant these. Grant Permissions.app shows what is missing, and
the missing apps can be dragged into System Settings in one go.

Once "SSH sessions" has Accessibility, `ui` can click, type and drag on this Mac over SSH.
"""
import subprocess
import tempfile
from pathlib import Path

from helpers import HERE, HOME, by_hand, expect, run, works

APP = Path("/Applications/Grant Permissions.app")
UI = HOME / ".local/bin/ui"
TOOLS = HERE / "tools"
DATABASE = "/Library/Application Support/com.apple.TCC/TCC.db"
SSH = "/usr/libexec/sshd-keygen-wrapper"

ACCESSIBILITY = {
    "AeroSpace": "bobko.aerospace",
    "borders": "dev.wzeng.borders",
    "kapc": "dev.wzeng.kapc",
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
    "kapc": "dev.wzeng.kapc",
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
        ["sqlite3", DATABASE, "select service, client, hex(csreq) from access where auth_value = 2"],
        capture_output=True, text=True)
    if result.returncode != 0:
        by_hand("give this terminal Full Disk Access to check permissions")
        return
    granted = {(service, client): signature for service, client, signature in
               (line.split("|") for line in result.stdout.splitlines())}
    for title, service, clients in (("Accessibility", "Accessibility", ACCESSIBILITY),
                                    ("Screen Recording", "ScreenCapture", SCREEN_RECORDING)):
        for name, client in clients.items():
            signature = granted.get((f"kTCCService{service}", client))
            expect(f"{name} has {title}", signature is not None)
            if signature and is_outdated(name, signature):
                expect(f"{name} is still signed as it was when it got {title}", False)
                by_hand(f"tccutil reset {service} {client}, then allow {name} again")


def is_outdated(name, signature):
    """macOS remembers how an app was signed. After it is signed by someone else, the switch
    in System Settings stays on, and does nothing."""
    app = Path(f"/Applications/{name}.app")
    if not app.exists():
        return False
    with tempfile.NamedTemporaryFile() as file:
        file.write(bytes.fromhex(signature))
        file.flush()
        return not works("codesign", "--verify", f"-R={requirement(file.name)}", app)


def requirement(file):
    """The rule in this file as text, such as `identifier "dev.wzeng.kapc" and ...`."""
    return subprocess.run(["csreq", "-r", file, "-t"], capture_output=True, text=True).stdout.strip()
