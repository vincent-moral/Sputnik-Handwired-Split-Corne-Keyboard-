# Resolved

Closed entries whose resolution taught something worth keeping. The
lesson, not a how-to; the change itself is in git.

## BUG-1: ZMK and its build workflow floated on `main`

**Closed:** 2026-10-16

`config/west.yml` and `.github/workflows/build.yml` both followed ZMK's
`main`, so an upstream change could alter the firmware between two builds
of the same keymap. Both are now pinned to the same commit (`4dd95d7`)
and must be upgraded together, in a commit of their own, with ZMK's
changes read.

Two things that weren't obvious:

- ZMK's latest release (`v0.3.0`, 2025-08-01) is far behind `main`:
  "pin to the latest release" would have been a downgrade. Pin to a
  commit, and compare dates before choosing a tag.
- ZMK's reusable workflow builds inside the
  `zmkfirmware/zmk-build-arm:stable` image, a floating tag callers can't
  override, on `ubuntu-latest` runners (moving to Ubuntu 26 from
  2026-10-19, per the CI notice). Accepted as a gap: pinning either means
  copying the whole workflow into this repo. If a build ever breaks or changes with no
  commit here, suspect that image first.

## BUG-2: The build workflow's path filter wasn't a real GitHub Actions key

**Closed:** 2026-10-16

`.github/workflows/build.yml` filtered pushes with `paths-before-commit`,
which GitHub Actions doesn't know. It didn't reject the workflow: it
silently ignored the key, so every push built firmware, docs-only ones
included. Replaced with `paths-ignore` for `**.md` and `docs/**`; the
docs-only push of `b83f135` started no run.

The lesson: a workflow that runs doesn't prove its filters work. Check
the behavior with a push that should be skipped (R3).

## BUG-3: A quick arrow on the nav layer could type Super + a letter

**Closed:** 2026-10-16

The left outer thumb (tap Super, hold nav) used ZMK's `&lt`, which is
tap-preferred with a 200 ms term: thumb + arrow released within 200 ms
gave Super and a letter. It is now a custom hold-tap (`lthp`):
hold-preferred, 150 ms, no `quick-tap-ms`, following Arsenik. Verified
on the keyboard: a quick nav + arrow gives the arrow, and a tap alone
opens COSMIC's launcher.

The lesson: `&lt` suits keys that are mostly tapped. A thumb whose
layer is used in fast rolls needs hold-preferred, so the layer wins as
soon as another key is pressed.

## FEAT-12: A readable Bluetooth name

**Closed:** 2026-10-16

`CONFIG_ZMK_KEYBOARD_NAME="Clavier Vincent"` in `config/corne_hw.conf`
names the keyboard over Bluetooth and USB (`lsusb`), verified on both.

Two things that weren't obvious:

- ZMK caps the name at 16 characters (`BT_DEVICE_NAME_MAX`) so it fits
  in the advertising data: the first choice, "Clavier de Vincent", had 18.
- ZMK keeps the name in its settings, so a new firmware alone doesn't
  apply it: flash `settings_reset` first, which also deletes every
  Bluetooth pairing.

## FEAT-5: Generate the README's layer diagrams from the keymap

**Closed:** 2026-10-17

The README's hand-drawn diagrams are replaced by a drawing generated
with keymap-drawer (`pixi run draw`), which a GitHub Actions workflow
(`draw.yml`) redraws and commits after every keymap push. The same run
attaches a printable A4 `cheatsheet.pdf`. Verified: the README reads
well in GitHub's light and dark themes; a keymap-editor save on a test
branch was followed 12 s later by a "redraw the keymap" commit showing
the change, with no firmware build for that commit.

Things that weren't obvious:

- The drawing found drift on its first run: the hand-drawn low and raise
  diagrams were already wrong. Hand-kept copies of the keymap drift
  even when everyone means to update them (R1).
- keymap-drawer isn't on conda-forge; pixi pins its PyPI release in
  `pixi.lock` all the same, and CI installs from that lockfile, so local
  and CI drawings are byte-identical.
- keymap-drawer draws QWERTY keycode names: the AZERTY legends come
  from `keymap_drawer.config.yaml`, so a new keycode needs an entry
  there or it shows up under its raw name.
