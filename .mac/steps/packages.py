"""Command line tools, apps and fonts"""
import re
import tempfile
from pathlib import Path

from helpers import HERE, HOME, expect, output, run, say, works

REX_UPDATES = "https://blob.superlogical.com/public/rex-app/stable-arm64/appcast.xml"
CLAUDE = HOME / ".local/bin/claude"
REX = Path("/Applications/Rex.app")
NODE = HOME / ".local/share/fnm/aliases/default"
CLONES = {
    HOME / ".antidote": "https://github.com/mattmc3/antidote.git",
    HOME / "fzf-git.sh": "https://github.com/junegunn/fzf-git.sh.git",
}


# Homebrew only runs software from other people's lists after it is told that this is fine.
TRUSTED = ["felixkratz/formulae/sketchybar"]


def up(mac):
    for name in TRUSTED:
        works("brew", "trust", "--formula", name)  # older versions of Homebrew do not know this
    for kind, name in missing(mac):
        say(f"installing {name}")
        run("brew", "install", f"--{kind}", name)
    if not REX.exists():
        install_rex()
    if not CLAUDE.exists():
        run("/bin/bash", "-c", "curl -fsSL https://claude.ai/install.sh | bash")
    for folder, url in CLONES.items():
        if not folder.exists():
            run("git", "clone", "--depth", 1, url, folder)
    if not NODE.exists():
        run("fnm", "install", "--lts")
        run("fnm", "default", "lts-latest")


def down(mac):
    say("Nothing is removed. To remove everything yourself:")
    for file in package_lists(mac):
        say(f"brew bundle list --all --file {file} | xargs brew uninstall")


def check(mac):
    not_installed = missing(mac)
    for _, name in not_installed:
        expect(name, False)
    if not not_installed:
        expect("everything in the package lists", True)
    expect("Rex", REX.exists())
    expect("Claude Code", CLAUDE.exists())


def package_lists(mac):
    """The M3 has its own full list. The others share one and add a few."""
    folder = HERE / "packages"
    if mac.name == "m3":
        return [folder / "m3.Brewfile"]
    return [folder / "base.Brewfile", folder / f"{mac.name}.Brewfile"]


def missing(mac):
    """Packages in the lists that are not installed, as ("formula" or "cask", name)."""
    result = []
    for file in package_lists(mac):
        for kind, name in re.findall(r'^(brew|cask) "([^"]+)"', file.read_text(), re.MULTILINE):
            short = name.split("/")[-1]
            if kind == "cask":
                places = [f"/opt/homebrew/Caskroom/{short}"]
            else:
                places = [f"/opt/homebrew/opt/{short}", f"/opt/zerobrew/opt/{short}"]
            if not any(Path(place).exists() for place in places):
                result.append(("cask" if kind == "cask" else "formula", name))
    return result


def install_rex():
    """Rex is not on Homebrew. Its update feed lists the newest version first."""
    say("installing Rex")
    download = re.search(r'https://[^"]+\.dmg', output("curl", "-fsSL", REX_UPDATES)).group()
    with tempfile.TemporaryDirectory() as folder:
        image, disk = Path(folder, "Rex.dmg"), Path(folder, "disk")
        run("curl", "-fsSL", "-o", image, download)
        run("hdiutil", "attach", "-quiet", "-nobrowse", "-mountpoint", disk, image)
        try:
            run("spctl", "--assess", disk / "Rex.app")  # signed and checked by Apple
            run("ditto", disk / "Rex.app", REX)
        finally:
            run("hdiutil", "detach", "-quiet", disk)
