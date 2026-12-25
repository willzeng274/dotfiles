# Read by every shell, including scripts, so keep it small.

# zerobrew, on the Macs that have it
[[ -d /opt/zerobrew ]] && export ZEROBREW_ROOT=/opt/zerobrew ZEROBREW_PREFIX=/opt/zerobrew PATH="/opt/zerobrew/bin:$PATH"
export PATH="$HOME/.local/bin:$PATH"

[[ -f ~/.cargo/env ]] && . ~/.cargo/env

# node: fnm's default version sits directly on PATH, so shells start without running fnm
export FNM_DIR="$HOME/.local/share/fnm"
export PATH="$FNM_DIR/aliases/default/bin:$PATH"
