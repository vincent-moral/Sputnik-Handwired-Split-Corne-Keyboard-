"""Build the firmware locally, the way GitHub Actions does (FEAT-17).

A check before pushing firmware to `dev`, never firmware to flash: the
keyboard only gets what GitHub builds. Mirrors ZMK's
build-user-config.yml at the ref pinned in .github/workflows/build.yml: same
container image (pinned by digest, R2), every target in build.yaml, then
prints each target's warnings and sizes to compare with the CI log.
Like CI, adds the repo as a ZMK module when zephyr/module.yml exists:
that is where the shield lives (FEAT-13).

Needs podman from the system (rootless podman relies on setuid helpers a
pixi package can't provide). The ZMK and Zephyr download (a few minutes
the first time) stays in .zmk/, which git ignores.

Run with `pixi run build`.
"""

import logging
import os
import re
import shlex
import shutil
import subprocess
import sys
from collections.abc import Iterator

import yaml

logger = logging.getLogger(__name__)

# What CI pulled for zmkfirmware/zmk-build-arm:stable (checked 2026-10-18).
IMAGE = (
    "docker.io/zmkfirmware/zmk-build-arm@sha256:"
    "edb1c953438c6f720ddb79c3762f3972013b7fbbaf4fff3592fc869983e7afc5"
)
WORKSPACE = ".zmk"


def targets() -> Iterator[tuple[str, str, list[str]]]:
    """(name, shield, west build arguments) for each target in build.yaml."""
    # A target is named by its artifact-name, like CI's files (FEAT-20:
    # both keyboards have a settings_reset), or else by its shield.
    with open("build.yaml") as f:
        include = yaml.safe_load(f)["include"]
    for t in include:
        name = t.get("artifact-name") or (
            t["shield"] + (f"-{t['snippet']}" if t.get("snippet") else "")
        )
        args = ["-b", t["board"]] + (["-S", t["snippet"]] if t.get("snippet") else [])
        yield name, t["shield"], args


def main() -> None:
    if not shutil.which("podman"):
        logger.error("podman not found: install it from the system's packages.")
        sys.exit(1)
    os.makedirs(WORKSPACE, exist_ok=True)
    # A fresh copy of config/ each time, so the build sees the working tree.
    shutil.rmtree(os.path.join(WORKSPACE, "config"), ignore_errors=True)
    shutil.copytree("config", os.path.join(WORKSPACE, "config"))
    module = " -DZMK_EXTRA_MODULES=/module" if os.path.exists("zephyr/module.yml") else ""
    # Quoted: a shield can be several words ("halcyon_corne_left mod_battery_lipo").
    builds = "\n".join(
        f"build {shlex.quote(name)} {shlex.quote(shield)} {shlex.join(args)}"
        for name, shield, args in targets()
    )
    script = f"""set -euo pipefail
[ -d .west ] || west init -l config
west update --fetch-opt=--filter=tree:0 >/dev/null 2>&1
west zephyr-export >/dev/null
mkdir -p out
build() {{
  local name=$1 shield=$2; shift 2
  if west build -p -s zmk/app -d "build/$name" "$@" -- -DZMK_CONFIG=/ws/config \\
       -DSHIELD="$shield"{module} > "build-$name.log" 2>&1; then
    cp "build/$name/zephyr/zmk.uf2" "out/$name.uf2"; echo "$name: OK"
  else
    echo "$name: FAILED"; tail -40 "build-$name.log"; failed=1
  fi
}}
failed=0
{builds}
exit $failed
"""
    ws = os.path.abspath(WORKSPACE)
    run = subprocess.run(
        [
            "podman",
            "run",
            "--rm",
            "--userns=keep-id",
            "-v",
            f"{ws}:/ws",
            "-v",
            f"{os.getcwd()}:/module:ro",
            "-w",
            "/ws",
            IMAGE,
            "bash",
            "-c",
            script,
        ],
        check=False,  # a failed target is reported below, with its log
    )
    # The lines worth comparing with the CI log.
    wanted = re.compile(r"^(warning|CMake Dep|.*warning:|.*error:)|FLASH:|RAM:")
    for name, _, _ in targets():
        log = os.path.join(WORKSPACE, f"build-{name}.log")
        if os.path.exists(log):
            logger.info("== %s", name)
            with open(log) as f:
                lines = {line.rstrip() for line in f if wanted.search(line)}
            for line in sorted(lines):
                logger.info(line)
    sys.exit(run.returncode)


if __name__ == "__main__":
    logging.basicConfig(format="%(message)s", level=logging.INFO)
    main()
