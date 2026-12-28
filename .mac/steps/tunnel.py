"""Cloudflare tunnel, so chosen local ports have a public URL

cloudflared connects out to Cloudflare, so no port is open to the internet. Its routes are private,
so they are in ~/.config/tunnel on the mini and not in this repo.
"""
import re

from helpers import HOME, expect, remove_agent, run, start_agent, website_answers

TUNNEL = HOME / ".config/tunnel/cloudflared.yml"
ROUTES = HOME / ".config/tunnel/Caddyfile"


def up(mac):
    tunnel_id = re.search(r"^tunnel: (\S+)", TUNNEL.read_text(), re.MULTILINE).group(1)
    login = HOME / f".cloudflared/{tunnel_id}.json"
    if not login.exists():
        raise SystemExit(f"{login} is missing. It is secret, so copy it from another Mac.")
    run("caddy", "validate", "--config", ROUTES, capture_output=True)
    start_agent("dev.wzeng.mini-proxy", ["/opt/homebrew/bin/caddy", "run", "--config", ROUTES])
    start_agent("dev.wzeng.mini-tunnel",
                ["/opt/homebrew/bin/cloudflared", "tunnel", "--no-autoupdate", "--config", TUNNEL, "run"])


def down(mac):
    remove_agent("dev.wzeng.mini-tunnel")
    remove_agent("dev.wzeng.mini-proxy")


def check(mac):
    expect("proxy answers", website_answers("http://127.0.0.1:8780/health"))
    expect("https://awz.run answers", website_answers("https://awz.run", 10))
