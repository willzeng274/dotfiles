"""nvim config and the icon font for the bar"""
import shutil

from helpers import HERE, HOME, expect, output, run

NVIM = HOME / ".config/nvim/init.lua"
FONT = "sketchybar-app-font-otto.ttf"
FONTS = HOME / "Library/Fonts"


def up(mac):
    # All other configs are already in place, because the home folder is the repo.
    if not NVIM.exists():
        run("git", "-C", HOME, "submodule", "update", "--init")
    FONTS.mkdir(parents=True, exist_ok=True)
    shutil.copy(HERE / "fonts" / FONT, FONTS)


def down(mac):
    (FONTS / FONT).unlink(missing_ok=True)


def check(mac):
    changed = output("git", "-C", HOME, "status", "--porcelain", "--untracked-files=no", "--ignore-submodules")
    expect("configs match the repo" + (f", changed:\n{changed}" if changed else ""), not changed)
    expect("nvim config", NVIM.exists())
    expect("bar icon font", (FONTS / FONT).exists())
    # Apple's wallpaper, so it is not in the repo. Copy it from another Mac.
    expect("kitty background, ~/Downloads/monterey.png", (HOME / "Downloads/monterey.png").exists())
