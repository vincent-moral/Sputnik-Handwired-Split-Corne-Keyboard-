# Bugs

Things that are wrong today. Reference an entry by its ID (`BUG-N`).

## BUG-5: AltGr stayed held on the PC, cause unknown

**Priority:** Low — seen once (2026-10-17), it cleared by itself.

**Complexity:** Unknown until the cause is known.

### Spec
- On 2026-10-17, every keyboard on the home PC (the Sputnik and the
  Corsair) typed as if AltGr were held. COSMIC keeps one modifier state
  for all keyboards, so one keyboard's lost key release affects them all.
- The journal shows the Sputnik reconnecting at 19:33:28, in the same
  second as a failed lock-screen password, and again at 19:52:07.
- Suspect: AltGr (right thumb, `&kp RALT`) held while the Bluetooth link
  or the link between the halves dropped, so its release never reached
  the PC. Not a profile switch (`BUG-4`): ZMK releases every key before
  switching (`update_current_endpoint` in `endpoints.c` at `4dd95d7`).
- If it happens again: tap the Sputnik's AltGr first, then the Corsair's,
  and note which one clears it and whether the Sputnik had just reconnected
  (`journalctl -b | grep -i clavier`).

### Implementation Plan
_Not yet discussed._

## BUG-8: `` ` `` is a dead key on the work PC

**Priority:** Medium — breaks plug and play: the same key types `` ` `` at
home and waits for a second key at work (seen 2026-10-20).

**Complexity:** Medium — no keycode types `` ` `` on both layouts (see
Spec), so the fix is a small custom ZMK behavior in this repo.

### Spec
- **Cause (found 2026-12-09):** the two PCs run different AZERTY
  variants. Home: xkb `fr` (basic), options
  `lv3:ralt_switch,compose:rctrl,caps:escape`. Work: `fr` variant
  **`latin9`**, model `pc105`, options `caps:escape` (`localectl status`
  captured 2026-12-09 by the chezmoi repo's work session, commit
  `9018c67` there). In `/usr/share/X11/xkb/symbols/fr`, AltGr+7 (`<AE07>`
  level 3) is `grave` in `basic` and `dead_grave` in `latin9`.
- **Every other key the keymap sends matches** on both variants
  (checked 2026-12-09 against the xkb file): the AltGr symbols
  `~ # { [ | \ ^ @ ] }` (`RA(N2…N0, MINUS, EQUAL)`), the dead `^`/`¨`
  of `&circ`/`&trema`, and the unmodified and shifted keys. Only `` ` ``
  differs.
- **No keycode types a plain `` ` `` on both:** `latin9` has one at
  AltGr+Shift+P (`<AD10>` level 4), which is `Þ` on `basic`; `basic`'s
  dead grave (AltGr+`*`) is `³` on `latin9`. On `latin9`, dead grave
  then Space (or dead grave twice) gives `` ` `` (Compose file), but the
  same sequence adds a stray character at home.
- niri binds `Alt+grave` and `Alt+Shift+grave` (switch between one
  app's windows: `config.kdl` in the user's chezmoi repo, read
  2026-12-01; moved here from
  [`FEAT-4`](RESOLVED.md#feat-4-workspace-switching-by-number-on-niri-and-cosmic),
  closed). It is confirmed (2026-12-09) that `` ` `` is a dead key
  there, so the keysym is `dead_grave` and the binding may never match;
  untested (R3). Check it on the work PC with this bug.
- **Fixes studied with the user (2026-12-09):**
  - *Rejected:* a toggled "latin9" layer (the user doesn't want to
    remember a switch, and ZMK loses toggled layers after deep sleep,
    unverified); changing the work PC's layout (breaks the
    keyboard-only rule).
  - *Leading candidate:* a small custom behavior (C, in this repo) that
    sends `RA(N7)` or `RA(LS(P))` depending on the active connection.
    The pinned ZMK (`80cf18d`) exposes it: `zmk_endpoint_get_selected()`
    in `app/include/zmk/endpoints.h` (USB or BLE plus profile index),
    `zmk_ble_active_profile_index()` in `ble.h`. The selected profile is
    saved, so it survives sleep. Only works if home and work use
    different connections.
  - *Fallbacks:* tap for home and double-tap for work on the same key; or
    keep the dead key and press Space after it at work.
