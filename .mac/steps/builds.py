"""Our own builds of AeroSpace, borders and Control"""
import hashlib
import os
import shutil
import tempfile
import time
from pathlib import Path

from helpers import HERE, HOME, STATE, delete, expect, run, say, works

PINNED = HERE / "versions/builds.txt"            # written by publish-build
DOWNLOADS = HOME / ".local/share/mac-builds"
BUILT_ON = os.environ.get("BUILD_HOST", "user@usersM3-Pro.local")
PREVIOUS = STATE / "builds"                      # one older copy of each app, for `down`
AEROSPACE_COMMAND = Path("/opt/homebrew/bin/aerospace")


def up(mac):
    PREVIOUS.mkdir(exist_ok=True)
    for name, version, checksum in pinned(mac):
        if app(name).exists() and installed(name) == checksum:
            continue
        zip_file = download(name, version, checksum)

        quit_app(name)
        if app(name).exists():
            delete(PREVIOUS / f"{name}.app")
            shutil.move(app(name), PREVIOUS / f"{name}.app")
        unpack(zip_file, name)
        (PREVIOUS / name).write_text(checksum)
        open_app(name)
        say(f"installed {name} {version}")


def down(mac):
    for name, _, _ in pinned(mac):
        old = PREVIOUS / f"{name}.app"
        if not old.exists():
            continue
        quit_app(name)
        delete(app(name))
        shutil.move(old, app(name))
        if name == "AeroSpace" and (PREVIOUS / "aerospace").exists():
            shutil.move(PREVIOUS / "aerospace", AEROSPACE_COMMAND)
        (PREVIOUS / name).unlink(missing_ok=True)
        open_app(name)
        say(f"put the previous {name} back")


def check(mac):
    for name, version, checksum in pinned(mac):
        expect(f"{name} {version}", installed(name) == checksum)
        expect(f"{name} signature", works("codesign", "--verify", "--deep", "--strict", app(name)))


def pinned(mac):
    """(name, version, checksum) of each build this Mac should have."""
    lines = [line.split() for line in PINNED.read_text().splitlines() if not line.startswith("#")]
    return [(name, version, checksum) for name, version, _, checksum in lines if name not in mac.skip_builds]


def app(name):
    if name == "AeroSpaceBorders":
        return HOME / ".local/opt/jankyborders-aerospace/AeroSpaceBorders.app"
    return Path(f"/Applications/{name}.app")


def installed(name):
    """Checksum of the build that was installed last."""
    file = PREVIOUS / name
    return file.read_text().strip() if file.exists() else ""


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
            if AEROSPACE_COMMAND.exists():
                shutil.copy2(AEROSPACE_COMMAND, PREVIOUS / "aerospace")
                AEROSPACE_COMMAND.unlink()
            run("ditto", command, AEROSPACE_COMMAND)


def quit_app(name):
    # Quit this way, AeroSpace remembers which window is on which workspace.
    if name == "AeroSpace" and works("aerospace", "quit-server"):
        time.sleep(2)
    works("pkill", "-f", f"{app(name)}/Contents/MacOS/")
    time.sleep(1)


def open_app(name):
    if name != "AeroSpaceBorders":  # the services step starts borders
        run("open", app(name))