- Commits pushed with `GITHUB_TOKEN` start no other workflow, so the
  bot's drawing commit never rebuilds the firmware.
- ImageMagick 6 ignores the SVG's CSS (keys come out as black boxes), so
  inline previews in kitty/neovim through it don't work; librsvg renders
  it correctly, and `:MarkdownPreview` shows it in the browser.
- The editor test confirmed `FEAT-11`: the first save laid the keymap
  out as a grid, with only the edited key changed.

## FEAT-3: LazyVim Ctrl+/ (toggle terminal) on AZERTY

**Closed:** 2026-10-17

Nav + bottom right (`&kp LC(N8)`) toggles LazyVim's terminal, from
normal mode and from inside the terminal. Verified on the keyboard.

Things that weren't obvious:

- Ctrl+/ can't be sent from an AZERTY keyboard at all: `/` is Shift+`:`,
  and kitty's keyboard protocol hands neovim `<C-S-:>`, not `<C-/>`.
- LazyVim also maps the legacy alias `<C-_>`, and `_` is unshifted `8`
  on AZERTY, so Ctrl+`8` reaches it as `<C-_>`. Look for an app's
  alternate binding before calling a shortcut impossible.
- It set the rule now in the README: everything lives on the keyboard,
  nothing in app or OS config; shortcuts it can't handle get tracked.

## FEAT-7: Sticky modifiers and sticky layers

**Closed:** 2026-10-18, together with `FEAT-1` (keys holding two
modifiers at once), which it replaces.

Tapping Raise opens a one-shot Mods layer of sticky modifiers; holding
Raise is unchanged. Verified on the keyboard with a key-test page:
Ctrl+Shift+S both ways, a modifier lapsing after 1 s, Raise still held
for symbols, and kitty's Ctrl+Shift+T.

Things that weren't obvious:

