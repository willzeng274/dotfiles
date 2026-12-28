"""My own terminal tools: magic, space and md"""
from helpers import HOME, expect, run

GITHUB = "https://github.com/willzeng274"
TOOLS = ["magic", "space", "md"]
BIN = HOME / ".local/bin"


def up(mac):
    # Builds the newest version, and does nothing when that is already there.
    for tool in TOOLS:
        run("cargo", "install", "--quiet", "--locked", "--git", f"{GITHUB}/{tool}", "--root", BIN.parent, tool)


def down(mac):
    for tool in TOOLS:
        (BIN / tool).unlink(missing_ok=True)


def check(mac):
    for tool in TOOLS:
        expect(tool, (BIN / tool).exists())
