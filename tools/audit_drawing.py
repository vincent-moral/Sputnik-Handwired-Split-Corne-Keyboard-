"""Check the README's drawing against what the keyboard really types (FEAT-17).

For every binding in config/corne_hw.keymap, work out what the AZERTY OS
types (xkb `fr` basic, from the pixi-pinned xkeyboard-config) and compare
it with the legend in keymap-drawer/corne_hw.yaml. Also check that every
layer but Base marks the thumb that opens it (lost once, 2026-10-19).
A profile-morph key (BUG-8) is drawn as its home binding; its work
binding must type the same on the work PC's xkb `fr(latin9)`.

Run with `pixi run audit`; exits 1 and lists every mismatch.
"""

import logging
import os
import re
import sys
import unicodedata
from typing import Any

import yaml

logger = logging.getLogger(__name__)

XKB = os.path.join(os.environ.get("CONDA_PREFIX", "/usr"), "share/X11/xkb/symbols")
KEYMAP = "config/corne_hw.keymap"
DRAWING = "keymap-drawer/corne_hw.yaml"


def read(path: str) -> str:
    with open(path) as f:
        return f.read()


def xkb_section(path: str, name: str) -> str:
    text = read(os.path.join(XKB, path))
    m = re.search(rf'xkb_symbols "{name}" \{{(.*?)\n\}};', text, re.S)
    return m.group(1) if m else text


def xkb_levels(variant: str) -> dict[str, list[str]]:
    """Each key's levels; later files override earlier ones, as fr(basic)
    and fr(latin9) include latin, then pc."""
    levels_of: dict[str, list[str]] = {}
    for path, name in [("pc", "pc105"), ("latin", "basic"), ("fr", variant)]:
        for key, levels in re.findall(r"key <(\w+)>\s*\{\s*\[([^\]]*)\]", xkb_section(path, name)):
            levels_of[key] = [lv.strip() for lv in levels.split(",")]
    return levels_of


LEVELS = xkb_levels("basic")
LATIN9 = xkb_levels("latin9")

KEYSYMS = {
    "ampersand": "&",
    "eacute": "é",
    "quotedbl": '"',
    "apostrophe": "'",
    "parenleft": "(",
    "minus": "-",
    "egrave": "è",
    "underscore": "_",
    "ccedilla": "ç",
    "agrave": "à",
    "parenright": ")",
    "equal": "=",
    "plus": "+",
    "asciitilde": "~",
    "numbersign": "#",
    "braceleft": "{",
    "bracketleft": "[",
    "bar": "|",
    "grave": "`",
    "backslash": "\\",
    "asciicircum": "^",
    "at": "@",
    "bracketright": "]",
    "braceright": "}",
    "dollar": "$",
    "ugrave": "ù",
    "percent": "%",
    "asterisk": "*",
    "comma": ",",
    "question": "?",
    "semicolon": ";",
    "period": ".",
    "colon": ":",
    "slash": "/",
    "exclam": "!",
    "less": "<",
    "greater": ">",
    "EuroSign": "€",
}
COMBINING = {"dead_circumflex": "̂", "dead_diaeresis": "̈"}

# ZMK keycode -> xkb key name (the QWERTY position it sits on).
XKB_KEY = {"BSLH": "BKSL", "NUBS": "LSGT"}
for row, names in [
    ("AE", "N1 N2 N3 N4 N5 N6 N7 N8 N9 N0 MINUS EQUAL"),
    ("AD", "Q W E R T Y U I O P LBKT RBKT"),
    ("AC", "A S D F G H J K L SEMI SQT"),
    ("AB", "Z X C V B N M COMMA DOT FSLH"),
]:
    for i, name in enumerate(names.split()):
        XKB_KEY[name] = f"{row}{i + 1:02d}"


