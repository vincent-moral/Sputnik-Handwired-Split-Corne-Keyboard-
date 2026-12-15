# Handoff (2026-12-15)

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
  step 4 in progress. Left half runs run `48967341711` (flashed
  2026-12-13); the three home checks (profile 0) pass, and switching to
  profile 1 over USB at work (2026-12-14) confirmed `&grave` types a
  plain `` ` ``. On 2026-12-15 at work, `BT_SEL 3` and `BT_SEL 2` both
  paired cleanly on `E1:09:C5:59:B2:16`, while `BT_SEL 1` still failed
  with `unexpected SMP command 0x0b` (`SMP_CMD_SECURITY_REQ`).
  Troubleshooting profile 1 moves to home; once profile 1 is cleared
  and paired at work, run the five work checks and `close-entry`.
- **FEAT-20** ([entry](TODO-features.md#feat-20-firmware-for-the-halcyon-corne-from-the-same-keymap)):
  step 9 done (2026-12-13: a day of use on the fork, wake from sleep
  feels better). Step 10 waits on the Halcyon (not bought).
- **BUG-5, FEAT-8, FEAT-18:** no action pending. **FEAT-21:** "later".

## Main files

- `docs/TODO-bugs.md` (BUG-8 step 4), `docs/TODO-features.md` (FEAT-20).
- `config/corne_hw.keymap` (`&grave`, `bt_layer`, `conditional_layers`).
- `src/behaviors/behavior_profile_morph.c` (checked 2026-12-15: only runs
  on `&grave` press/release; does not touch BLE or profile selection).
- `tools/key-check.html`: BUG-8's checklist, published to the pinned
  "Sputnik Key Check" artifact (`https://claude.ai/artifact/Lykm8JfAtP6KVqetzvraFx`,
  version `1797167758-bc61`).
- Local state (git-ignored): `.zmk/flashed.json` (on home PC).

## What failed (don't repeat)

Lasting habits are in [`ASSISTANT-NOTES.md`](ASSISTANT-NOTES.md).

- **Holding Low before Raise blocks `bt_layer`:** `low_layer` maps the
  Raise thumb to `KP_N0`, whereas `raise_layer` leaves the Low thumb
  `&trans`. Hold **Raise** (~200 ms) **first**, then **Low** (~200 ms)
  to reach `bt_layer` (and wait > 150 ms for `ltsl` before tapping
  `BT_SEL` / `BT_CLR`).
- **`bluetoothctl --timeout 6 scan on` then `pair <MAC>` fails with
  `Device ... not available`:** BlueZ drops temporary unpaired devices
  as soon as discovery stops. Run `bluetoothctl scan on` in the
  background while running `bluetoothctl --agent NoInputNoOutput pair <MAC>`.
- **Profile 2 and 3 pair on `E1:09:C5:59:B2:16`, profile 1 logs
  `unexpected SMP command 0x0b`:** all ZMK profiles share the same
  static MAC `E1:09:C5:59:B2:16`. `0x0b` is BLE `SMP_CMD_SECURITY_REQ`,
  sent when ZMK's active profile still has a stored bond (or BlueZ
  already has a bond for `E1:09:C5:59:B2:16` from another profile).
- **Work PC BlueZ state (2026-12-15):** `E1:09:C5:59:B2:16` is currently
  paired/bonded/trusted on the work PC (from `BT_SEL 2`/`3` testing).
  Before pairing profile 1 at work, run `bluetoothctl remove
  E1:09:C5:59:B2:16` on the work PC and clear profiles 2 and 3 on the
  Sputnik.
- **`gh` CLI is not authenticated on the work PC** (`gh run view` exits
  with code 4).

## Plan

1. **Troubleshoot profile 1 BLE pairing from home:**
   - Test clearing profile 1 cleanly: `Raise` (~200 ms) -> `Low`
     (~200 ms) -> `S` (`BT_SEL 1`) -> wait 1 s -> `ESC` (`BT_CLR`) ->
     release, and verify whether profile 1 pairs without `0x0b` (or
     inspect ZMK's `ble.c` / settings behavior).
   - If profile 1's NVS bond slot is stuck, flash `settings_reset` on
     the left half, then re-flash the left half firmware (run
     `48967341711`) and re-pair profile 0 at home.
2. **Back at work, pair profile 1 and finish BUG-8 step 4:**
   - Run `bluetoothctl remove E1:09:C5:59:B2:16` on the work PC (and
     ensure profiles 2 and 3 are cleared on the keyboard), then pair
     profile 1 (`BT_SEL 1`).
   - Open `https://claude.ai/artifact/Lykm8JfAtP6KVqetzvraFx` (results
     carry over, `res-1213`), select profile 1 and run the five work
     checks, then paste the report. Record only what it says in
     `docs/TODO-bugs.md`; if all work, `close-entry` (check
     `git grep -nw BUG-8`). If the niri check fails, open a new entry
     rather than keeping BUG-8 open.
3. **FEAT-20 step 10**, when the Halcyon arrives (work PC on profile 1;
   `pixi run flash --halcyon`, whose drive detection and EIO handling
   are untested on its bootloader).

## Waiting on the user

- Troubleshooting profile 1 BLE bond from home (`BT_CLR` / `settings_reset` if needed).
- BUG-8: the five work checks (key-check page, profile 1) once paired at work.
- The Halcyon Corne itself (not bought, 2026-11-18).
- FEAT-21: "later".

## In progress

- The Sputnik's left half runs BUG-8's firmware (run `48967341711`),
  checked at home (profile 0) and over USB on profile 1 at work; BLE
  pairing on profile 1 is blocked by a stale/stuck bond (`SMP 0x0b`).
- `pixi run hooks` was installed on the work PC on 2026-12-14.

## Unpushed

- `docs: handoff 2026-12-15` (docs only, if committed locally).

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

> Read `docs/HANDOFF.md`. Let's troubleshoot Sputnik's profile 1 BLE
> pairing (`SMP 0x0b` / `BT_CLR` / `settings_reset` if needed) from
> home so we're ready to pair profile 1 at work and finish BUG-8. Don't
> push anything without asking me first.
