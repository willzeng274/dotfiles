"""My own terminal tools: magic, space and md"""
from helpers import HOME, expect, output, run

GITHUB = "https://github.com/willzeng274"
TOOLS = ["magic", "space", "md"]
BIN = HOME / ".local/bin"


def up(mac):
    ours = output("cargo", "install", "--list", "--root", BIN.parent)
    for tool in TOOLS:
        if f"{tool} v" not in ours:
            (BIN / tool).unlink(missing_ok=True)  # copied by hand, and cargo does not replace those
        # Builds the newest version, and does nothing when that is already there.
        run("cargo", "install", "--quiet", "--locked", "--git", f"{GITHUB}/{tool}", "--root", BIN.parent, tool)


def down(mac):
    for tool in TOOLS:
        (BIN / tool).unlink(missing_ok=True)


def check(mac):
    for tool in TOOLS:
        expect(tool, (BIN / tool).exists())
