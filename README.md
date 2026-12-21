# Sputnik Handwired Split Corne – ZMK config

ZMK firmware configuration for a handwired 42-key split Corne (nice!nano, BLE).
The keymap lives in [`config/corne_hw.keymap`](config/corne_hw.keymap).

## Building and flashing

One keymap, two keyboards: `config/corne_hw.keymap` builds the Sputnik
(nice!nano) and the Halcyon Corne rev2 (Halcyon Wireless, LiPo battery
board). ZMK finds a keyboard's keymap by its shield name, so the Halcyon
has a `config/halcyon_corne.keymap`, but it holds no keys: it only
includes `corne_hw.keymap` and picks the 42-key layout. Both build
from splitkb's ZMK fork, through its copy at `vincent-moral/zmk`, pinned
in `config/west.yml` (`FEAT-20`). Their settings are repeated in
`config/corne_hw.conf` and `config/halcyon_corne.conf`: keep them in
step.

Every push to GitHub triggers the [build workflow](.github/workflows/build.yml).
Download the `firmware` artifact from the Actions run; it holds every
keyboard's files:

| Keyboard | Left half | Right half | Clears pairings and settings |
|---|---|---|---|
| Sputnik | `corne_hw_left-nice_nano__zmk-zmk.uf2` | `corne_hw_right-nice_nano__zmk-zmk.uf2` | `settings_reset-nice_nano__zmk-zmk.uf2` |
| Halcyon Corne | `halcyon_corne_left.uf2` | `halcyon_corne_right.uf2` | `halcyon_settings_reset.uf2` |

Both halves run the same build. **`pixi run flash`** does it (since
2026-12-12): it downloads the latest green build of `main`, says which
halves need it, then asks you to double-tap reset on each in turn (left
first) and waits for it. A half whose file is the one it last got is
skipped: a keymap change only changes the left half's file. It records
what it flashed on this machine, so after flashing from elsewhere use
`pixi run flash --all`. `left` or `right` flashes one half, `reset` the
settings reset (it asks first), `--run ID` picks another build,
`--halcyon` the other keyboard. Anything unexpected stops it with
`FLASH FAILED` (the Halcyon's drive is untested). On the Halcyon (splitkb's docs,
read 2026-11-18): double-tap reset, copy the file to the `HALCYON` drive,
then press reset once more after flashing, or a bootloader bug drains the
battery. The first time, flash `halcyon_settings_reset.uf2` on both
halves before the firmware.

The keymap is only changed through this repository: no ZMK Studio edits.

## Layout ground rules

- **The OS layout is French AZERTY.** The keymap sends QWERTY keycodes, so the
  bindings read differently from what is typed (`&kp Q` types `a`, `&kp N4` types `'`,
  `&kp RA(N0)` types `@`, …). The drawing below shows what is *typed*.
- **Home row modifiers**: GUI / Alt / Ctrl / Shift on `q s d f` and `j k l m`.
  The firmware enforces the same-hand rule for them: a home-row key only
  becomes a modifier when the next key is on the other hand or a thumb, or
  when held past 280 ms (200 ms for Shift, so quick capitals come out). To repeat a home-row letter (e.g. `j` in vim), tap
  it, then hold it.
- **Everything lives on the keyboard**, so it works plug and play on any
  machine with an AZERTY layout: no OS or app configuration is needed.
  A shortcut the keyboard can't produce on its own is tracked in the
  backlog, until there are enough of them to choose one strategy for all.
- **Never press two keys at the same time with the same hand.** Layers are held
  with a thumb, and their keys sit on the opposite hand. Accepted exceptions:
  - Bluetooth management: hold Low and Raise (both thumbs), then the
    key on the left home row (since 2026-10-19; on Low alone before, a
    slip switched profiles: `BUG-4`).
  - Modifier + arrow on the nav layer (selection, word jumps).
- **Accented letters come from the Accents key** (since 2026-10-20): tap
  Low, then a letter. One key at a time, so nothing is pressed together
  (the combos before it fired by accident on fast rolls: `BUG-7`).

## Layers

![The seven layers, as typed on the AZERTY OS](keymap-drawer/corne_hw.svg)

The drawing is generated from the keymap: GitHub Actions
redraws it after every keymap change, and `pixi run draw` does the same
locally. Never edit it by hand. To print it: each run of the "Draw
keymap" workflow on GitHub has `cheatsheet.pdf` (two A4 pages) to download, and
`pixi run cheatsheet` writes the same file to `keymap-drawer/` (not
committed). Each key shows what the AZERTY OS types;
a small legend below is the modifier or layer when held, and a red key is
the thumb that opens that layer.

Layers are held with a thumb, their keys on the other hand (Mods is
tapped instead):

- **Low** (left thumb): a numpad on the right, digits only (the symbols
  that were around it are on Raise since 2026-10-19). The digits are
  keypad keys: NumLock must be on (`NumLk` toggles it).
- **Raise** (right thumb): every symbol, on both hands, from Arsenik
  (see below). Held, only its left half follows the same-hand rule;
  Raise's own tap reaches the whole layer.
- **Accents** (Low, tapped alone): one accented letter. See below.
- **Mods** (right outer thumb, AltGr, tapped alone): one-shot modifiers
  where the home-row mods are. See below.
