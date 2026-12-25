"""nvim config and the icon font for the bar"""
import shutil
import time

import screen
from helpers import HERE, HOME, expect, output, run, works

NVIM = HOME / ".config/nvim/init.lua"
FONT = "sketchybar-app-font-otto.ttf"
FONTS = HOME / "Library/Fonts"
# The families that the bar, kitty and VS Code ask for
USED = ["Hack Nerd Font", "SF Pro", "sketchybar-app-font-otto", "JetBrainsMono Nerd Font"]


def up(mac):
    # All other configs are already in place, because the home folder is the repo.
    if not NVIM.exists():
        run("git", "-C", HOME, "submodule", "update", "--init")
    FONTS.mkdir(parents=True, exist_ok=True)
    shutil.copy(HERE / "fonts" / FONT, FONTS)
    if not all(screen.font_loads(family) for family in USED):
        # Fonts installed over SSH stay unknown until the font service restarts.
        works("killall", "fontd")
        time.sleep(5)


def down(mac):
    (FONTS / FONT).unlink(missing_ok=True)


def check(mac):
    changed = output("git", "-C", HOME, "status", "--porcelain", "--untracked-files=no", "--ignore-submodules")
    expect("configs match the repo" + (f", changed:\n{changed}" if changed else ""), not changed)
    expect("nvim config", NVIM.exists())
    for family in USED:
        expect(f"font {family}", screen.font_loads(family))
    # Apple's wallpaper, so it is not in the repo. Copy it from another Mac.
    expect("kitty background, ~/Downloads/monterey.png", (HOME / "Downloads/monterey.png").exists())
