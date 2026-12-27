"""Never sleep, and start again after a power cut"""
from pathlib import Path

from helpers import AGENTS, STATE, expect, output, remove_agent, run, say, start_agent

ALWAYS_ON = {"sleep": 0, "displaysleep": 0, "disksleep": 0, "standby": 0, "powernap": 0, "womp": 1}

# Amphetamine's Power Protect keeps a laptop awake with the lid closed. Amphetamine applies it
# to a session started by hand, and forgets it for the one it starts itself at login.
LID_AGENT = "dev.wzeng.awake-with-lid-closed"
POWER_PROTECT = Path("/etc/sudoers.d/amphetamine_PowerProtect")


def up(mac):
    if POWER_PROTECT.exists():
        start_agent(LID_AGENT, ["/usr/bin/sudo", "-n", "/usr/bin/pmset", "-a", "disablesleep", 1], keep_running=False)
    if not mac.always_on:
        return say("this Mac is allowed to sleep")
    before = STATE / "power-before.txt"
    if not before.exists():
        before.write_text(output("pmset", "-g", "custom"))
    for name, value in ALWAYS_ON.items():
        run("sudo", "pmset", "-a", name, value)
    if can_restart_itself():
        run("sudo", "pmset", "-a", "autorestart", 1)
    if mac.awake_when_closed:
        run("sudo", "pmset", "-a", "disablesleep", 1)


def down(mac):
    remove_agent(LID_AGENT)
    run("sudo", "pmset", "restoredefaults")
    run("sudo", "pmset", "-a", "disablesleep", 0)
    say(f"the values from before are in {STATE / 'power-before.txt'}")


def check(mac):
    if POWER_PROTECT.exists():
        expect("stays awake with the lid closed", "SleepDisabled\t\t1" in output("pmset", "-g"))
        expect("does so after a restart too", (AGENTS / f"{LID_AGENT}.plist").exists())
    if not mac.always_on:
        return say("this Mac is allowed to sleep")
    expect("never sleeps", current("sleep") == {"0"})
    expect("display stays on", current("displaysleep") == {"0"})
    if can_restart_itself():
        expect("starts again after a power cut", current("autorestart") == {"1"})
    if mac.awake_when_closed:
        expect("stays awake with the lid closed", "SleepDisabled\t\t1" in output("pmset", "-g"))
    if mac.restarts_alone:
        expect("logs in by itself", output("defaults", "read", "/Library/Preferences/com.apple.loginwindow", "autoLoginUser") != "")
        # With FileVault on, a restart waits until someone types the password.
        expect("FileVault is off", "Off" in output("fdesetup", "status"))


def current(name):
    """The values of one setting, on battery and on power."""
    lines = [line.split() for line in output("pmset", "-g", "custom").splitlines()]
    return {line[1] for line in lines if line and line[0] == name}


def can_restart_itself():
    return "autorestart" in output("pmset", "-g", "cap")