def types(keycode: str, layout: dict[str, list[str]] = LEVELS) -> str | None:
    """What `&kp keycode` types; None if it isn't a printing key."""
    mods: set[str] = set()
    while m := re.match(r"(LS|RS|RA|LC|RC|LA|LG)\((.*)\)$", keycode):
        mods.add(m.group(1))
        keycode = m.group(2)
    if keycode not in XKB_KEY or mods - {"LS", "RS", "RA"}:
        return None
    levels = layout[XKB_KEY[keycode]]
    level = (2 if "RA" in mods else 0) + (1 if mods & {"LS", "RS"} else 0)
    return KEYSYMS.get(levels[level], levels[level])


def dead_then(dead_keycode: str, vowel_keycode: str) -> str:
    """A dead key, then a vowel: the composed letter."""
    dead, vowel = types(dead_keycode), types(vowel_keycode)
    if dead not in COMBINING or vowel is None:
        logger.error("%s then %s: not a dead key and a letter", dead_keycode, vowel_keycode)
        sys.exit(1)
    return unicodedata.normalize("NFC", vowel + COMBINING[dead])


# The Accents layer's macros (FEAT-16): which dead key each one sends first.
MACROS = {"circ": "LBKT", "trema": "LS(LBKT)"}
# Profile-morph behaviors (BUG-8), read from the keymap: label -> (home
# keycode, work keycode).
MORPHS = {
    label: (home, work)
    for label, home, work in re.findall(
        r'(\w+): \w+ \{[^}]*?compatible = "zmk,behavior-profile-morph";[^}]*?'
        r"bindings = <&kp (\S+)>, <&kp (\S+)>;",
        read(KEYMAP),
    )
}


def expected(binding: str) -> str | None:
    if binding.startswith("&") and binding[1:] in MORPHS:
        return types(MORPHS[binding[1:]][0])
    if m := re.match(r"&kp (\S+)$", binding):
        return types(m.group(1))
    if m := re.match(r"&(hml|hmr|hsl|hsr) \w+ (\S+)$", binding):
        return types(m.group(2))
    if (m := re.match(r"&(\w+) (\S+)$", binding)) and m.group(1) in MACROS:
        return dead_then(MACROS[m.group(1)], m.group(2))
    return None


def main() -> None:
    keymap = read(KEYMAP)
    layers = re.findall(r"\w+_layer \{\n(?:.*?\n)*?\s*bindings = <\n(.*?)\n\s*>;", keymap)
    drawn: dict[str, list[Any]] = yaml.safe_load(read(DRAWING))["layers"]
    problems: list[str] = []
    checked = 0
    for label, (home, work) in MORPHS.items():
        if types(work, LATIN9) is None or types(work, LATIN9) != types(home):
            problems.append(
                f"&{label}: {home} types {types(home)!r} at home, "
                f"{work} types {types(work, LATIN9)!r} at work"
            )
    if len(layers) != len(drawn):
        problems.append(f"{len(layers)} layers in the keymap, {len(drawn)} in the drawing")
    # Not strict: a different number of layers is reported just above.
    for bindings, (name, legends) in zip(layers, drawn.items(), strict=False):
        keys = bindings.split("  ")
        if len(keys) != len(legends):
            problems.append(f"{name}: {len(keys)} bindings, {len(legends)} legends drawn")
        for pos, (binding, legend) in enumerate(zip(keys, legends, strict=False)):
            want = expected(binding)
            if want is None:
                continue
            checked += 1
            got = legend if isinstance(legend, str) else legend.get("t", "")
            # Letters are drawn as capitals on purpose.
            if str(got).lower() != want.lower():
                problems.append(f"{name} {pos}: {binding} types {want!r}, drawn {got!r}")
        if name != "Base" and not any(
            isinstance(k, dict) and k.get("type") == "held" for k in legends
        ):
            problems.append(f"{name}: no thumb marked as opening the layer")
    for p in problems:
        logger.error(p)
    logger.info(
        "%d legends checked against xkb fr(basic), %d profile-morph key(s) against "
        "fr(latin9), %d layers: %d problem(s)",
        checked,
        len(MORPHS),
        len(drawn),
        len(problems),
    )
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    logging.basicConfig(format="%(message)s", level=logging.INFO)
    main()
