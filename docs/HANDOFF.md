# Handoff (2026-12-12)

Temporary note for resuming in a new session. Delete it once the items
below are closed. The authoritative state is the TODO files,
`docs/RESOLVED.md` and git history. Read `docs/DEVELOPER-GUIDE.md` first
(CLAUDE.md imports it); its "Handoffs" section defines this file's shape.

## Goal

One keymap that types the same thing on both of the user's PCs and on
both keyboards (the Sputnik, daily driver, and the Halcyon Corne), with
the tooling (lint, hooks, one-command flash) that keeps changes safe.

## Problems we're solving

- **FEAT-20** ([entry](TODO-features.md#feat-20-firmware-for-the-halcyon-corne-from-the-same-keymap)):
  step 9 in progress: both Sputnik halves flashed on 2026-12-12 (morning)
  from run `46729144223`; a day of use, then the user reports. Step 10
  waits on the Halcyon (not bought).
- **BUG-8** ([entry](TODO-bugs.md#bug-8--is-a-dead-key-on-the-work-pc)):
  fixed by the profile-morph behavior, on `main` since `eb2aaae`. Steps
  1-3 done; step 4 (flash the left half, check at home and at work)
  waits on FEAT-20 step 9's day of use.
- **BUG-5, FEAT-8, FEAT-18:** no action pending. **FEAT-21:** "later".

## Main files

- Firmware: `src/behaviors/behavior_profile_morph.c`, `dts/bindings/behaviors/`,
  root `CMakeLists.txt` and `Kconfig`, `zephyr/module.yml`,
  `config/corne_hw.keymap` (`&grave` on Raise).
- Tooling: `tools/flash.py` (`pixi run flash`), `tools/lint_c.py` and
  `.clang-tidy` (`pixi run lint-c`), `pyproject.toml`, `uv.lock`,
  `.python-version` (Python via uv, `pixi run lint-py`),
  `.pre-commit-config.yaml` (`pixi run hooks`), `pixi.toml`,
  `.github/workflows/{build,draw}.yml`.
- Local state (git-ignored): `.zmk/flashed.json`, what `pixi run flash`
  last put on each half (seeded: both Sputnik halves, run `46729144223`).
- `tools/key-check.html`: to rewrite for BUG-8 step 4.

## What failed (don't repeat)

Lasting habits are in [`ASSISTANT-NOTES.md`](ASSISTANT-NOTES.md).

- **"Effect on push: no firmware build" was wrong twice:** a commit that
  edits `build.yml` itself starts a build, and a new top-level file
  (`.pre-commit-config.yaml`) wasn't in `paths-ignore`. Check the
  changed paths against `build.yml` before writing that line (now in
  ASSISTANT-NOTES).
- **The first profile-morph read the active connection** and missed
  USB: ZMK types over a plugged-in cable, so charging at work brought
  the dead key back. It now reads the selected profile (review finding).
- **lint_c.py's first path mapping replaced `/ws/` and `/module/`
  anywhere** in an argument and silently broke ZMK's
  `app/module/include`. Map only at the start; check include dirs exist.
- **Rootless podman didn't see a bind mount of `~/.cache`** (the pixi
  clang env): copying the SDK headers out of the image worked instead.
- **Two ruff rules were silenced before the first lint run**; neither
  fired. Only silence a rule that fires, with its reason.
- **"Flash both halves" was the reflex answer for BUG-8;** comparing the
  `.uf2` files showed the right half unchanged. GitHub's builds are
  byte-reproducible: compare files, don't guess (`pixi run flash` does).
- **`pixi run python` no longer exists** (Python is uv's): use
  `pixi run uv run python`, or the system `python3` for edits needing
  no package.

## Plan

1. **FEAT-20 step 9:** ask the user how the day of use went: typing as
   before, wake after 10 minutes idle, each Bluetooth profile. Record it
   in the entry (step 9 **Done** with the date, or a new bug).
2. **BUG-8 step 4:** the user runs `pixi run flash`. Expect it to name
   run `48967341711` (or later), skip the right half and ask for the
   left. If it stops with "unknown board", add the printed Board-ID to
   `KEYBOARDS` in `tools/flash.py` (lint, review not needed: Python).
   Rewrite the key check with `key-check` for the entry's step 4 list,
   then `close-entry` once checked at home and at work.
3. **Work PC:** after `git pull` there, `pixi run hooks` once.
4. **FEAT-20 step 10**, when the Halcyon arrives (work PC on profile 1;
   `pixi run flash --halcyon`, whose drive detection is untested).

## Waiting on the user

- FEAT-20 step 9: report after a day of use (flashed 2026-12-12).
- BUG-8: `pixi run flash` (left half), then test at home and at work.
- `pixi run hooks` on the work PC.
- The Halcyon Corne itself (not bought, 2026-11-18).
- FEAT-21: "later".

## In progress

- The Sputnik runs run `46729144223`'s firmware (FEAT-20), not yet
  checked after a day of use. BUG-8's firmware is built (runs
  `48962115714` to `48967341711`, identical files), not flashed.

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
- Every C change: `pixi run lint`, then an independent review by a
  fresh subagent, findings to the user before the push (guide §5).
- Hooks are never skipped with `--no-verify` (guide §1 step 2).
- Possible later move of this repo and the ZMK fork to the user's own
  Gitea instance (FEAT-20 lists what depends on GitHub). Not planned.

## First prompt

> Read `docs/HANDOFF.md`. First `git pull` and `git log --oneline -5`
> (any keymap-editor commits?). Then ask me how the day of use on the
> Sputnik went (FEAT-20 step 9), and whether I ran `pixi run flash` for
> BUG-8. Use the repo skills. Don't push anything without asking me
> first.
