#!/usr/bin/env python3
"""Restart the Cloudflare tunnel when it has no connection although the internet works.

After the internet was gone, cloudflared sometimes never connects again by itself.
"""
import os
import socket
import subprocess
import time
import urllib.request

READY = "http://127.0.0.1:20241/ready"     # 200 while it has a connection
LOOK_EVERY = 10
# It tries again by itself first, and nearly always succeeds within this time.
PATIENCE = 60


def is_ready():
    try:
        return urllib.request.urlopen(READY, timeout=5).status == 200
    except OSError:
        return False


def has_internet():
    try:
        socket.create_connection(("1.1.1.1", 443), timeout=5).close()
        return True
    except OSError:
        return False


def main():
    down_since = None
    while True:
        # Without internet a restart does not help, so that time does not count.
        if is_ready() or not has_internet():
            down_since = None
        elif down_since is None:
            down_since = time.monotonic()
        elif time.monotonic() - down_since >= PATIENCE:
            print(time.strftime("%Y-%m-%d %H:%M:%S"), "restarted the tunnel", flush=True)
            # It may not answer at all, so it is not asked to end first.
            subprocess.run(["launchctl", "kickstart", "-k", f"gui/{os.getuid()}/dev.wzeng.mini-tunnel"])
            down_since = None
        time.sleep(LOOK_EVERY)


if __name__ == "__main__":
    main()
