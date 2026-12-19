# Handoff (2026-12-19)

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
  Likely cause found at home on 2026-12-19 by reading the source, not
  yet proven on the keyboard: the work PC's key, saved through profile 2
  or 3, blocked profile 1 (see "What failed"). The user cleared profiles
  1-3 that day. Once profile 1 is paired at work, run the five work
  checks and `close-entry`.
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
- **Profile 1 refused to pair (`AuthenticationFailed`, `unexpected SMP
  command 0x0b`) while 2 and 3 paired:** likely not a stuck bond on
  profile 1. Read in the pinned source (2026-12-19):
  - The keyboard keeps one key per PC address, shared by all profiles; a
    profile only stores which PC it points to. `bluetoothctl remove`
    deletes the PC's side only.
  - Zephyr refuses a new pairing while it holds a key for that PC
    (`update_keys_check`, `smp.c`).
  - `BT_CLR` does nothing on an empty profile (`clear_profile_bond`,
    ZMK's `ble.c`): clear the profile that holds the PC.
  - `0x0b` (the keyboard's security request) is probably a side effect
    of the old key.
- **Clearing a profile that still points to the work PC deletes the
  shared key**, so also profile 1's: never clear 2 or 3 after pairing 1.
- **`settings_reset` on the left half only** would probably break the
  link between the halves (the right keeps its old key for the left).
  Last resort, and then on both halves.
- **`gh` CLI is not authenticated on the work PC** (`gh run view` exits
  with code 4).

## Plan

1. **Done (2026-12-19):** profiles 1-3 cleared at home by the user. The
   home PC is still paired and connected. The keyboard can't report
   whether the profiles are empty: step 2 is the test.
2. **At work, pair profile 1 and finish BUG-8 step 4** (no USB cable
   for the pairing):
   - `bluetoothctl remove E1:09:C5:59:B2:16`.
   - Hold Raise, then Low, tap `S` (`BT_SEL 1`), no `Esc`.
   - `bluetoothctl scan on`, left running; in another terminal,
     `bluetoothctl --agent NoInputNoOutput pair E1:09:C5:59:B2:16`, then
     `bluetoothctl trust E1:09:C5:59:B2:16`.
   - If it fails, a clear may have missed: remove it on the PC again,
     `S`, `D`, `F` each followed by `Esc` (never after `Q`, the home
     PC's profile 0), back to `S`, pair again. If it still fails, the
     explanation is wrong or incomplete: save
     `journalctl -k | grep -i smp` before trying anything else.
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

- Pairing profile 1 at work (Plan step 2).
- BUG-8: the five work checks (key-check page, profile 1) once paired at work.
- The Halcyon Corne itself (not bought, 2026-11-18).
- FEAT-21: "later".

## In progress

- The Sputnik's left half runs BUG-8's firmware (run `48967341711`),
  checked at home (profile 0) and over USB on profile 1 at work; BLE
  pairing on profile 1 is to be retried at work (Plan step 2).
- `pixi run hooks` was installed on the work PC on 2026-12-14.

## Unpushed

Nothing.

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

> Read `docs/HANDOFF.md`. I'm on the work PC: let's pair the Sputnik's
> profile 1 (Plan step 2), then finish BUG-8's five work checks. Don't
> push anything without asking me first.
