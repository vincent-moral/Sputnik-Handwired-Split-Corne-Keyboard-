# Handoff (2026-12-13)

Temporary note for resuming in a new session. Delete it once the items
below are closed. The authoritative state is the TODO files,
`docs/RESOLVED.md` and git history. Read `docs/DEVELOPER-GUIDE.md` first
(CLAUDE.md imports it); its "Handoffs" section defines this file's shape.

## Goal

One keymap that types the same thing on both of the user's PCs and on
both keyboards (the Sputnik, daily driver, and the Halcyon Corne), with
the tooling (lint, hooks, one-command flash) that keeps changes safe.

## Problems we're solving

- **BUG-8** ([entry](TODO-bugs.md#bug-8--is-a-dead-key-on-the-work-pc)):
  step 4 half done. The left half runs run `48967341711` (flashed
  2026-12-13); the three home checks (profile 0) pass. The five work
  checks (profile 1) wait for the user at the work PC; then
  `close-entry`.
- **FEAT-20** ([entry](TODO-features.md#feat-20-firmware-for-the-halcyon-corne-from-the-same-keymap)):
  step 9 done (2026-12-13: a day of use on the fork, wake from sleep
  feels better). Step 10 waits on the Halcyon (not bought).
- **BUG-5, FEAT-8, FEAT-18:** no action pending. **FEAT-21:** "later".

## Main files

- `docs/TODO-bugs.md` (BUG-8 step 4), `docs/TODO-features.md` (FEAT-20).
- `tools/key-check.html`: BUG-8's checklist, published to the pinned
  "Sputnik Key Check" artifact (version `1797167758-bc61`).
- `tools/flash.py`: the bootloader's reboot is no longer a failure.
- `tools/*.py`, `pyproject.toml`: `logging` instead of `print` (ruff
  `T20`, `LOG`, `G`).
- Local state (git-ignored): `.zmk/flashed.json` (left: run
  `48967341711`; right: run `46729144223`, unchanged file).

## What failed (don't repeat)

Lasting habits are in [`ASSISTANT-NOTES.md`](ASSISTANT-NOTES.md).

- **`pixi run flash` reported FLASH FAILED on a good flash:** the
  nice!nano's bootloader reboots on the last block, before the kernel's
  FAT writes, so `fsync` got EIO. The kernel log (`journalctl -k`)
  showed only FAT sectors lost and ZMK back a second later. Fixed in
  `b54715c`; the reason is in `copy()`'s docstring.
- **`publish_files` refused `tools/key-check.html`** (it starts with a
  comment, not `<!DOCTYPE html>`): `edit_version` with the diff worked.
  Noted in the `key-check` skill.
- **A module logger named `log` clashed** with local `log` variables
  (log file paths) in `zmk_build.py` and `lint_c.py`: it is `logger`.
- **"Put the URL in my keyboard" meant the clipboard** (`wl-copy`), not
  a macro key: an odd-sounding request is worth one clarifying question
  before planning a keymap change.

## Plan

1. **BUG-8 step 4, at work:** the user opens the key-check page (results
   carry over, `res-1213`), selects profile 1 and runs the five work
   checks, then pastes the report. Record only what it says in the
   entry; if all work, `close-entry` (check `git grep -nw BUG-8`).
   If the niri check fails, it's a new entry, not a reason to keep
   BUG-8 open (the Spec already says it may not match).
2. **Work PC:** after `git pull` there, `pixi run hooks` once
   (check: `git commit` shows the hook lines).
3. **FEAT-20 step 10**, when the Halcyon arrives (work PC on profile 1;
   `pixi run flash --halcyon`, whose drive detection is untested; the
   new EIO handling is untested on its bootloader too).

## Waiting on the user

- BUG-8: the five work checks (key-check page).
- `pixi run hooks` on the work PC.
- The Halcyon Corne itself (not bought, 2026-11-18).
- FEAT-21: "later".

## In progress

- The Sputnik's left half runs BUG-8's firmware (run `48967341711`),
  checked at home, not yet at work.

## Unpushed

- None once this commit and `6cd71ea` are pushed (approved 2026-12-13).

## Working agreements

- Push only with explicit approval for each push. Firmware goes to `dev`
  first, `main` is fast-forwarded after a green build, then `dev` is
  deleted. Docs-only commits go straight to `main`, still with approval.
- The user flashes only binaries built by GitHub Actions; the
  keymap-editor commits straight to `main`, so `git pull` first.
- Commands for the user fit on one short line.
- Everything is configured on the keyboard, never in the OS or an app.
- No ApeKey or other secret in the repo.
- Times in Europe/Paris; GitHub Actions logs are UTC.
- Every C change: `pixi run lint`, then an independent review by a
  fresh subagent, findings to the user before the push (guide §5).
- Hooks are never skipped with `--no-verify` (guide §1 step 2).
- Python tools log through `logging`, never `print` (user, 2026-12-13).
- Possible later move of this repo and the ZMK fork to the user's own
  Gitea instance (FEAT-20 lists what depends on GitHub). Not planned.

## First prompt

> Read `docs/HANDOFF.md`. First `git pull` and `git log --oneline -5`
> (any keymap-editor commits?). Then ask me for the key-check report of
> BUG-8's work checks (profile 1) and whether I ran `pixi run hooks` on
> the work PC. Use the repo skills. Don't push anything without asking
> me first.
