# Handoff (2026-12-01)

Temporary note for resuming in a new session. Delete it once the items
below are closed. The authoritative state is the TODO files,
`docs/RESOLVED.md` and git history. Read `docs/DEVELOPER-GUIDE.md` first
(CLAUDE.md imports it); its "Handoffs" section defines this file's shape.

## Goal

One keymap for two keyboards: the Sputnik (daily driver) and the
Halcyon Corne (FEAT-20), both built from the user's copy of splitkb's
ZMK fork since `6b80dd1` (on `main` 2026-12-01). What's left is checking
the Sputnik on that firmware, then the Halcyon once it's bought.

## Problems we're solving

- **FEAT-20** ([entry](TODO-features.md#feat-20-firmware-for-the-halcyon-corne-from-the-same-keymap)):
  steps 1–8 done 2026-12-01 (fork `vincent-moral/zmk`, six targets
  green on `dev` and `main`, keymap-editor tested). Step 9 waits on the
  user flashing the Sputnik; step 10 on the Halcyon itself.
- **BUG-8** ([entry](TODO-bugs.md#bug-8--is-a-dead-key-on-the-work-pc)):
  cause found 2026-12-09: work runs `fr(latin9)`, where AltGr+7 is
  `dead_grave`; every other symbol matches. Waits on the user's choice
  of fix. Also tracks niri's `Alt+grave` binds.
- **FEAT-21**: the user said "later" (2026-12-01); no action.
- **FEAT-8**, **FEAT-18**, **BUG-5**: no action pending.
- Closed 2026-12-01: FEAT-4 (the user only steps between workspaces;
  [`RESOLVED.md`](RESOLVED.md#feat-4-workspace-switching-by-number-on-niri-and-cosmic)).

## Main files

- `config/west.yml` (ZMK from the fork at `80cf18d`, module at
  `0b95571`), `.github/workflows/build.yml` (still `4dd95d7`, the fork's
  base).
- `config/halcyon_corne.keymap`, `config/halcyon_corne.conf`,
  `config/halcyon_corne_right.conf`, `build.yaml`, `tools/zmk_build.py`.
- `config/corne_hw.keymap`: still one line per layer on `main`. The
  editor's save on `editor-test` showed what the next save on `main`
  does: the grid format plus an empty `macros` block.
- `tools/key-check.html`: still the `ef52ad4` checklist (version 7 of
  https://claude.ai/artifact/Lykm8JfAtP6KVqetzvraFx).

## What failed (don't repeat)

Lasting habits are in [`ASSISTANT-NOTES.md`](ASSISTANT-NOTES.md).

- **An old entry's claim was copied without checking the keymap**
  (FEAT-4's Super): now a habit in `ASSISTANT-NOTES.md`.
- **The fork kept the pinned commit only through its branch**, which
  the planned "Sync fork" would have discarded after a rebase. Fixed
  with the `pin-80cf18d` tag; the upgrade steps in FEAT-20 now say so.
- **The README didn't say why there are two `.keymap` files**; the user
  asked. Fixed in the README (2026-12-01).

## Plan

1. **FEAT-20 step 9:** the user flashes the Sputnik from `main`'s
   build (`firmware` artifact: `corne_hw_left-nice_nano__zmk-zmk.uf2`,
   `corne_hw_right-nice_nano__zmk-zmk.uf2`), then a day of use. Check:
   typing as before, wake after 10 minutes idle, each Bluetooth
   profile. If the user wants a checklist, `key-check` with regression
   checks only (no binding changed).
2. **FEAT-20 step 10**, when the Halcyon arrives: README "Building and
   flashing", then the key check over every key, then `close-entry`.
3. **BUG-8:** once the user picks a fix (see the entry's Spec), write
   the Implementation Plan and use `keymap-change`; test `` ` `` and
   niri's `Alt+grave` on the work PC.

## Waiting on the user

- Flash the Sputnik from `main`'s build, then report after a day of use
  (since 2026-12-01).
- The Halcyon Corne itself (not bought, 2026-11-18).
- BUG-8: which fix (asked 2026-12-09).
- FEAT-21: "later".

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
- Possible later move of this repo and the ZMK fork to the user's own
  Gitea instance (FEAT-20 lists what depends on GitHub). Not planned.

## First prompt

> Read `docs/HANDOFF.md`. First `git pull` and `git log --oneline -5`
> (any keymap-editor commits?). Then ask me how the Sputnik does on the
> fork firmware (FEAT-20 step 9) and about BUG-8's `localectl status`.
> Use the repo skills. Don't push anything without asking me first.