- **Decided (user, 2026-12-12):** the custom behavior. While Bluetooth
  profile 1 (work) is selected the key sends `RA(LS(P))`, even over a
  USB cable (with ZMK's default output setting, USB first, which the
  keymap never changes, ZMK types over USB whenever one is plugged in,
  so charging at work would otherwise bring the dead key back: found in
  review);
  every other profile (home on 0, the phone and the Steam Deck on
  others) sends `RA(N7)`. The Halcyon Corne gets the same key: the work
  PC goes on its profile 1 too (FEAT-20 step 10). The phone and the Steam Deck are assumed to
  run fr(basic) and are untested (R3): check them the first time `` ` ``
  is needed there. keymap-editor isn't tested with the new behavior: the
  user works through this repo now (2026-12-12); test it if they use the
  editor again.

### Implementation Plan
1. **Done (2026-12-12):** **Behavior** `zmk,behavior-profile-morph`, in
   this repo's ZMK module: `src/behaviors/behavior_profile_morph.c`
   (modelled on ZMK's `behavior_mod_morph.c` at the pinned commit), its
   binding in `dts/bindings/behaviors/`, `CMakeLists.txt` and `Kconfig`
   at the root (central half only, as ZMK's own behaviors), and
   `cmake`, `kconfig`, `dts_root` in `zephyr/module.yml`. It reads
   `zmk_ble_active_profile_index()`, whatever the transport; a build
   check rejects a profile that doesn't exist. Reviewed by an
   independent assistant: its five points are fixed here.
   `pixi run lint` passes (added for it, 2026-12-12: clang-format
   18.1.8 with ZMK's style, clang-tidy 18.1.8 with `.clang-tidy`). A
   second independent review checked both commits: its points are
   fixed in them.
2. **Done (2026-12-12):** **Keymap:** `&grave` replaces `&kp RA(N7)` on
   Raise; legend in `keymap_drawer.config.yaml`; `tools/audit_drawing.py`
   reads both keycodes from the keymap and checks the work one against
   fr(latin9); README note under "Raise symbols".
   `pixi run audit` and `pixi run build` (every target of both
   keyboards) pass.
3. **Done (2026-12-12):** **Ship** with `ship-firmware`: every job
   green on `dev`, then on `main` at `eb2aaae` (run `48962115714`), no
   annotations; CI compiled the behavior in both left halves only.
4. **Verify** with `key-check`, after `pixi run flash` (the left half
   only: the right half's file is unchanged, checked 2026-12-12): at home
   (profile 0) and at work (profile 1), `` ` `` types at once, alone and
   doubled; at work, also with the left half on a USB cable; at work,
   niri's `Alt+grave` and `Alt+Shift+grave` switch between one app's
   windows (they may match or not: the key now sends
   Alt+AltGr+Shift+P), and ` in kitty and LazyVim triggers no Shift+P
   shortcut. If the key does nothing at all, the behavior isn't in the
   firmware (a build passes without it). Then `close-entry`.
   - **Done (2026-12-13):** left half flashed with run `48967341711`.
     At home, profile 0 (key check report): `` ` `` types at once,
     `` ` `` then `a` stays `` `a ``, and the Raise symbols next to it
     are unchanged.
   - Left: every work check (profile 1, `` `` `` and `` `a ``, USB cable,
     niri, kitty and LazyVim): not checked yet.

### Prerequisites
- **Done (2026-12-09):** the work PC's layout (see Spec).
- **Done (2026-12-12):** how the Sputnik connects (user): home PC on
  Bluetooth profile 0, work PC on profile 1. The phone and the Steam
  Deck may take other profiles. The connections differ, so the leading
  candidate works.
