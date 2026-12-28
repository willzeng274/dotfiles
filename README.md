# dotfiles

My home folder is this repo. `.gitignore` ignores everything except the files listed in it. The setup scripts are plain Python in [`~/.mac`](.mac), one file per step.

## The Macs

Five of them, with 79 CPU cores, 130 GPU cores, 204 GB of memory and 6 TB of storage.

| | Mac | Chip | CPU | GPU | Memory | Storage | What it does |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `m3` | MacBook Pro | M3 Max | 14 | 30 | 36 GB | 1 TB | The one I sit at. New versions and builds start here |
| `m4` | MacBook Pro | M4 Max | 14 | 32 | 36 GB | 1 TB | Spare |
| `m5` | MacBook Pro | M5 Max | 18 | 32 | 36 GB | 2 TB | Laptop |
| `m5p` | MacBook Pro | M5 Pro | 18 | 20 | 48 GB | 1 TB | Home lab, runs AI models and jobs with the lid closed |
| `mini` | Mac mini | M5 Pro | 15 | 16 | 48 GB | 1 TB | Home lab, always on, serves everything below |

`mini` and `m5p` are connected with a Thunderbolt cable. All five reach each other over [Tailscale](https://tailscale.com), and [kapc](https://github.com/willzeng274/kapc) shows and controls their screens.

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

3. Run every step. Use `m3`, `m4`, `m5`, `m5p` or `mini`.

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
| `power` | Laptops with Amphetamine stay awake with the lid closed. The always-on Macs never sleep and restart after a power cut. | macOS defaults |
| `homebrew` | Command Line Tools and [Homebrew](https://brew.sh) | Homebrew's uninstaller, removes every package |
| `packages` | `.mac/packages`, [Claude Code](https://claude.com/claude-code), [antidote](https://github.com/mattmc3/antidote), [fzf-git](https://github.com/junegunn/fzf-git.sh), node, Rex | Prints the uninstall commands |
| `configs` | [nvim config](https://github.com/willzeng274/nvim-config), icon font for the bar | Removes the font |
| `settings` | macOS settings | Puts the old values back |
| `builds` | Our AeroSpace, borders and kapc | Puts the previous build back |
| `services` | [sketchybar](https://github.com/FelixKratz/SketchyBar) and borders | Stops them |
| `tools` | `magic`, `space` and `md`, see [My tools](#my-tools) | Removes them |
| `tunnel` | Cloudflare tunnel, mini only | Stops it |
| `autocomplete` | [zsh-ai-autosuggestions](https://github.com/willzeng274/zsh-ai-autosuggestions) with a local 2.2 GB model | Stops it, keeps the model |
| `login` | Apps that open at login | Removes them |
| `permissions` | Builds Grant Permissions.app, where every missing app can be dragged into System Settings, and `ui`, which clicks and types on a Mac over SSH | Removes both |
| `passwords` | 1Password fills in passwords and passkeys in every app | Turns that off |
| `chrome` | Extensions for 1Password, Claude and ChatGPT | Stops adding them |
| `spotlight` | Keeps AI folders out of Spotlight, mini only | Lets Spotlight index them again |

Old values are kept in `~/.local/state/mac-setup`.

## Settings

Change them in [settings.py](.mac/settings.py), then run `mac up settings`.

- **Look:** dark, menu bar hidden, seconds in the clock, Reduce Motion
- **Keyboard:** fast key repeat, no automatic capitals, full stops, quotes or dashes, Fn switches input source, Canadian and Pinyin
- **Mouse and trackpad:** natural scrolling off, tap to click, two-button mouse, Force Click off
- **Dock:** on the right, never shows, spaces keep their order, top right corner opens Notification Centre
- **Windows:** macOS tiling off
- **Finder:** hidden files, extensions and path bar shown, list view, opens Downloads
- **Screenshots:** macOS shortcuts off, Shottr has them. Cmd+Shift+4 copies an area.

By hand:

- **Without an Apple account:** copy App Store apps such as Amphetamine from another Mac, `rsync -a /Applications/Amphetamine.app <mac>:/Applications/`
- **Apps with a system extension, such as Tailscale:** install them with Homebrew. A copy from another Mac does not bring the extension, and Tailscale then cannot sign in
- **1Password:** Open Chrome once, then restart 1Password, or its extension does not find the app. Settings > Developer, turn on the command line and MCP clients. In System Settings > General > AutoFill & Passwords, turn off Passwords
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

## My tools

| Command | What it does |
| --- | --- |
| [`magic`](https://github.com/willzeng274/magic) | Moves the Magic Keyboard, Mouse and Trackpad between the Macs. `magic m5` sends all of them |
| [`space`](https://github.com/willzeng274/space) | Folders of repos and worktrees for coding agents, with their old conversations, in one terminal app |
| [`md`](https://github.com/willzeng274/md) | Reads Markdown in the terminal, with tables and Mermaid diagrams |

`mac up tools` builds the newest version of all three from GitHub.

## What runs on the mini

[AWZ](https://awz.run), my own small cloud. Apps, files, data and AI models are at `*.awz.run`, through one Cloudflare tunnel.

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
