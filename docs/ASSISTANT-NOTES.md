# Notes for AI assistants

Lessons and context that outlive any handoff, kept in the repo rather
than in one assistant's private memory (moved here 2026-11-25). The
rules are in [`DEVELOPER-GUIDE.md`](DEVELOPER-GUIDE.md); this file only
adds what the guide doesn't say (R1: link, don't copy).

## The user's setup

- **Two machines, one keyboard:** COSMIC at home (this machine), niri +
  Dank Material Shell at work. A keymap change must work with both
  desktops' shortcuts. Home moves to niri + DMS too once Pop!_OS 26.04's
  in-place upgrade is out (user, 2026-12-01); until then, COSMIC still
  counts.
- **The niri and DMS configs live in the user's chezmoi repo**
  (`~/.local/share/chezmoi`, on both machines, since 2026-12-01):
  `dot_config/niri/` (`config.kdl`, `dms/binds.kdl`) and
  `dot_config/DankMaterialShell/`. Read them there; don't copy them here
  (R1). System settings such as the layout (`localectl status`) aren't
  in it: ask for their output.
- **When a fact isn't in the chezmoi files, search its history**
  (`git -C ~/.local/share/chezmoi log -p -S <word>`): its handoffs are
  deleted once closed. The work PC's `localectl status` was only in a
  deleted `HANDOFF.md` (found 2026-12-09, commit `9018c67` there).
- **Daily tools:** Vimium C (Firefox), kitty, LazyVim (mostly default
  configs), plus the window manager.
- **Everything is solved on the keyboard**, never in OS or app config,
  so it's plug and play on any AZERTY computer (user, 2026-10-17). Look
  for a firmware-side trick first (an app's built-in alternate binding,
  a keycode AZERTY types unshifted), test it, and only then track it in
  the backlog as unsolvable.
- **Times in Europe/Paris.** GitHub Actions and API timestamps are UTC:
  convert them, minding the DST switch on the last Sunday of October.

## Habits for this repo

- **Read a key's place in `config/corne_hw.keymap`**, never in an old
  backlog or `RESOLVED.md` entry: entries are dated snapshots. FEAT-4's
  "Super on the left pinky" was copied on 2026-12-01 when home-row mods
  had put Super on both pinkies.

- **Check "Effect on push" against `build.yml`'s `paths-ignore`**
  before writing it: a commit that edits `build.yml` itself always
  starts a firmware build, and so does any new top-level file not in
  the list (`.pre-commit-config.yaml` did, 2026-12-12).
- **Which halves need a new firmware is a file comparison:** GitHub's
  builds are byte-reproducible (checked 2026-12-12), and a keymap
  change leaves the right half's `.uf2` unchanged. `pixi run flash`
  compares them; don't answer "both halves" by reflex.

## Habits for this machine

- **zsh treats `=====` as a command** in an echo. Use `---`.
- **zsh fails on an unmatched glob** ("no matches found"): quote globs
  given to a tool, as in `grep --include='*.cmake'`.
- **The system `python3` has no PyYAML:** use `pixi run uv run python`
  to read `build.yaml` (Python is uv's since 2026-12-12: pixi's
  environments have none).
- **The local ZMK checkout's remotes lie** (`.zmk/zmk`): west fetches a
  project by URL and never rewrites `origin`, so after a remote change
  in `config/west.yml` it still names the old one. Check the commit
  (`git -C .zmk/zmk log --oneline -1`), not the remote.
- **`git rebase --autosquash` needs `-i`** on git 2.43, which isn't
  available here. To squash a fixup into the last commit: `git commit
  --amend`; deeper: detached checkout, `cherry-pick -n`, `--amend`,
  cherry-pick the rest, `git branch -f main`.
- **Rootless podman doesn't see a bind mount of `~/.cache`** (tried
  2026-12-12 for pixi's clang environment): copy what the container
  must read into `.zmk/`, or copy out of the image, as `lint_c.py` does.
- **No `node` on this machine:** the key-check page's JavaScript can't
  be syntax-checked before publishing. If the page shows nothing, look
  at its `CHECKS` block first.
- **The scratchpad is wiped between sessions:** the key-check page lives
  in `tools/`; read the artifact by URL if the file is ever behind.
- **A claude.ai session linked to the computer has no shell**
  (2026-11-18): give each write-back a new staged file name, then check
  the size on disk.
- **Reaching `bt_layer`:** hold **Raise** first (>150 ms), then
  **Low** (>150 ms), then wait >150 ms before tapping `BT_SEL` /
  `BT_CLR`. Holding Low first blocks it because `low_layer` maps Raise
  to `KP_N0`.
- **Pairing over Bluetooth with BlueZ:** keep `bluetoothctl scan on`
  running while calling `bluetoothctl --agent NoInputNoOutput pair
  <MAC>` (using `--timeout 6 scan on` first drops temporary unpaired
  devices as soon as discovery stops).
- **`gh` CLI is not authenticated on the work PC** (`gh run view` exits
  with code 4).
