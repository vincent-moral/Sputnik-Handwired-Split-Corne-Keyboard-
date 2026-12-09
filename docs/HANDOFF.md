# Handoff (2026-12-09)

Temporary note for resuming in a new session. Delete it once the items
below are closed. The authoritative state is the TODO files,
`docs/RESOLVED.md` and git history. Read `docs/DEVELOPER-GUIDE.md` first
(CLAUDE.md imports it); its "Handoffs" section defines this file's shape.

## Goal

One keymap that types the same thing on both of the user's PCs and on
both keyboards: the Sputnik (daily driver) and the Halcyon Corne
(FEAT-20), both built from the user's ZMK fork since `6b80dd1`.

## Problems we're solving

- **BUG-8** ([entry](TODO-bugs.md#bug-8--is-a-dead-key-on-the-work-pc)):
  cause found 2026-12-09. Work runs xkb `fr(latin9)`, where AltGr+7 is
  `dead_grave`; every other symbol matches home's `fr(basic)`. No
  keycode types `` ` `` on both. The user rejected a toggled layer; the
  leading candidate is a custom behavior keyed on the active connection
  (see the entry's Spec). Waits on how each PC is connected.
- **FEAT-20** ([entry](TODO-features.md#feat-20-firmware-for-the-halcyon-corne-from-the-same-keymap)):
  step 9 waits on the user flashing the Sputnik from `main`'s build
  (not done as of 2026-12-09); step 10 on the Halcyon itself.
- **FEAT-21**: "later" (2026-12-01). **FEAT-8**, **FEAT-18**, **BUG-5**:
  no action pending.

## Main files

- `docs/TODO-bugs.md` (BUG-8 Spec and Prerequisites, 2026-12-09).
- Read, not changed: `config/corne_hw.keymap` (every keycode it sends),
  `/usr/share/X11/xkb/symbols/fr` (`basic` and `latin9`),
  `/usr/share/X11/locale/en_US.UTF-8/Compose`, `.zmk/zmk/app/include/zmk/{endpoints,ble}.h`.
- The work layout's source: the chezmoi repo
  (`~/.local/share/chezmoi`), commit `9018c67` (its `HANDOFF.md`, step
  7; the file was deleted in `6082b0a`).

## What failed (don't repeat)

Lasting habits are in [`ASSISTANT-NOTES.md`](ASSISTANT-NOTES.md).

- **The work layout was looked for in the chezmoi working tree** and
  wasn't there: it lived in a deleted handoff. Search the chezmoi
  history (`git log -p -S localectl`) when a fact isn't in the tree.
- **Option 3 (toggled layer) was proposed and then rejected** by the
  user: remembering a switch is a pain. Prefer fixes with no state the
  user has to manage.
- **The layer-loss-after-deep-sleep claim is unverified** (R3). It's in
  BUG-8 as "unverified"; check ZMK's docs before relying on it.

## Plan

1. **FEAT-20 step 9:** after the user flashes the Sputnik from `main`'s
   build (`firmware` artifact of run `46729144223`): a day of use, then
   check typing as before, wake after 10 minutes idle, each Bluetooth
   profile. `key-check` with regression checks only, if wanted.
2. **BUG-8:** ask how the Sputnik connects at home and at work (profile
   numbers, or USB). If they differ, check ZMK's behavior API at
   `80cf18d` for a custom behavior module (where `zmk_endpoint_get_selected()`
   is callable, how a behavior is declared in a zmk-config), write the
   Implementation Plan with the user, then `keymap-change`. Verify on
   the work PC: `` ` `` types plain at both PCs, and niri's
   `Alt+grave` switches windows.
3. **FEAT-20 step 10**, when the Halcyon arrives.

## Waiting on the user

- Flash the Sputnik from `main`'s build, then report after a day of use
  (since 2026-12-01; not done 2026-12-09).
- BUG-8: which connection each PC uses (asked 2026-12-09).
- The Halcyon Corne itself (not bought, 2026-11-18).
- FEAT-21: "later".

## Unpushed

- `b193d6d docs(BUG-8): work runs fr(latin9), where AltGr+7 is a dead grave`
  and this handoff's commit: docs only, waiting for push approval.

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
> (any keymap-editor commits? are the two BUG-8 docs commits pushed?).
> Then ask me whether I flashed the Sputnik (FEAT-20 step 9) and which
> connection each PC uses (BUG-8). Use the repo skills. Don't push
> anything without asking me first.
