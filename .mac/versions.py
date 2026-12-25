"""Record what each Mac has installed, and compare the Macs."""
import plistlib
from pathlib import Path

from helpers import HERE, HOME, output, run, say, works

FOLDER = HERE / "versions"
OUR_APPS = ("AeroSpace", "Control", "Rex")


def update(mac):
    run("brew", "update")
    run("brew", "upgrade", "--formula")
    # "greedy" includes apps that update themselves, which Homebrew skips otherwise.
    for app in output("brew", "outdated", "--cask", "--greedy-auto-updates", "--quiet").split():
        if app in mac.skip_updates:
            say(f"skipped {app}")
        elif not works("brew", "upgrade", "--cask", app, timeout=3600):
            say(f"failed: {app}, run `brew upgrade --cask {app}` to see why")

    for tool, command in {
        "zb": ("zb", "upgrade"),
        "mas": ("mas", "upgrade"),
        "bun": ("bun", "update", "-g"),
        "uv": ("uv", "tool", "upgrade", "--all"),
    }.items():
        if works("which", tool):
            run(*command, cwd=HOME)
    run("brew", "cleanup", "--prune=all")
    remove_broken_links()
    # Codex's background service has its own copy of Codex. An older one breaks its connections.
    if works("codex", "app-server", "daemon", "version"):
        run("codex", "app-server", "daemon", "update", "--from-cli", "--yes", capture_output=True)


def remove_broken_links():
    """Completions left behind by a removed app make every new terminal print an error."""
    for folder in ("share/zsh/site-functions", "share/fish/vendor_completions.d", "etc/bash_completion.d"):
        for link in Path("/opt/homebrew", folder).glob("*"):
            if link.is_symlink() and not link.exists():
                link.unlink()


def installed():
    """Every installed package and its version."""
    found = {"macos": output("sw_vers", "-productVersion")}
    for label, folder in {
        "formula": "/opt/homebrew/Cellar",
        "zerobrew": "/opt/zerobrew/Cellar",
        "cask": "/opt/homebrew/Caskroom",
    }.items():
        for package in sorted(Path(folder).glob("*")):
            versions = [item for item in package.glob("*") if not item.name.startswith(".")]
            if versions:
                newest = max(versions, key=lambda item: item.stat().st_mtime)
                found[f"{label}/{package.name}"] = newest.name
    for app in OUR_APPS:
        info = Path(f"/Applications/{app}.app/Contents/Info.plist")
        if info.exists():
            found[f"app/{app}"] = plistlib.loads(info.read_bytes())["CFBundleShortVersionString"]
    return found


def record(mac):
    file = FOLDER / f"{mac.name}.txt"
    file.write_text("".join(f"{name} {version}\n" for name, version in sorted(installed().items())))
    say(f"wrote {file}")


def drift():
    """Print software that is on more than one Mac with different versions."""
    seen = {}  # name -> {mac: version}
    for mac in ("m3", "m4", "m5", "mini"):
        file = FOLDER / f"{mac}.txt"
        for line in file.read_text().splitlines() if file.exists() else []:
            name, version = line.split(" ", 1)
            # The same tool can come from Homebrew on one Mac and zerobrew on another.
            name = name.replace("formula/", "").replace("zerobrew/", "")
            seen.setdefault(name, {})[mac] = version

    for name, by_mac in sorted(seen.items()):
        if len(set(by_mac.values())) > 1:
            print(f"{name:32}" + "  ".join(f"{mac} {version}" for mac, version in by_mac.items()))
