# Handoff (2026-12-14)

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
  2026-12-13); the three home checks (profile 0) pass. On the work PC
  (2026-12-14), switching to profile 1 over USB confirmed `&grave` types
  a plain `` ` `` (`behavior_profile_morph` works). Re-pairing profile 1
  over Bluetooth on the work PC failed (`AuthenticationFailed`); once
  paired, run the five work checks (profile 1) and `close-entry`.
- **FEAT-20** ([entry](TODO-features.md#feat-20-firmware-for-the-halcyon-corne-from-the-same-keymap)):
  step 9 done (2026-12-13: a day of use on the fork, wake from sleep
  feels better). Step 10 waits on the Halcyon (not bought).
- **BUG-5, FEAT-8, FEAT-18:** no action pending. **FEAT-21:** "later".

## Main files

- `docs/TODO-bugs.md` (BUG-8 step 4), `docs/TODO-features.md` (FEAT-20).
- `config/corne_hw.keymap` (`&grave`, `bt_layer`, `conditional_layers`).
- `tools/key-check.html`: BUG-8's checklist, published to the pinned
  "Sputnik Key Check" artifact (`https://claude.ai/artifact/Lykm8JfAtP6KVqetzvraFx`,
  version `1797167758-bc61`).
- Local state (git-ignored): `.zmk/flashed.json` (on home PC).

## What failed (don't repeat)

Lasting habits are in [`ASSISTANT-NOTES.md`](ASSISTANT-NOTES.md).

- **Work PC was paired on profile 2, not profile 1:** the first work
  key-check sent `RA(N7)` (dead `` ` ``) because `E1:09:C5:59:B2:16` was
  paired on profile 2. Always verify which profile is active before
  blaming the firmware.
- **Holding Low before Raise blocks `bt_layer`:** `low_layer` maps the
  Raise thumb to `KP_N0`, whereas `raise_layer` leaves the Low thumb
  `&trans`. Hold **Raise** (~200 ms) **first**, then **Low** (~200 ms)
  to reach `bt_layer` (and wait > 150 ms for `ltsl` before tapping
  `BT_SEL` / `BT_CLR`).
- **BLE pairing on `E1:09:C5:59:B2:16` failed with `AuthenticationFailed`:**
  after `bluetoothctl remove E1:09:C5:59:B2:16`, both `bluetoothctl pair`
  and `--agent NoInputNoOutput pair` fail with
  `org.bluez.Error.AuthenticationFailed`, and `journalctl -k` logs
  `Bluetooth: hci0: unexpected SMP command 0x0b from e1:09:c5:59:b2:16`
  even after `BT_CLR`, a single reset on the left half, and
  `bluetoothctl power off/on`.
- **`gh` CLI is not authenticated on the work PC** (`gh run view` exits
  with code 4).

## Plan

1. **Isolate the BLE pairing failure on the work PC:**
   - Hold **Raise** (~200 ms) then **Low** (~200 ms), tap **`F`**
     (`BT_SEL 3`), then **`ESC`** (`BT_CLR`), and release.
   - Run `bluetoothctl --timeout 6 scan on` to check whether profile 3
     advertises a different MAC address and pairs with
     `bluetoothctl --agent NoInputNoOutput pair <MAC>`.
   - Resolve profile 1 pairing (or decide whether to switch `grave`'s
     `profile` property if needed).
2. **BUG-8 step 4, at work:** open `https://claude.ai/artifact/Lykm8JfAtP6KVqetzvraFx`
   (results carry over, `res-1213`), select profile 1 and run the five
   work checks, then paste the report. Record only what it says in
   `docs/TODO-bugs.md`; if all work, `close-entry` (check
   `git grep -nw BUG-8`). If the niri check fails, open a new entry
   rather than keeping BUG-8 open.
3. **FEAT-20 step 10**, when the Halcyon arrives (work PC on profile 1;
   `pixi run flash --halcyon`, whose drive detection and EIO handling
   are untested on its bootloader).

## Waiting on the user

- Profile 3 BLE pairing sanity check on the work PC.
- BUG-8: the five work checks (key-check page, profile 1) once paired.
- The Halcyon Corne itself (not bought, 2026-11-18).
- FEAT-21: "later".

## In progress

- The Sputnik's left half runs BUG-8's firmware (run `48967341711`),
  checked at home (profile 0) and over USB on profile 1 at work; BLE
  pairing on profile 1 at work is blocked.
- `pixi run hooks` was installed on the work PC on 2026-12-14.

## Unpushed

- `docs: handoff 2026-12-14` (docs only, if committed locally).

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

> Read `docs/HANDOFF.md`. Let's test profile 3 (`Raise` -> `Low` -> `F`
> -> `ESC`) and `bluetoothctl scan` to unblock BLE pairing on the work
> PC, then finish BUG-8's five work checks on profile 1. Don't push
> anything without asking me first.
