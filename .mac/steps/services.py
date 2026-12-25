"""The bar (sketchybar) and window borders"""
from helpers import agent_is_running, expect, remove_agent, run, start_agent, works
from steps.builds import app

BORDERS = "dev.wzeng.borders"


def up(mac):
    # Homebrew's borders would draw a second border around every window.
    works("brew", "services", "stop", "borders")
    run("brew", "services", "start", "sketchybar")
    start_agent(BORDERS, [app("AeroSpaceBorders") / "Contents/MacOS/borders"])


def down(mac):
    run("brew", "services", "stop", "sketchybar")
    remove_agent(BORDERS)


def check(mac):
    expect("sketchybar is running", works("pgrep", "-x", "sketchybar"))
    expect("borders is running", agent_is_running(BORDERS))
    expect("Homebrew's borders is off", not agent_is_running("sh.brew.borders"))
