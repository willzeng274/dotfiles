"""Our own builds of AeroSpace, borders and kapc"""
import hashlib
import os
import tempfile
import time
from pathlib import Path

from helpers import HERE, HOME, STATE, delete, expect, run, say, works

PINNED = HERE / "versions/builds.txt"            # written by publish-build
DOWNLOADS = HOME / ".local/share/mac-builds"
BUILT_ON = os.environ.get("BUILD_HOST", "user@usersM3-Pro.local")
HISTORY = STATE / "builds"                       # version and checksum of the last two builds of each app
AEROSPACE_COMMAND = Path("/opt/homebrew/bin/aerospace")
REGISTER = ("/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework"
            "/Support/lsregister")


def up(mac):
    HISTORY.mkdir(parents=True, exist_ok=True)
    for name, version, checksum in pinned():
        if app(name).exists() and installed(name) == checksum:
            continue
        install(name, version, checksum)
        write_history(name, [*history(name), (version, checksum)][-2:])
        say(f"installed {name} {version}")


def down(mac):
    for name, _, _ in pinned():
        if len(history(name)) < 2:
            continue
        version, checksum = history(name)[0]
        install(name, version, checksum)
        write_history(name, [(version, checksum)])
        say(f"put {name} {version} back")


def check(mac):
    for name, version, checksum in pinned():
        expect(f"{name} {version}", installed(name) == checksum)
        expect(f"{name} signature", works("codesign", "--verify", "--deep", "--strict", app(name)))


def pinned():
    """(name, version, checksum) of each build this Mac should have."""
    lines = [line.split() for line in PINNED.read_text().splitlines() if not line.startswith("#")]
    return [(name, version, checksum) for name, version, _, checksum in lines]


def app(name):
    return Path(f"/Applications/{name}.app")


def history(name):
    """(version, checksum) of what was installed here, the newest last."""
    file = HISTORY / name
    return [tuple(line.split()) for line in file.read_text().splitlines()] if file.exists() else []


def write_history(name, builds):
    (HISTORY / name).write_text("".join(f"{version} {checksum}\n" for version, checksum in builds))


def installed(name):
    return history(name)[-1][-1] if history(name) else ""


def install(name, version, checksum):
    """There is only ever one copy of the app. macOS gives permissions such as Local Network
    to one build, and with several copies around that can be the wrong one."""
    zip_file = download(name, version, checksum)
    quit_app(name)
    delete(app(name))
    unpack(zip_file, name)
    works(REGISTER, "-f", app(name))
    open_app(name)


def download(name, version, checksum):
    DOWNLOADS.mkdir(parents=True, exist_ok=True)
    file = DOWNLOADS / f"{name}-{version}.zip"
    if not file.exists():
        run("scp", "-q", f"{BUILT_ON}:.local/share/mac-builds/{file.name}", file)
    if hashlib.sha256(file.read_bytes()).hexdigest() != checksum:
        raise SystemExit(f"{file} is not the pinned build. Delete it and try again.")
    return file


def unpack(zip_file, name):
    with tempfile.TemporaryDirectory() as folder:
        run("ditto", "-x", "-k", zip_file, folder)
        app(name).parent.mkdir(parents=True, exist_ok=True)
        run("ditto", Path(folder, f"{name}.app"), app(name))
        command = Path(folder, "aerospace")  # AeroSpace also has a terminal command
        if command.exists():
            AEROSPACE_COMMAND.unlink(missing_ok=True)
            run("ditto", command, AEROSPACE_COMMAND)


def quit_app(name):
    # Quit this way, AeroSpace remembers which window is on which workspace.
    if name == "AeroSpace" and works("aerospace", "quit-server"):
        time.sleep(2)
    works("pkill", "-f", f"{app(name)}/Contents/MacOS/")
    time.sleep(1)


def open_app(name):
    if name != "borders":  # the services step starts it
        # Just after an app was replaced, macOS can refuse to open it for a moment.
        for _ in range(5):
            if works("open", app(name)):
                return
            time.sleep(1)
        run("open", app(name))
