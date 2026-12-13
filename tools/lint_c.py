"""Lint the C in src/ (BUG-8): clang-format, then clang-tidy.

clang-format uses ZMK's own .clang-format, from the pinned checkout in
.zmk/zmk. clang-tidy uses .clang-tidy and the real compile flags: those
of the last `pixi run build`, for every target that compiles the file
(the central halves of both keyboards). The flags are gcc's for the
Zephyr SDK inside the build container, so this translates them for
clang, maps the container's paths to this machine's, and copies the
SDK's C library headers out of the build image once (into .zmk/lint/).

Every central half in build.yaml must have been built, after the last
change to what sets its flags (config/, Kconfig, ...), and must compile
every .c in src/: otherwise lint stops rather than check less.

Run with `pixi run lint-c` (or `pixi run lint`, which also checks the
Python) after `pixi run build`; `pixi run lint-c --fix` formats the
files in place first; `--format-only` runs only clang-format (the git
hook's check). Exits 1 on any finding.
"""

import glob
import json
import logging
import os
import re
import shlex
import shutil
import subprocess
import sys
from itertools import pairwise

from zmk_build import IMAGE, WORKSPACE, targets

logger = logging.getLogger(__name__)

# A compile_commands.json entry: directory, file, command.
Entry = dict[str, str]

ROOT = os.getcwd()
WS = os.path.abspath(WORKSPACE)
LINT = os.path.join(WS, "lint")
STYLE = os.path.join(WS, "zmk", ".clang-format")
# gcc options clang doesn't know, or that only matter to code generation.
DROP = (
    "-mabi",
    "-mfp16-format",
    "-mtp",
    "-specs",
    "--param=",
    "-fno-defer-pop",
    "-fno-reorder-functions",
    "-fdiagnostics-color",
    "-mfpu",
    "-mfloat-abi",
    "-ftls-model",
    "-fmacro-prefix-map",
)


# What sets the compile flags: a build older than any of these is stale.
FLAG_SOURCES = [
    "build.yaml",
    "Kconfig",
    "CMakeLists.txt",
    "zephyr/module.yml",
    "config",
    "dts",
    "boards",
]
# A container path at the start of an argument, alone or after an option.
CONTAINER_PATH = re.compile(r"^(-I|-isystem|-imacros|--sysroot=)?/(ws|module)(?=/|$)")


def read(path: str) -> str:
    with open(path) as f:
        return f.read()


def host(arg: str) -> str:
    """A container path to this machine's, only at the start of the
    argument: ZMK has its own .../app/module/... paths."""
    return CONTAINER_PATH.sub(
        lambda m: (m.group(1) or "") + (WS if m.group(2) == "ws" else ROOT), arg
    )


def newest(paths: list[str]) -> float:
    times = [
        os.path.getmtime(f)
        for p in paths
        if os.path.exists(p)
        for f in ([p] if os.path.isfile(p) else glob.glob(f"{p}/**", recursive=True))
    ]
    return max(times, default=0.0)


def sources() -> list[str]:
    return sorted(glob.glob("src/**/*.[ch]", recursive=True))


def central_entries(files: list[str]) -> dict[str, list[Entry]]:
    """target -> this repo's compile commands, for every central half in
    build.yaml; exits if one is missing, stale or lacks a .c file."""
    flags_changed = newest(FLAG_SOURCES)
    by_target: dict[str, list[Entry]] = {}
    problems: list[str] = []
    for name, _, _ in targets():
        build = os.path.join(WS, "build", name)
        config, db = (
            os.path.join(build, "zephyr", ".config"),
            os.path.join(build, "compile_commands.json"),
        )
        if not os.path.exists(config) or not os.path.exists(db):
            problems.append(f"{name}: not built")
            continue
        if "CONFIG_ZMK_SPLIT_ROLE_CENTRAL=y" not in read(config):
            continue
        if os.path.getmtime(db) < flags_changed:
            problems.append(f"{name}: built before the last change to {', '.join(FLAG_SOURCES)}")
        all_entries: list[Entry] = json.loads(read(db))
        es = [e for e in all_entries if e["file"].startswith("/module/")]
        compiled = {e["file"][len("/module/") :] for e in es}
        problems += [
            f"{name}: doesn't compile {f}" for f in files if f.endswith(".c") and f not in compiled
        ]
        by_target[name] = es
    if not by_target:
        problems.append("no central half in build.yaml")
    if problems:
        logger.error("%s\nRun `pixi run build` first.", "\n".join(problems))
        sys.exit(1)
    return by_target