- **BT** (Low and Raise held together): Bluetooth profiles 0–4 and
  `BT clear`, which erases the current profile's pairing.
- **Nav** (left outer thumb, which has no tap since 2026-10-19: Super is
  on the home row): arrows on the right. `plain ^` types right away
  (AltGr+9), for vim and regexes.

### Accents: how and when to use it

Added 2026-10-20, inspired by Lafayette's single dead key, still a habit
to build. **Tap Low, then the key**, and the layer closes again:

| Tap Low, then | `e` | `z` | `d` | `s` | `a` | `q` | `u` | `j` | `h` | `i` | `k` | `o` | `l` | `c` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Types | é | è | ê | ë | à | â | ù | û | ü | î | ï | ô | ö | ç |

- The vowel's own key gives the most common accent (é, à, ù, î, ô); the
  key beside or under it gives the others.
- ê â î ô û and ë ï ö ü are AZERTY's dead key then the vowel, sent for you.
- Typing fast is fine (since 2026-10-25, `BUG-9`): what counts is that
  Low comes up before the letter does.
- Holding Low is still the numpad: keep it down until the digit is up.
- If no key follows the tap within 1.5 s, it lapses.
- Not covered yet: capitals (É, À…) and œ.

### Nav: how and when to use it

- **LazyVim's terminal: `nvim` Term** (added 2026-10-17) opens it from
  normal mode and hides it from inside. It replaces Ctrl+/, which needs
  Shift on AZERTY: the key sends Ctrl+`_`, LazyVim's built-in alias.

### Launcher

Since 2026-10-19 Super is only on the home row. **Super+Space** opens the
launcher on niri and DMS: hold `m`, tap Space. COSMIC opens its launcher
on Super alone: hold `m` until it turns into Super (about 0.3 s), then
let go.

### Raise symbols: how and when to use it

Added 2026-10-18, still a habit to build. Each thumb does one kind of
thing (2026-10-19): Raise is symbols, held or tapped; AltGr is
modifiers, held or tapped. All 30 programming symbols are
on Raise, none needs Shift: brackets on the left (`{ ( ) }` on the home
row, `[ ]` below), `/` and `?` without Shift.

- **Left-hand symbols: hold Raise**, type them, as many as you want.
- **Right-hand symbols (or any one): tap Raise, then the key.** The tap
  lasts for one key, so `->` is Raise tapped, `-`, then `>` with Raise
  held, or Raise tapped again.
- If no key follows the tap within 1.5 s, it lapses.
- A fast roll (Raise up just before the key) types the symbol too.
- `` ` `` types directly on both PCs, not as a dead key, **as long as
  the work PC stays on Bluetooth profile 1**, on both keyboards (since
  2026-12-12, [`BUG-8`](docs/RESOLVED.md#bug-8--is-a-dead-key-on-the-work-pc)). The work PC's AZERTY variant (`latin9`) types it
  from another key, so while profile 1 is selected the key sends that
  one, even over a USB cable (charging at work is fine). Every other
  profile gets the home key, which suits the standard French layout.
  Another `latin9` computer only gets a plain `` ` `` on profile 1,
  which would mean unpairing the work PC.

### Mods: how and when to use it

Added 2026-10-18, still a habit to build. For shortcuts with **two or
more modifiers** (kitty's Ctrl+Shift+T, niri's Super+Shift+arrow), which
the same-hand rule makes impossible with home-row mods alone.

- **Tap AltGr, tap a modifier** (`k` for Ctrl, `j` for Shift…): it
  applies to the next key. The layer closes after that one tap, so the
  next key is a normal letter, home row included.
- **Then use the other modifier as a home-row mod**, as for a capital.
  Ctrl+Shift+S: tap AltGr, tap `k`, then hold `j` + tap `s`.
- **Or tap AltGr before each modifier** when they're on the letter's
  hand: Ctrl+Shift+L is AltGr, `k`, AltGr, `j`, `l`.
- **One modifier stays a home-row mod**: Ctrl+S is still hold `k`, tap `s`.
- **Holding AltGr** is still AltGr, as soon as another key is pressed.
- If no key follows within 1.5 s, the modifier lapses.

## Credits

- [Arsenik](https://github.com/OneDeadKey/arsenik) and its split variant
  [Selenium](https://onedeadkey.github.io/selenium/), through their ZMK
  implementation [Ækeynox](https://github.com/OneDeadKey/zmk-config-aekeynox):
  the advice behind the home-row mod timing, and the 150 ms of the thumb
  keys with a tap,
  the one-shot
  modifiers of the Mods layer, and the raise layer's symbols (Arsenik's
  symbols layer, from Ergo-L, with Ækeynox's AZERTY keycodes).
- [Lafayette](https://qwerty-lafayette.org/): the idea of a single key
  that types every French accent (its ★ dead key), done in the firmware
  for AZERTY.
- [keymap-drawer](https://github.com/caksoylar/keymap-drawer), which draws
  the layers.
- ZMK's [timeless home-row mods](https://zmk.dev/docs/keymaps/behaviors/hold-tap)
  example, which the home-row mod settings follow.
