# Handoff (2026-12-12)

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
  fixed by the profile-morph behavior (`b13e45b`), shipped on `main` at
  `eb2aaae` (run `48962115714`) with `pixi run lint`. Steps 1-3 done;
  step 4 waits on the user flashing the left half, then checking at home
  and at work.
- **FEAT-20** ([entry](TODO-features.md#feat-20-firmware-for-the-halcyon-corne-from-the-same-keymap)):
  step 9: both halves flashed from run `46729144223` on 2026-12-12; a
  day of use, then report. Step 10 waits on the Halcyon itself.
- **FEAT-21**: "later" (2026-12-01). **FEAT-8**, **FEAT-18**, **BUG-5**:
  no action pending.

## Main files

- `src/behaviors/behavior_profile_morph.c`, `config/corne_hw.keymap`
  (`&grave` on Raise), `docs/TODO-bugs.md` (BUG-8 plan step 4).
- `tools/lint_c.py`, `.clang-tidy`: `pixi run lint`, the rule for C in
  `docs/DEVELOPER-GUIDE.md` §1 step 3 and §5.
- `tools/key-check.html`: the "Sputnik Key Check" page, to rewrite for
  BUG-8's checks.

## What failed (don't repeat)

Lasting habits are in [`ASSISTANT-NOTES.md`](ASSISTANT-NOTES.md).

- **The work layout was looked for in the chezmoi working tree** and
  wasn't there: it lived in a deleted handoff. Search the chezmoi
  history (`git log -p -S localectl`) when a fact isn't in the tree.
- **Option 3 (toggled layer) was rejected** by the user: prefer fixes
  with no state the user has to manage.
- **The first version read the active connection** and missed USB:
  ZMK types over a plugged-in cable, so charging at work brought the
  dead key back. It now reads the selected profile (found in review).
- **lint_c.py's first path mapping replaced `/ws/` and `/module/`
  anywhere** in an argument and mangled ZMK's `app/module/include`
  silently. Map only at the start, and check every include dir exists.

## Plan

1. **FEAT-20 step 9:** after a day of use on run `46729144223`'s
   firmware (flashed 2026-12-12): typing as before, wake after 10
   minutes idle, each Bluetooth profile. Then record it in the entry.
2. **BUG-8 step 4:** the user runs `pixi run flash` (left half only) for run
   `48962115714` (`main` at `eb2aaae`) after step 1. Rewrite the key
   check with `key-check` for the entry's step 4 list; close with
   `close-entry` once checked at home and at work.
3. **FEAT-20 step 10**, when the Halcyon arrives (work PC on profile 1).

## Waiting on the user

- FEAT-20 step 9: report after a day of use (flashed 2026-12-12).
- BUG-8: `pixi run flash` (left half only), then test at home and
  at work.
- The Halcyon Corne itself (not bought, 2026-11-18).
- FEAT-21: "later".

## Unpushed

- This handoff's commit: docs only, waiting for push approval.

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
