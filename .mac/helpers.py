"""Small helpers shared by all steps."""
import os
import plistlib
import shutil
import subprocess
import time
from pathlib import Path

HOME = Path.home()
HERE = Path(__file__).resolve().parent
STATE = HOME / ".local/state/mac-setup"  # old values and previous builds, used by `down`
AGENTS = HOME / "Library/LaunchAgents"

os.environ["PATH"] = f"/opt/homebrew/bin:/opt/zerobrew/bin:{HOME}/.local/bin:{os.environ['PATH']}"
STATE.mkdir(parents=True, exist_ok=True)

problems = []


# ---- printing ----

def say(text):
    print(f"  {text}")


def by_hand(text):
    print(f"  BY HAND  {text}")


def expect(label, passed):
    """Print whether something is the way it should be."""
    print(f"  {'ok      ' if passed else 'MISSING '} {label}")
    if not passed:
        problems.append(label)


# ---- running commands ----

def run(*command, **options):
    """Run a command and stop if it fails."""
    return subprocess.run([str(part) for part in command], check=True, **options)


def works(*command, timeout=20):
    """True if the command succeeds. Prints nothing."""
    try:
        return subprocess.run([str(part) for part in command], capture_output=True, timeout=timeout).returncode == 0
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False


def output(*command, timeout=60):
    """What the command prints, or an empty string if it fails."""
    try:
        result = subprocess.run([str(part) for part in command], capture_output=True, text=True, timeout=timeout)
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return ""
    return result.stdout.strip() if result.returncode == 0 else ""


def website_answers(url, seconds=5):
    return works("curl", "-fsS", "--max-time", seconds, url)


def system_events(script):
    """Ask System Events to do something. Returns None if macOS did not allow it.

    The first time, macOS shows a permission pop-up on the screen. Over SSH nobody
    sees it, so this gives up after 20 seconds.
    """
    try:
        result = subprocess.run(["osascript", "-e", f'tell application "System Events" to {script}'],
                                capture_output=True, text=True, timeout=20)
    except subprocess.TimeoutExpired:
        return None
    return result.stdout.strip() if result.returncode == 0 else None


# ---- background services (LaunchAgents) ----

def start_agent(name, command, keep_running=True):
    """Start a command now and at every login. Restart it if it stops, unless told otherwise."""
    log = str(HOME / f"Library/Logs/{name}.log")
    AGENTS.mkdir(parents=True, exist_ok=True)
    file = AGENTS / f"{name}.plist"
    file.write_bytes(plistlib.dumps({
        "Label": name,
        "ProgramArguments": [str(part) for part in command],
        "RunAtLoad": True,
        "KeepAlive": keep_running,
        "ProcessType": "Interactive",
        "StandardOutPath": log,
        "StandardErrorPath": log,
        "EnvironmentVariables": {"PATH": "/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin", "LANG": "en_US.UTF-8"},
    }))
    stop_agent(name)
    for _ in range(40):  # cloudflared finishes its open requests first, for up to 30 seconds
        if works("launchctl", "bootstrap", f"gui/{os.getuid()}", file):
            return
        time.sleep(1)
    raise SystemExit(f"could not start {name}, see {log}")


def stop_agent(name):
    works("launchctl", "bootout", f"gui/{os.getuid()}/{name}")


def remove_agent(name):
    stop_agent(name)
    (AGENTS / f"{name}.plist").unlink(missing_ok=True)


def agent_is_running(name):
    return "state = running" in output("launchctl", "print", f"gui/{os.getuid()}/{name}")


def restart_bar():
    works("launchctl", "kickstart", "-k", f"gui/{os.getuid()}/sh.brew.sketchybar")


def delete(path):
    """Delete a file or folder if it exists."""
    if path.is_dir() and not path.is_symlink():
        shutil.rmtree(path)
    else:
        path.unlink(missing_ok=True)
