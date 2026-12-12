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

**Complexity:** _Not yet discussed._ No single keycode types `` ` `` on
both layouts (see Spec), so the fix needs a decision from the user.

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

### Implementation Plan
_Not yet discussed._

### Prerequisites
- **Done (2026-12-09):** the work PC's layout (see Spec).
- **Done (2026-12-12):** how the Sputnik connects (user): home PC on
  Bluetooth profile 0, work PC on profile 1. The phone and the Steam
  Deck may take other profiles. The connections differ, so the leading
  candidate works.