- A layer of sticky modifiers that stays open while you stack them
  makes its own keys untypeable: with the modifiers on the home row,
  Ctrl+S would have been impossible (the user's question). ZMK's default
  `&sl` closes on the first key, modifiers included, which is what's
  wanted; each extra modifier takes one more Raise tap.
- Mixing styles is the short path: one sticky modifier, then the other
  as a home-row mod, as for a capital.
- The compiler isn't on conda-forge, so pixi can't build ZMK, but CI's
  own image (`zmkfirmware/zmk-build-arm`, pinned by digest) runs under
  podman; the local build matched CI's warnings and firmware sizes to
  the byte. Its warnings became `BUG-6` and `FEAT-13`.
- Five layers no longer fit one A4 page: the cheatsheet is two pages.

## FEAT-10: Arsenik's symbols layer for the raise layer

**Closed:** 2026-10-20

Raise holds all 30 programming symbols (Arsenik's layer, from Ergo-L),
none needing Shift; its tap gives one symbol from either hand (since
`FEAT-14`). Low's duplicate symbols were removed. Verified on the
keyboard with the key-check page.

Things that weren't obvious:

- Ækeynox picks AZERTY keycodes per OS: on this Linux `` ` `` and `~`
  are plain with AltGr, but the user's work PC types `` ` `` as a dead key
  (2026-10-20, `BUG-8`). Check symbols on every computer, not one.
- `*` comes from the key next to Enter (`BSLH`), not the keypad: vim's
  `*` search needs the real character.
- Keeping duplicates "while learning" backfired: the user kept reaching
  for the old ones, and asked for them gone after one day.

## FEAT-14: Each sticky tap on the thumb that matches it

**Closed:** 2026-10-20

Raise is symbols, held or tapped; AltGr is modifiers, held or tapped.
Sticky keys wait 1.5 s. Verified on the keyboard.

Things that weren't obvious:

- Two sticky taps on neighbouring thumbs got mixed up within a day. One
  kind of thing per thumb, whether tapped or held, fixed it.
- The `&sl`/`&sk` timeout is changed with copies (`ssl`, `ssk`) in the
  `behaviors` node rather than overrides outside the root node, which
  the keymap-editor might not keep.
- A `raw_binding_map` entry in `keymap_drawer.config.yaml` replaces the
  parsed binding: the layers those thumbs open lost their red "opens the
  layer" mark until 2026-10-20. The draw task now adds the "sticky"
  label after parsing instead.

## FEAT-15: The nav thumb without Super

**Closed:** 2026-10-20

The left outer thumb is plain Nav, instantly; Super is only on the home
row. Verified: Super+Space opens niri's launcher (hold `m`, tap Space),
and `m` held alone sends Super alone, which COSMIC's launcher wants.

## BUG-4: A slip on the Low layer could switch the Bluetooth profile

**Closed:** 2026-10-20

The BT keys live on a layer that only opens while Low and Raise are both
held (a ZMK conditional layer). Verified: Low alone keeps the connection;
Low + Raise switch profiles.

Things that weren't obvious:

- After a profile switch, ZMK stays connected to the old host but stops
  sending it keys (`zmk_ble_prof_select` in `ble.c` at `4dd95d7`): the PC
  showed the keyboard as connected while nothing typed.
- An accepted exception to the same-hand rule (Bluetooth on Low) still
  cost two accidents in three days. Moving it behind both thumbs keeps
  the keys where they were.


## FEAT-16: A sticky Accents key instead of the combos

**Closed:** 2026-10-20, together with `BUG-7` (combos missing, then
firing by accident, when typing fast), which it replaces.

Tapping Low opens a one-shot Accents layer: tap Low, then a letter.
The six accent combos are gone. Verified on the keyboard with the
key-check page: every accent, the `^` and `¨` dead-key vowels, the tap
lapsing after 1.5 s, Low still held for digits, Low + Raise still
reaching Bluetooth, fast rolls staying letters, two clean sentences.

Things that weren't obvious:

- A combo's timeout has no right value for fast typing: at 50 ms
  accents were missed (`er` for `é`), at 70 ms fast rolls on the same
  pairs became accents. Only a sequence (one key, then the next) fixes
  both.
- The idea came from Lafayette's single dead key, but Lafayette is an OS
  layout. The firmware sends AZERTY keycodes after the tap, so nothing
  is installed on the computer.
- A dead-key vowel (ê, ë…) is one `zmk,behavior-macro-one-param` macro
  per dead key, with the vowel as its parameter, rather than one macro
  per letter.

## FEAT-17: Keep the local build and the drawing audit in the repo

**Closed:** 2026-10-20

`pixi run build` builds every target in CI's container before a push;
`pixi run audit` checks every legend in the drawing against what AZERTY
types, and CI runs it before committing a drawing. First push: audit 0
problems in CI, firmware sizes identical to the local build.

Things that weren't obvious:

- Scripts kept outside the repo (Claude's scratchpad) were wiped three
  times in three days: anything a workflow step relies on lives in git.
- The layout files come from pixi (`xkeyboard-config`), so the audit
  checks the same `fr` (basic) in CI and locally. podman can't: rootless
  podman needs setuid helpers a pixi package can't install.
- On 2026-10-20 the build jobs ran on Ubuntu 24.04, not 26 yet. The
  firmware didn't change: it compiles in the pinned container either way.

## BUG-6: The right half asked for USB keyboard support it can't have

**Closed:** 2026-10-20

`CONFIG_ZMK_USB=n` in the right half's own conf
(`boards/shields/corne_hw/corne_hw_right.conf`). Verified: the warning
is gone locally and in CI, and the firmware is byte-identical, so the
keyboard can't behave differently.

Things that weren't obvious:

- The `y` came from ZMK's nice!nano board defconfig, not from this repo:
  ZMK's own Corne on a nice!nano would warn the same way.
- A `Kconfig.defconfig` default loses to a board's `CONFIG_…=y`
  assignment, so our `def_bool n` never did anything. A `.conf` file
  merged after the board's defaults does override it.

## FEAT-13: The shield as a module, out of `config/boards`

**Closed:** 2026-10-20

The repo is a ZMK module (`zephyr/module.yml`), and the shield lives in
`boards/shields/corne_hw/`, laid out like ZMK's own Corne. `config/`
keeps the keymap, the `.conf`, `west.yml` and the editor's layout file.
Verified: no deprecation warning locally or in CI, the three `.uf2`
byte-identical to before the move, and the keymap-editor still loads the
keymap.

Things that weren't obvious:

- ZMK's build workflow switches to module mode on its own when
  `zephyr/module.yml` exists: no workflow change was needed.
- Comparing `.uf2` hashes before and after is the strongest check for a
  change that shouldn't touch the firmware; it also closed `BUG-6`
  without a keyboard test.

## BUG-9: A fast tap of Low, then a letter, missed the accent

**Closed:** 2026-11-01

Low and Raise are balanced hold-taps (150 ms): a roll that lets go of
the thumb first is the tap. Verified by about a week of daily use: "feels
good so far" (user, 2026-11-01). The user ran the key-check page but
didn't report its results.

Things that weren't obvious:

- The miss looked like a timeout problem, but the 1.5 s sticky timeout
  only matters when slow. Typing fast, the letter goes down before the
  thumb is up, and hold-preferred calls that the hold.
- It reverses `BUG-3`'s lesson for these thumbs: hold-preferred suits a
  thumb that is only held (Nav). A thumb that is also tapped before a
  letter needs the release order to decide.
- On Raise the tap and the hold open the same layer, so balanced cost
  nothing there.

## FEAT-19: Study: measuring typing per key, and the firmware's decisions

**Closed:** 2026-11-21, dropped by the user: they tune `FEAT-6`'s
timings by feel rather than build a measurement. Nothing was built.

Things that weren't obvious, if measuring comes back:

- **No computer-side tool sees real key timing on this keyboard**
  (browser page, keybr, Monkeytype, a native app alike). While a
  hold-tap is undecided, ZMK holds back the keys pressed meanwhile and
  replays them after its decision (`behavior_hold_tap.c` at `4dd95d7`):
  `f` then `i` reach the computer together, the real hold time already
  lost. Only the keyboard sees it.
- **The cheapest measurement is ZMK's USB debug log** (snippet
  `zmk-usb-logging`): no firmware code, one more build target. The
  hold-tap logs each undecided hold-tap, each captured key and each
  `decided tap/hold` with its flavor, timed by the keyboard. Needs the
  left half on USB for the session.
- keybr (AGPL, read 2026-11-01) models one character per PC key: no
  layers, no hold-taps, no key-up timing; its users with home-row mods
  see those letters at half speed. A fork is a large TypeScript
  monorepo on an active upstream.
- A live trainer would need a ZMK telemetry module (subscribing to
  `zmk_position_state_changed` and friends; hold-tap decisions aren't
  events) streaming over USB, and right-half keys are timed on arrival
  at the left half, so they carry the split link's delay. A keystroke
  stream is a keylogger: off by default if ever built.

## FEAT-6: Home-row mods that only trigger with the other hand

**Closed:** 2026-11-25. Verified 2026-10-16 (fast rolls give letters,
`k`+`c` copies, Shift + nav + arrow selects) and, for the 200 ms Shift
term, in daily use: "it works very well" (2026-11-25). The
`quick-tap-ms` question (tap-then-hold `j` repeats only with a fast
second press) was dropped by the user.

Four custom hold-taps (`hml`/`hmr`, `hsl`/`hsr`) after ZMK's "timeless
home-row mods": `balanced`, `hold-trigger-on-release`, the other hand
and all thumbs as `hold-trigger-key-positions`, `require-prior-idle-ms`
on all but Shift. Things that weren't obvious:

- **With `balanced` and `hold-trigger-on-release`, key order alone
  can't tell a capital from a roll.** `f`→`i` with `f` released first
  is a tap unless the tapping term ran out first. A quick capital and a
  fast roll (`fin`) look the same; only how long `f` was held separates
  them. So the Shifts got their own, shorter term (280 → 200 ms) while
  the other mods kept 280. The cost: a slow roll holding `f` or `j`
  over 200 ms types a capital.
- **ZMK counts `quick-tap-ms` from the first tap's press**, not its
  release (`behavior_hold_tap.c` at `4dd95d7`), so the tap-then-hold
  repeat window is shorter than it reads.
- **Shift stays instant** (no `require-prior-idle-ms`), so a capital
  right after a quick space still works.
- **keymap-editor keeps custom behaviors:** opening and saving the
  keymap left behaviors, combos and comments byte-identical.

## FEAT-4: Workspace switching by number on niri and COSMIC

**Closed:** 2026-12-01, dropped by the user: they only step between
workspaces (`Mod+U`/`Mod+I`, `Mod+Page_Up`/`Page_Down`), which the
keyboard already types. Nothing was built or tested.

Things that weren't obvious, if switching by number comes back:

- **niri's `Mod+1`…`Mod+9` name the keysyms `1`…`9`** (`dms/binds.kdl`
  in the user's chezmoi repo, read 2026-12-01). AZERTY types those only
  with Shift: the unshifted number row types `&é"'(-è_ç`. Whether niri
  matches them from the number row (Shift held) or from the keypad was
  never tested (R3).
- **Low's digits are keypad keys** (`KP_N1`…, `FEAT-18`), so
  Super + a Low digit sends a keypad keysym, not `1`.
- **Held Super + a Low digit breaks the same-hand rule** (README ground
  rules): Super is on both pinkies, Low on the left thumb and its digits
  on the right hand, so one hand always holds two keys. The sticky Super
  on the Mods layer, then Low and the digit, would avoid it (untested,
  keymap of 2026-12-01).
- Home's COSMIC shortcuts stop mattering once it moves to niri + DMS
  (user, 2026-12-01).

## BUG-8: `` ` `` is a dead key on the work PC

**Closed:** 2026-12-21

Verified on the Sputnik's left half (run `48967341711`, flashed
2026-12-13):

- Home, profile 0 (2026-12-13): `` ` `` types at once, `` ` `` then
  `a` stays `` `a ``, and the Raise symbols next to it are unchanged.
- Work, profile 1 (2026-12-21, after clearing profiles 1–3 and
  re-pairing): `` ` `` types at once, `` `` `` and `` `a `` work with
  no `à`, `` ` `` stays plain with the left half on a USB cable, and
  `` ` `` in kitty and LazyVim triggers no `Shift+P` shortcut.
- Dropped by the user (2026-12-21): niri's `Alt+grave` and
  `Alt+Shift+grave` don't switch windows (and holding Raise with `P`,
  or `Alt+Shift+grave`, breaks the same-hand rule), and the user
  doesn't use those shortcuts.

The fix is a small custom behavior in this repo
(`zmk,behavior-profile-morph`, `src/behaviors/behavior_profile_morph.c`):
`&grave` sends `RA(LS(P))` while Bluetooth profile 1 is selected and
`RA(N7)` on every other profile. Things that weren't obvious:

- **Different AZERTY variants:** home runs `fr` (basic), where AltGr+7
  is `grave`; work runs `fr` (`latin9`), where AltGr+7 is `dead_grave`
  and plain `` ` `` is at AltGr+Shift+P (`Þ` on `basic`). Every other
  key in the keymap matches between the two variants (checked
  2026-12-09 against `/usr/share/X11/xkb/symbols/fr`).
- **Check the selected profile, not the transport:** with ZMK's default
  output preference (USB first), plugging in a USB cable to charge at
  work switches output to USB while profile 1 stays selected. Checking
  `zmk_ble_active_profile_index()` keeps `` ` `` plain over USB too.
- **ZMK shares one Bluetooth key per peer address across all profiles**
  (Zephyr's `update_keys_check` in `smp.c` and ZMK's
  `clear_profile_bond` in `ble.c`): removing the bond on the PC alone
  left the keyboard holding the work PC's key via profile 2 or 3,
  which blocked pairing on profile 1 (`unexpected SMP command 0x0b`,
  `AuthenticationFailed`). Clearing profiles 1–3 on the keyboard and
  re-pairing profile 1 worked on the first try. Clearing a profile
  that points to a PC later deletes that shared key.
- **Untested (R3):** the phone and the Steam Deck are assumed to run
  `fr` (basic); check them the first time `` ` `` is needed there.
  `keymap-editor` isn't tested with `&grave`.
