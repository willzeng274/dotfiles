"""AI autocomplete in the terminal, a small model on this Mac"""
import shutil

from helpers import HOME, expect, remove_agent, run, say, start_agent, website_answers

NAME = "Qwen2.5-Coder-3B-Instruct-Q5_K_M.gguf"
MODEL = HOME / ".local/share/models" / NAME
DOWNLOAD = f"https://huggingface.co/bartowski/Qwen2.5-Coder-3B-Instruct-GGUF/resolve/main/{NAME}"
HEALTH = "http://127.0.0.1:8794/health"
AGENT = "dev.wzeng.zsh-ai"


def up(mac):
    if not MODEL.exists():
        say("downloading the model, 2.2 GB")
        MODEL.parent.mkdir(parents=True, exist_ok=True)
        unfinished = MODEL.with_suffix(".part")
        run("curl", "-fL", "--continue-at", "-", "-o", unfinished, DOWNLOAD)
        unfinished.rename(MODEL)
    start_agent(AGENT, [
        shutil.which("llama-server"),
        "--model", MODEL,
        "--host", "127.0.0.1",
        "--port", 8794,
        "--ctx-size", 2048,
        "--n-gpu-layers", 99,
        "--flash-attn", "on",
        "--log-disable",
    ])
    say("waiting for the model to load")
    run("curl", "-fsS", "--retry", 30, "--retry-delay", 2, "--retry-all-errors", HEALTH, capture_output=True)


def down(mac):
    remove_agent(AGENT)
    say(f"the model is still in {MODEL}")


def check(mac):
    expect("model downloaded", MODEL.exists())
    expect("model answers", website_answers(HEALTH))
