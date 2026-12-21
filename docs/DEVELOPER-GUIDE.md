# Developer guide

How work is done in this repo. **Read this before changing anything**,
whether you're a person or an AI. Adapted from the workflow used in
`homelab-iac`, keeping only what applies to a keymap repo.

The layout's ground rules (AZERTY OS, home-row mods, same-hand rule and
its exceptions) live in [`README.md`](../README.md#layout-ground-rules):
check every change against them.

## 1. The workflow

1. **Backlog first.** Anything non-trivial gets an entry (`BUG-N` or
   `FEAT-N`, see §3) with a Spec and an Implementation Plan before the
   keymap is changed.
2. **Change locally, as small atomic commits**, one logical change each.
   The README's layer drawing is generated, never edited by hand: run
   `pixi run draw` and commit the redrawn `keymap-drawer/` files **in the
   same commit** as the keymap change (R1). `pixi run audit` redraws and
   checks every legend against what AZERTY types; CI runs it too. GitHub Actions redraws it
   after every keymap push as a safety net.
   **Git hooks** run the quick checks before each commit, on what is
   staged (`.pre-commit-config.yaml`, since 2026-12-12; `pixi run hooks`
   installs them once per clone): the Python lint, clang-format, the
   redraw and audit, the lock files. When the drawing hook fails, it has
   redrawn `keymap-drawer/`: stage those files and commit again. Never
   skip a hook with `--no-verify`: fix what it found. A new way of doing something
   also gets a short "how and when to use it" note under its layer: the
   user has to build the habit, and the README is where they look it up.
3. **Push only with explicit approval.** A push to `main` makes GitHub
   Actions build new firmware. Nothing changes on the keyboard until the
   user flashes it, but a broken build blocks every later change.
   - Before pushing firmware, `pixi run build` builds every target
     locally in CI's container (podman needed): a failing build never
     reaches GitHub. Its `.uf2` files are never flashed.
   - `pixi run lint` checks all the code, after that build: the Python
     in `tools/` (`lint-py`: ruff's lint and format, mypy --strict,
     settings in `pyproject.toml`; CI's drawing workflow runs it too; the
     tools write through `logging`, never `print`: ruff's `T20`) and
     the C in `src/` (`lint-c`, our own ZMK behaviors since
     [`BUG-8`](RESOLVED.md#bug-8--is-a-dead-key-on-the-work-pc):
     clang-format with ZMK's style, clang-tidy with `.clang-tidy`).
     `pixi run uv run ruff format` and `pixi run lint-c --fix` format in
     place. A finding is fixed, or silenced in the tool's settings with a
     comment saying why (R4), never ignored.
   - Firmware changes go to a `dev` branch first. Once its build is
     green (every job and annotation read), fast-forward `main` to it and
     delete `dev`. If the drawing workflow added a "redraw the keymap"
     commit on `dev` (the drawing wasn't committed), fast-forward `main`
     to `origin/dev`, which includes it, then `git pull`.
   - If `main` has moved meanwhile (e.g. a keymap-editor commit), rebase
     `dev` onto it, push again and wait for the new build before
     fast-forwarding: never merge, never fast-forward an untested rebase.
   - Docs-only commits can go straight to `main` (they start no build).
4. **Check the build** after a push (Actions tab, or
   `gh run list --limit 1`). "The build is green" only proves it
   compiles.
5. **Verify on the keyboard** after flashing: type every changed key on
   the AZERTY OS and check the character it produces. Close the entry
   only after that. `tools/key-check.html` is the page for it, published
   as the user's pinned "Sputnik Key Check" artifact: rewrite its
   checklist for the firmware to verify, and republish it from there.
6. **Close the loop in the same session:** mark plan steps **Done**,
   then delete the entry, or move it to `docs/RESOLVED.md` if the
   resolution taught something non-obvious.

### Who may change what

- **The keymap is only changed in this repo** and flashed from the
  binaries GitHub Actions builds. No ZMK Studio edits.
- **The user also edits it with Nick Coutsos's
  [keymap-editor](https://nickcoutsos.github.io/keymap-editor/)**, which
  commits straight to `main` on GitHub and draws its layout from
  `config/corne_hw.json`. So:
  - `git pull` before changing anything: the remote may have editor
    commits.
  - The editor rewrites `config/corne_hw.keymap` in its own format: each
    layer's bindings as a grid, laid out from the `row`/`col` of each key
    in `config/corne_hw.json` (added 2026-10-16; one line per layer before).
    Keep that format so its diffs stay readable. A save (tested
    2026-10-16 and 2026-12-01) changes only the edited bindings, plus an
    empty `macros` block if there is none: behaviors, combos and
    comments survive.
  - Two keyboards, one keymap (`FEAT-20`): `config/halcyon_corne.keymap`
    only includes `config/corne_hw.keymap` for the Halcyon Corne. Never
    edit it. The editor leaves it alone: a save edits only
    `corne_hw.keymap` (tested 2026-12-01).
  - Editor commits don't follow the commit format below. GitHub Actions
    redraws the README's drawing after one, as a second commit: check
    the README text still matches.
  - The editor shows QWERTY keycodes, not what AZERTY types; the README
    drawing shows the AZERTY result (`keymap_drawer.config.yaml` maps
    each keycode to what it types, so a new keycode needs an entry there).
- **AI assistants** prepare local commits and stop there. They don't
  push without explicit approval for that push.
- **A command for the user fits on one short line** (they copy it from a
  neovim plugin, which breaks long lines). Anything longer becomes a
  script first.

### Commits

- Subject: `type(ID): what changed`, with `type` one of `feat`, `fix`,
  `docs`, `chore`, `ci`, and the backlog ID when there is one.
  Example: `feat(FEAT-2): plain ^ on the nav layer`.
- Body: **why**, and an **`Effect on push:`** line, for example
  "CI builds new firmware; nothing changes until flashed" or
  "docs only".
- A mistake caught before pushing is squashed into the commit it fixes,
  not added as a follow-up. Pushed history is never rewritten.

### Handoffs

When a session ends with work in flight (or grows too long),
`docs/HANDOFF.md` carries it to the next one. It is temporary: delete it
once its items are closed. It links to backlog entries rather than
restating them (R1), and always has these five sections:

1. **Goal:** what the work is for, in one or two sentences.
2. **Problems we're solving:** the backlog IDs involved, why each
   matters and where it stands.
3. **Main files:** the files being changed or checked, as paths.
4. **What failed:** dead ends, wrong assumptions and mistakes, so the
   next session doesn't repeat them. Lessons that outlive the handoff
   also go into a rule, an entry, or `RESOLVED.md`.
5. **Plan:** the next steps in order, each with how to verify it.

What waits on the user, working agreements and a ready-to-paste first
prompt follow.

## 2. Rules

### R1. One source of truth per fact
A fact written in two places drifts. The keymap owns the bindings; the
README's drawing is generated from it, and the README text explains
layers without repeating what the drawing shows. Link instead of
copying anywhere else.

### R2. Pin every version
A floating version changes the firmware without a commit: ZMK on
`main` can change what a binding does between two builds of the same
keymap ([`BUG-1`](RESOLVED.md#bug-1-zmk-and-its-build-workflow-floated-on-main)). Tools come from pixi when it has them.
Python is uv's (since 2026-12-12): `pyproject.toml` lists the packages,
`uv.lock` pins them, `.python-version` pins the interpreter, and pixi
pins uv and runs every Python command through `uv run --locked`. A new
package goes in `pyproject.toml` with `pixi run uv add`, never in
`pixi.toml`.

### R3. Check how the tool behaves; don't assume it
Before relying on how ZMK, the OS layout or an app handles a key,
confirm it in the docs or source, or test it on the keyboard. Examples
of traps here: QWERTY keycodes typed through an AZERTY layout, dead
keys (AZERTY's `^` and `¨`, which the Accents layer sends before a vowel;
`` ` `` is plain at home but a dead key on the work PC:
[`BUG-8`](RESOLVED.md#bug-8--is-a-dead-key-on-the-work-pc)), keypad
digits versus number-row digits.

### R4. Comments and docs explain why, and stay true
Comments say why a key is where it is. A behavior change updates the
comments and docs it contradicts in the same commit. State-dependent
claims carry a date.

## 3. The backlog

- `docs/TODO-bugs.md` (`BUG-N`), `docs/TODO-features.md` (`FEAT-N`).
  IDs are never reused.
- Entry template: `**Priority:**` and `**Complexity:**` (level first, then
  the reason), optional `**Quick win:** yes ...`, then `### Spec`,
  `### Implementation Plan` (numbered steps; finished ones start with
  `**Done (date):**`), optional `### Prerequisites` for open questions
  addressed to the user. Unknown sections stay `_Not yet discussed._`
  rather than invented.
- `**Depends on X**` lead-ins link entries.
- When closing an entry, `git grep -nw '<ID>'` and fix every reference.

## 4. Borrowed ideas

Entries marked **From Arsenik** come from
[Arsenik](https://github.com/OneDeadKey/arsenik) and its split variant
[Selenium](https://onedeadkey.github.io/selenium/), as implemented for ZMK
by [Ækeynox](https://github.com/OneDeadKey/zmk-config-aekeynox).

- Each one is studied with the user before any plan: it's adopted only
  if it fits the ground rules in the README.
- **Once one is adopted, the README credits Arsenik** (same commit as the
  keymap change), saying what was taken.

## 5. For AI assistants

- Read this guide, [`ASSISTANT-NOTES.md`](ASSISTANT-NOTES.md),
  `docs/HANDOFF.md` (if present), then the backlog, before assuming
  something is new. Lessons that outlive a handoff and concern the
  assistant rather than the keymap go in `ASSISTANT-NOTES.md`, not in a
  private memory.
- Follow §1's authorization rules exactly: prepare, explain, ask.
- **New or changed C code gets an independent review** before it's
  pushed, every time (user, 2026-12-12): after `pixi run lint` passes,
  start a fresh subagent (no shared context) on the commit, with the
  ZMK source at the pinned revision to compare against. Report its
  findings to the user with your view of each, and fix the accepted
  ones in the same commit.
- Keep the user's decisions: don't move a key they placed, or change an
  accepted exception, without saying so explicitly.
- Repo skills in `.claude/skills/` encode the recurring procedures:
  `keymap-change` (§1 steps 1-2), `ship-firmware` (steps 3-4),
  `key-check` (step 5), `close-entry` (step 6) and `handoff` (before a
  compaction or the end of a session). They follow this guide; if they
  disagree, the guide wins and the skill gets fixed in the same commit
  (R4). `AGENTS.md` points other agents here.
- When the same multi-step procedure has been done by hand two or three
  times, propose a new repo skill (or a pixi task, if it needs no
  judgment). Don't create one without the user's agreement.
