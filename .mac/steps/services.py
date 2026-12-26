"""The bar (sketchybar) and window borders"""
from helpers import HOME, agent_is_running, expect, remove_agent, run, start_agent, works
from steps.builds import app

BORDERS = "dev.wzeng.borders"


def up(mac):
    # Homebrew's borders would draw a second border around every window.
    works("brew", "services", "stop", "borders")
    run("brew", "services", "start", "sketchybar")
    (HOME / f"Library/Logs/{BORDERS}.log").unlink(missing_ok=True)
    start_agent(BORDERS, [app("borders") / "Contents/MacOS/borders"])


def down(mac):
    run("brew", "services", "stop", "sketchybar")
    remove_agent(BORDERS)


def check(mac):
    expect("sketchybar is running", works("pgrep", "-x", "sketchybar"))
    expect("borders is running", agent_is_running(BORDERS))
    log = HOME / f"Library/Logs/{BORDERS}.log"
    expect("borders uses ~/.config/borders/bordersrc", not log.exists() or "not found" not in log.read_text())
    expect("Homebrew's borders is off", not agent_is_running("sh.brew.borders"))
