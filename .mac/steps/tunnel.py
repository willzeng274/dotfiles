"""Cloudflare tunnel, so chosen local ports have a public URL

cloudflared connects out to Cloudflare, so no port is open to the internet. Its routes are private,
so they are in ~/.config/tunnel on the mini and not in this repo.
"""
import re

from helpers import HERE, HOME, agent_is_running, expect, remove_agent, start_agent, website_answers

TUNNEL = HOME / ".config/tunnel/cloudflared.yml"


def up(mac):
    tunnel_id = re.search(r"^tunnel: (\S+)", TUNNEL.read_text(), re.MULTILINE).group(1)
    login = HOME / f".cloudflared/{tunnel_id}.json"
    if not login.exists():
        raise SystemExit(f"{login} is missing. It is secret, so copy it from another Mac.")
    start_agent("dev.wzeng.mini-tunnel",
                ["/opt/homebrew/bin/cloudflared", "tunnel", "--no-autoupdate", "--config", TUNNEL, "run"])
    start_agent("dev.wzeng.tunnel-watch", ["/usr/bin/python3", HERE / "tools/tunnel_watch.py"])


def down(mac):
    remove_agent("dev.wzeng.tunnel-watch")
    remove_agent("dev.wzeng.mini-tunnel")


def check(mac):
    expect("https://awz.run answers", website_answers("https://awz.run", 10))
    expect("the tunnel is watched", agent_is_running("dev.wzeng.tunnel-watch"))
