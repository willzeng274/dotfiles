# Set up, check and update this Mac: mac check, mac update, ...
alias mac=~/.mac/mac

# The M3 has its own, longer version.
if [[ -f ~/.mac/name && $(<~/.mac/name) == m3 ]]; then
  source ~/.mac/machines/m3/zshrc
  return
fi

# history
HISTFILE=~/.zsh_history
HISTSIZE=100000
SAVEHIST=100000
setopt EXTENDED_HISTORY

# homebrew, local bins
eval "$(/opt/homebrew/bin/brew shellenv)"
export PATH="$HOME/.local/bin:$HOME/.cargo/bin:$PATH"
export EDITOR=nvim
export GPG_TTY=$(tty)

# fzf colours, set before plugins load
fg="#CBE0F0"; bg="#011628"; bg_highlight="#143652"
purple="#B388FF"; blue="#06BCE4"; cyan="#2CF9ED"
export FZF_DEFAULT_OPTS="--color=fg:${fg},bg:${bg},hl:${purple},fg+:${fg},bg+:${bg_highlight},hl+:${purple},info:${blue},prompt:${cyan},pointer:${cyan},marker:${cyan},spinner:${cyan},header:${cyan}"

# antidote: rebuild the static bundle when the plugin list changes
zsh_plugins=${ZDOTDIR:-~}/.zsh_plugins
fpath=(~/.antidote/functions $fpath)
autoload -Uz antidote add-zsh-hook
autoload -Uz compinit && compinit
if [[ ! ${zsh_plugins}.zsh -nt ${zsh_plugins}.txt ]]; then
  antidote bundle <${zsh_plugins}.txt >|${zsh_plugins}.zsh
fi
source ${zsh_plugins}.zsh

# powerlevel10k
if [[ -r "${XDG_CACHE_HOME:-$HOME/.cache}/p10k-instant-prompt-${(%):-%n}.zsh" ]]; then
  source "${XDG_CACHE_HOME:-$HOME/.cache}/p10k-instant-prompt-${(%):-%n}.zsh"
fi
[[ ! -f ~/.p10k.zsh ]] || source ~/.p10k.zsh

# hook: tab title follows the working directory; `title foo` pins it, `title` unpins
AUTO_UPDATE_TAB_TITLE=true
_tab_title() { [[ $AUTO_UPDATE_TAB_TITLE == true ]] && echo -ne "\033]0;${PWD/#$HOME/~}\a" }
add-zsh-hook chpwd _tab_title
_tab_title
title() {
  if [[ -n "$1" ]]; then echo -ne "\033]0;$1\a"; AUTO_UPDATE_TAB_TITLE=false
  else AUTO_UPDATE_TAB_TITLE=true; _tab_title; fi
}

eval "$(zoxide init zsh)"

# fzf: ctrl-t files, ctrl-r history, alt-c dirs, **<tab> completion
eval "$(fzf --zsh)"
export FZF_DEFAULT_COMMAND="fd --hidden --no-ignore --strip-cwd-prefix --exclude .git --max-depth 3"
export FZF_CTRL_T_COMMAND="$FZF_DEFAULT_COMMAND"
export FZF_ALT_C_COMMAND="fd --type=d --hidden --no-ignore --strip-cwd-prefix --exclude .git --max-depth 3"
_fzf_compgen_path() { fd --hidden --no-ignore --exclude .git --max-depth 3 . "$1" }
_fzf_compgen_dir()  { fd --type=d --hidden --no-ignore --exclude .git --max-depth 3 . "$1" }
_fzf_preview="if [ -d {} ]; then eza --tree --color=always {} | head -200; else bat -n --color=always --line-range :500 {}; fi"
export FZF_CTRL_T_OPTS="--preview '$_fzf_preview'"
export FZF_ALT_C_OPTS="--preview 'eza --tree --color=always {} | head -200'"
[[ -f ~/fzf-git.sh/fzf-git.sh ]] && source ~/fzf-git.sh/fzf-git.sh

# aliases
alias ls="eza --color=always --long --git --no-filesize --icons=always --no-time --no-user --no-permissions"
alias la="eza --color=always --long --git --no-filesize --icons=always --no-time --no-user --no-permissions --all"
alias lsd="eza --color=always --long --git --no-filesize --icons=always --sort=newest --no-user --no-permissions"
alias cc="claude --dangerously-skip-permissions"
alias spotx='bash <(curl -fsSL https://raw.githubusercontent.com/SpotX-Official/SpotX-Bash/main/spotx.sh)'

# totp <name>: reads the secret from pass (totp/<name>) and prints the current code
totp() {
  local name="$1"
  [[ -z "$name" ]] && { echo "Usage: totp <name>" >&2; return 1 }
  local secret
  secret=$(pass "totp/$name") || return 1
  oathtool --totp -b "$secret"
}
_totp() {
  local dir="${PASSWORD_STORE_DIR:-$HOME/.password-store}/totp"
  [[ -d "$dir" ]] || return 0
  local -a files entries
  files=("$dir"/**/*.gpg(N))
  entries=("${files[@]#$dir/}")
  compadd -- "${entries[@]%.gpg}"
}
compdef _totp totp

# qr: decode a QR code from the clipboard image
qr() { pngpaste - | zbarimg --quiet --raw - }

# node: the default version is already on PATH (see ~/.zshenv). fnm only wakes up when a
# directory pins a version with .nvmrc or .node-version, so normal shells pay nothing for it.
_fnm_auto() {
  if [[ -f .nvmrc || -f .node-version ]]; then
    [[ -n $FNM_MULTISHELL_PATH ]] || eval "$(fnm env --shell zsh)"
    fnm use --install-if-missing --silent-if-unchanged
  elif [[ -n $FNM_MULTISHELL_PATH ]]; then
    fnm use default --silent-if-unchanged   # left a pinned folder: back to the default
  fi
}
add-zsh-hook chpwd _fnm_auto
_fnm_auto

# userspace tailscale: the CLI has to be pointed at the per-user socket
[[ -d ~/.local/share/tailscale-userspace ]] && alias tailscale='tailscale --socket="$HOME/.local/share/tailscale-userspace/tailscaled.sock"'

# things only this Mac needs
[[ -f ~/.zshrc.local ]] && source ~/.zshrc.local