def headers(sysroot: str) -> None:
    """Copy the SDK's libc headers out of the build image, once per SDK."""
    marker = os.path.join(LINT, "sdk")
    stamp = f"{IMAGE}\n{sysroot}\n"
    if os.path.exists(marker) and read(marker) == stamp:
        return
    shutil.rmtree(LINT, ignore_errors=True)
    os.makedirs(LINT)
    picolibc = os.path.join(os.path.dirname(sysroot), "picolibc", "include")
    subprocess.run(
        [
            "podman",
            "run",
            "--rm",
            "--userns=keep-id",
            "-v",
            f"{LINT}:/lint",
            IMAGE,
            "sh",
            "-c",
            f"mkdir /lint/sysroot && cp -r {sysroot}/include /lint/sysroot && "
            f"cp -r {picolibc} /lint/picolibc",
        ],
        check=True,
    )
    with open(marker, "w") as f:
        f.write(stamp)


def for_clang(command: str) -> str:
    """The gcc command, for clang on this machine."""
    args, skip = shlex.split(command), False
    out: list[str] = []
    for a in args[1:]:
        if skip:
            skip = False
        elif a in ("-o", "--param"):
            skip = True
        elif not a.startswith(DROP):
            out.append(a)
    out = [host(a) for a in out if not a.startswith("--sysroot=")]
    # A wrong mapping would only drop an include path, silently: refuse it.
    dirs = [a[2:] for a in out if a.startswith("-I")] + [
        b for a, b in pairwise(out) if a == "-isystem"
    ]
    if bad := [d for d in dirs if not os.path.isdir(d)]:
        logger.error("Include directories not found: %s", ", ".join(bad))
        sys.exit(1)
    return shlex.join(
        [
            "clang",
            "--target=arm-none-eabi",
            "-Wno-unknown-warning-option",
            "-isystem",
            os.path.join(LINT, "picolibc"),
            f"--sysroot={os.path.join(LINT, 'sysroot')}",
            *out,
        ]
    )


def main() -> None:
    files = sources()
    if not files:
        logger.error("No C files in src/.")
        sys.exit(1)
    if not os.path.exists(STYLE):
        logger.error("%s missing: run `pixi run build` first.", STYLE)
        sys.exit(1)
    if unknown := [a for a in sys.argv[1:] if a not in ("--fix", "--format-only")]:
        logger.error("Unknown argument(s): %s. Only --fix, --format-only.", " ".join(unknown))
        sys.exit(1)
    fix = "--fix" in sys.argv[1:]
    # The git hook's quick check: clang-format needs no build's flags.
    format_only = "--format-only" in sys.argv[1:]
    by_target = {} if format_only else central_entries(files)
    mode = ["-i"] if fix else ["--dry-run", "--Werror"]
    failed = subprocess.run(
        ["clang-format", f"--style=file:{STYLE}", *mode, *files],
        check=False,  # reported below; clang-tidy still runs
    ).returncode
    logger.info("clang-format: %s", "FAILED (pixi run lint-c --fix)" if failed else "OK")
    if format_only:
        sys.exit(1 if failed else 0)

    first = shlex.split(next(iter(by_target.values()))[0]["command"])
    headers(next(a.split("=", 1)[1] for a in first if a.startswith("--sysroot=")))
    for target, es in sorted(by_target.items()):
        db = os.path.join(LINT, "db", target)
        os.makedirs(db, exist_ok=True)
        with open(os.path.join(db, "compile_commands.json"), "w") as f:
            json.dump(
                [
                    {
                        "directory": host(e["directory"]),
                        "file": host(e["file"]),
                        "command": for_clang(e["command"]),
                    }
                    for e in es
                ],
                f,
                indent=1,
            )
        for e in es:
            path = host(e["file"])
            # Findings in this repo's src/ only, wherever it is cloned: not
            # in ZMK's or Zephyr's own src/ (in .zmk/).
            run = subprocess.run(
                [
                    "clang-tidy",
                    "--quiet",
                    "-p",
                    db,
                    f"--header-filter=^{re.escape(ROOT)}/src/",
                    path,
                ],
                check=False,  # reported below, after the other files
                capture_output=True,
                text=True,
            )
            if run.returncode:
                logger.error("%s%s", run.stdout, run.stderr)
            failed |= run.returncode
            logger.info(
                "clang-tidy %s %s: %s",
                target,
                os.path.relpath(path),
                "FAILED" if run.returncode else "OK",
            )
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    logging.basicConfig(format="%(message)s", level=logging.INFO)
    main()
