"""Cloudflare tunnel, so chosen local ports have a public URL

cloudflared connects out to Cloudflare, so no port is open to the internet.
machines/mini/Caddyfile decides which paths are public.
"""
import re

from helpers import HERE, HOME, expect, remove_agent, run, start_agent, website_answers

TUNNEL = HERE / "machines/mini/cloudflared.yml"
ROUTES = HERE / "machines/mini/Caddyfile"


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
    expect("https://cloud.wzeng.dev answers", website_answers("https://cloud.wzeng.dev/health", 10))
