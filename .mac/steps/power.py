"""Never sleep, and start again after a power cut"""
from helpers import STATE, expect, output, run, say

ALWAYS_ON = {"sleep": 0, "displaysleep": 0, "disksleep": 0, "standby": 0, "powernap": 0, "womp": 1}


def up(mac):
    if not mac.always_on:
        return say("this Mac is allowed to sleep")
    before = STATE / "power-before.txt"
    if not before.exists():
        before.write_text(output("pmset", "-g", "custom"))
    for name, value in ALWAYS_ON.items():
        run("sudo", "pmset", "-a", name, value)
    if can_restart_itself():
        run("sudo", "pmset", "-a", "autorestart", 1)


def down(mac):
    run("sudo", "pmset", "restoredefaults")
    say(f"the values from before are in {STATE / 'power-before.txt'}")


def check(mac):
    if not mac.always_on:
        return say("this Mac is allowed to sleep")
    expect("never sleeps", current("sleep") == {"0"})
    expect("display stays on", current("displaysleep") == {"0"})
    if can_restart_itself():
        expect("starts again after a power cut", current("autorestart") == {"1"})
    if mac.restarts_alone:
        # With FileVault on, a restart waits until someone types the password.
        expect("FileVault is off", "Off" in output("fdesetup", "status"))


def current(name):
    """The values of one setting, on battery and on power."""
    lines = [line.split() for line in output("pmset", "-g", "custom").splitlines()]
    return {line[1] for line in lines if line and line[0] == name}


def can_restart_itself():
    return "autorestart" in output("pmset", "-g", "cap")
