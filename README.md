# dotfiles

My home folder is this repo. `.gitignore` ignores everything except the files listed in it. The setup scripts are plain Python in [`~/.mac`](.mac), one file per step.

## New Mac

1. **System Settings > General > Sharing**: turn on Remote Login and Screen Sharing.
2. Put the repo in the home folder:

   ```sh
   cd ~
   git init -b main
   git remote add origin https://github.com/willzeng274/dotfiles.git
   git fetch
   git checkout -f main
   ```

3. Run every step. Use `m3`, `m4`, `m5` or `mini`.

   ```sh
   MAC=mini ~/.mac/mac up
   ```

4. Do the lines marked `BY HAND`, restart, then run `mac check`.

`up` stops at the first step that fails. Fix it and run it again.

## Commands

```
mac list            the steps
mac up [step]       run every step, or one
mac down <step>     undo one step
mac check [step]    compare this Mac with the repo, changes nothing
mac update          upgrade everything and record the versions
mac drift           software whose version differs between Macs
```

## Steps

Each one is a file in [.mac/steps](.mac/steps) with `up`, `down` and `check`.

| Step | `up` | `down` |
| --- | --- | --- |
| `power` | Never sleep, restart after a power cut. Not on the M3. | macOS defaults |
| `homebrew` | Command Line Tools and [Homebrew](https://brew.sh) | Homebrew's uninstaller, removes every package |
| `packages` | `.mac/packages`, [Claude Code](https://claude.com/claude-code), [antidote](https://github.com/mattmc3/antidote), [fzf-git](https://github.com/junegunn/fzf-git.sh), node, Rex | Prints the uninstall commands |
| `configs` | [nvim config](https://github.com/willzeng274/nvim-config), icon font for the bar | Removes the font |
| `settings` | macOS settings | Puts the old values back |
| `builds` | Our AeroSpace, borders and kapc | Puts the previous build back |
| `services` | [sketchybar](https://github.com/FelixKratz/SketchyBar) and borders | Stops them |
| `tunnel` | Cloudflare tunnel, mini only | Stops it |
| `autocomplete` | [zsh-ai-autosuggestions](https://github.com/willzeng274/zsh-ai-autosuggestions) with a local 2.2 GB model | Stops it, keeps the model |
| `login` | Apps that open at login | Removes them |
| `permissions` | Builds Grant Permissions.app, where every missing app can be dragged into System Settings, and `ui`, which clicks and types on a Mac over SSH | Removes both |
| `spotlight` | Keeps AI folders out of Spotlight, mini only | Lets Spotlight index them again |

Old values are kept in `~/.local/state/mac-setup`.

## DNS

[main.tf](.mac/cloudflare/main.tf) lists the DNS records for wzeng.dev. It is run by hand on the mini with [OpenTofu](https://opentofu.org), and the first lines say how.

## Settings

Change them in [settings.py](.mac/settings.py), then run `mac up settings`.

- **Look:** dark, menu bar hidden, seconds in the clock, Reduce Motion
- **Keyboard:** fast key repeat, no automatic capitals, full stops, quotes or dashes, Fn switches input source
- **Mouse and trackpad:** natural scrolling off, tap to click, two-button mouse, Force Click off
- **Dock:** on the right, never shows, spaces keep their order, top right corner opens Notification Centre
- **Windows:** macOS tiling off
- **Finder:** hidden files, extensions and path bar shown, list view, opens Downloads
- **Screenshots:** macOS shortcuts off, Shottr has them. Cmd+Shift+4 copies an area.

By hand:

- **Pinyin:** Keyboard > Input Sources
- **Raycast:** import an export from another Mac
- **Homerow, Shottr, Clop:** `defaults export` on one Mac, `defaults import` on the other
- **Sign in:** Tailscale, 1Password, Chrome, Slack, `gh auth login`

## Pop-ups

Click Allow on each. macOS asks once per Mac.

| Pop-up | From |
| --- | --- |
| Control "System Events" | The `login` step |
| Accessibility | AeroSpace, borders, Homerow, Raycast, Shottr, Clop, kapc |
| Screen Recording | AeroSpace, Shottr, Rex, kapc |
| Downloaded from the internet | First start of a new app |
| Local network | kapc, Chrome, Spotify |
| Network extension | Tailscale |

"Can run in the background" is only a notice.

If kapc says that macOS blocks the local network after an update, turn kapc off and on again under Privacy & Security > Local Network.

## What runs on the mini

One Cloudflare tunnel serves all of these. Routes are in [cloudflared.yml](.mac/machines/mini/cloudflared.yml).

| URL | What it is |
| --- | --- |
| https://ai.wzeng.dev | AI gateway, the study app is under `/app/` |
| https://cloud.wzeng.dev/d/ | Files shared by the discord agent |
| https://cloud.wzeng.dev/tunnel/ | Anything I want to put online for a while, see the [Caddyfile](.mac/machines/mini/Caddyfile) |

The discord agent runs there too. It only connects out, so it has no URL of its own.

## Keeping the Macs in sync

- Configs are the same on every Mac. `git pull` in `~` updates them, `git status` shows local edits.
- [macs.py](.mac/macs.py) says what is different about each Mac. The M3's longer `.zshrc` is in `.mac/machines/m3`.
- `.mac/packages` lists what each Mac has. `Brewfile` is the longer list of everything I like.
- Private things go in `~/.gitconfig.local` and `~/.zshrc.local`, which are not in the repo.
- Homebrew only installs the newest version, so versions are written to `.mac/versions` and compared, not pinned. Update the M3 first, then the others.

## Our own builds

`.mac/versions/builds.txt` pins each one by commit and checksum. Other Macs copy them from the M3.

| App | Source |
| --- | --- |
| AeroSpace | [willzeng274/AeroSpace](https://github.com/willzeng274/AeroSpace/tree/combined-v0.23) |
| Borders | [willzeng274/JankyBorders](https://github.com/willzeng274/JankyBorders) |
| kapc | [willzeng274/kapc](https://github.com/willzeng274/kapc) |

Never install the `aerospace` cask, it replaces our build.

To move AeroSpace to a new release:

```sh
git rebase --onto <new tag> <old tag>
./swift-test.sh
./build-release.sh --build-version <version> --codesign-identity "<identity>"
~/.mac/publish-build AeroSpace <version> <commit> .release/AeroSpace.app .release/aerospace
```

Commit `builds.txt`, then run `mac up builds` on each Mac.
