"""Chrome extensions"""
import json

from helpers import HOME, by_hand, expect

CHROME = HOME / "Library/Application Support/Google/Chrome"
WANTED = CHROME / "External Extensions"
STORE = {"external_update_url": "https://clients2.google.com/service/update2/crx"}
EXTENSIONS = {
    "1Password": "aeblfdkhhhdcdjpifhhbdiojplfjncoa",
    "Claude": "fcoeoabgfenejglbffodgkkbkcdhcgfn",
    "ChatGPT": "hehggadaopoacecdllhhajmbjkdcmajg",
}


def up(mac):
    # Chrome gets them the next time it starts.
    WANTED.mkdir(parents=True, exist_ok=True)
    for extension in EXTENSIONS.values():
        (WANTED / f"{extension}.json").write_text(json.dumps(STORE))
    by_hand("open Chrome and press Enable for each new extension")


def down(mac):
    for extension in EXTENSIONS.values():
        (WANTED / f"{extension}.json").unlink(missing_ok=True)


def check(mac):
    for name, extension in EXTENSIONS.items():
        expect(f"Chrome has {name}", any(CHROME.glob(f"*/Extensions/{extension}")))
