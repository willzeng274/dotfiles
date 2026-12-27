"""What is different about each Mac."""
from dataclasses import dataclass


@dataclass
class Mac:
    name: str
    always_on: bool = True        # never sleeps
    restarts_alone: bool = False  # must come back after a power cut with nobody there
    awake_when_closed: bool = False  # a MacBook that works as a server
    skip_steps: tuple = ()
    skip_updates: tuple = ()      # Homebrew apps that `mac update` leaves alone


MACS = {
    "m3": Mac("m3", always_on=False, skip_steps=("tunnel", "spotlight")),
    "m4": Mac("m4", skip_steps=("tunnel", "spotlight")),
    # Updating Tailscale cuts the SSH connection. The bar uses our own font.
    "m5": Mac("m5", skip_steps=("tunnel", "spotlight"),
              skip_updates=("tailscale-app", "font-sketchybar-app-font")),
    "mini": Mac("mini", restarts_alone=True),
    # Second computer of the home lab. It has no Apple account, so App Store apps are copied from the M3.
    "m5p": Mac("m5p", restarts_alone=True, awake_when_closed=True, skip_steps=("tunnel",)),
}
