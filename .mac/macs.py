"""What is different about each Mac."""
from dataclasses import dataclass


@dataclass
class Mac:
    name: str
    always_on: bool = True        # never sleeps
    restarts_alone: bool = False  # must come back after a power cut with nobody there
    skip_steps: tuple = ()
    skip_builds: tuple = ()
    skip_updates: tuple = ()      # Homebrew apps that `mac update` leaves alone


MACS = {
    "m3": Mac("m3", always_on=False, skip_steps=("tunnel", "spotlight")),
    # Control is signed differently on the M4 and M5. Replacing it would ask for permissions again.
    "m4": Mac("m4", skip_steps=("tunnel", "spotlight"), skip_builds=("Control",)),
    # Updating Tailscale cuts the SSH connection. The bar uses our own font.
    "m5": Mac("m5", skip_steps=("tunnel", "spotlight"), skip_builds=("Control",),
              skip_updates=("tailscale-app", "font-sketchybar-app-font")),
    "mini": Mac("mini", restarts_alone=True),
}
