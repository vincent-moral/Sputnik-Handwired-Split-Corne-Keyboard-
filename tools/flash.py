"""Flash the keyboard from a GitHub Actions build (`pixi run flash`).

The keyboard only gets firmware GitHub built (DEVELOPER-GUIDE §1): this
downloads the `firmware` artifact of the latest successful build on
`main` (or of `--run ID`) into .zmk/firmware/<run>/, then waits for a
half in bootloader mode (double-tap its reset button) and copies its
file there. The drive's INFO_UF2.TXT says which board it is.

    pixi run flash              both halves, guided; a half whose file is
                                the one it last got is skipped
    pixi run flash --all        both halves, guided, none skipped
    pixi run flash left|right   one half
    pixi run flash reset        settings_reset on one half (clears
                                pairings; asks first)
    ... --run ID                another green build of main
    ... --halcyon               the Halcyon Corne instead of the Sputnik

Which half is plugged in can't be read from the drive: the guided flow
asks for the left half, then the right. A keymap change only changes
the left half's file (the right half runs no keymap), so the right
half is usually skipped. What each half last got is recorded on this
machine (.zmk/flashed.json): a flash from elsewhere isn't in it, and
`--all` is then the safe choice.

It fails loudly (FLASH FAILED, exit 1) rather than guess: no drive
within a minute or several, the other keyboard's drive, an unknown
board, a build not from main or not green, a file missing from the
artifact, a copy that fails while the drive is still there, or a half
that doesn't reboot.
"""

import hashlib
import json
import logging
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime
from typing import Any, NoReturn
from zoneinfo import ZoneInfo

from zmk_build import WORKSPACE

logger = logging.getLogger(__name__)

WORKFLOW = "build.yml"
USAGE = "Usage: pixi run flash [--all | left | right | reset] [--run ID] [--halcyon]"
UF2_MAGIC = b"UF2\n"
WAIT_FOR_DRIVE_S = 60
REBOOT_TIMEOUT_S = 15
RECORD = os.path.join(WORKSPACE, "flashed.json")
# gh's JSON for a run, and the record: board -> half -> {run, sha256, flashed}.
Run = dict[str, Any]
Record = dict[str, dict[str, dict[str, Any]]]
PARIS = ZoneInfo("Europe/Paris")
# Board-ID in INFO_UF2.TXT -> keyboard, and each half's file in the
# artifact (README "Building and flashing" lists the same files).
KEYBOARDS = {
    "nicenano": (
        "Sputnik",
        {
            "left": "corne_hw_left-nice_nano__zmk-zmk.uf2",
            "right": "corne_hw_right-nice_nano__zmk-zmk.uf2",
            "reset": "settings_reset-nice_nano__zmk-zmk.uf2",
        },
    ),
    "halcyon": (
        "Halcyon Corne",
        {
            "left": "halcyon_corne_left.uf2",
            "right": "halcyon_corne_right.uf2",
            "reset": "halcyon_settings_reset.uf2",
        },
    ),
}
KEY_CHECK = "the Sputnik Key Check page (tools/key-check.html)"


def die(message: str) -> NoReturn:
    logger.error("FLASH FAILED: %s", message)
    sys.exit(1)


def gh(*args: str) -> str:
    r = subprocess.run(["gh", *args], check=False, capture_output=True, text=True)
    if r.returncode:
        die(f"gh {' '.join(args)}:\n{r.stderr.strip()}")
    return r.stdout


def parse(argv: list[str]) -> tuple[str, str | None, str]:
    """(mode, run id or None, board key)."""
    args, run_id, board = list(argv), None, "nicenano"
    if "--halcyon" in args:
        args.remove("--halcyon")
        board = "halcyon"
    if "--run" in args:
        i = args.index("--run")
        if i + 1 >= len(args) or not args[i + 1].isdigit():
            die(USAGE)
        run_id = args.pop(i + 1)
        args.pop(i)
    if args == []:
        return "guided", run_id, board
    if args == ["--all"]:
        return "all", run_id, board
    if len(args) == 1 and args[0] in ("left", "right", "reset"):
        return args[0], run_id, board
    die(USAGE)


FIELDS = "databaseId,headSha,headBranch,conclusion,createdAt,displayTitle,workflowName"


def pick_run(run_id: str | None) -> Run:
    """The run to flash: the latest green firmware build on main, or the one named."""
    if run_id is None:
        runs = json.loads(
            gh(
                "run",
                "list",
                "--workflow",
                WORKFLOW,
                "--branch",
                "main",
                "--status",
                "success",
                "--limit",
                "1",
                "--json",
                FIELDS,
            )
        )
        if not runs:
            die("no successful firmware build on main.")
        run: Run = runs[0]
    else:
        run = json.loads(gh("run", "view", run_id, "--json", FIELDS))
    # Checked for a named run, and again for the listed one: never trust a filter.
    if run["workflowName"] != "Build ZMK Firmware":
        die(f"run {run['databaseId']} is a {run['workflowName']!r} run, not a firmware build.")
    if run["headBranch"] != "main":
        die(f"run {run['databaseId']} built {run['headBranch']!r}: only main's builds are flashed.")
    if run["conclusion"] != "success":
        die(f"run {run['databaseId']} is {run['conclusion'] or 'not finished'}.")
    return run


def download(run_id: int, files: dict[str, str]) -> str:
    """The artifact's folder; downloaded whole into a temporary folder
    first, so an interrupted download never looks complete."""
    folder = os.path.join(WORKSPACE, "firmware", str(run_id))
    if not os.path.isdir(folder):
        partial = folder + ".partial"
        shutil.rmtree(partial, ignore_errors=True)
        os.makedirs(partial)
        gh("run", "download", str(run_id), "-n", "firmware", "-D", partial)
        os.rename(partial, folder)
    for name in files.values():
        path = os.path.join(folder, name)
        if not os.path.isfile(path):
            die(f"{name} is not in run {run_id}'s artifact ({folder}).")
        with open(path, "rb") as f:
            if f.read(4) != UF2_MAGIC:
                die(f"{path} is not a UF2 file.")
    return folder


def sha256(path: str) -> str:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load_record() -> Record:
    if not os.path.exists(RECORD):
        return {}
    try:
        with open(RECORD) as f:
            record: Record = json.load(f)
            return record
    except ValueError as e:
        die(f"{RECORD} is corrupt ({e}): delete it, then flash with --all.")


def write_record(record: Record) -> None:
    os.makedirs(os.path.dirname(RECORD), exist_ok=True)
    with open(RECORD + ".tmp", "w") as f:
        json.dump(record, f, indent=1)
    os.replace(RECORD + ".tmp", RECORD)


def record_flash(board: str, half: str, run_id: int, digest: str) -> None:
    record = load_record()
    record.setdefault(board, {})[half] = {
        "run": run_id,
        "sha256": digest,
        "flashed": datetime.now(PARIS).strftime("%Y-%m-%d %H:%M"),
    }
    write_record(record)


def uf2_drives() -> tuple[list[tuple[str, str, str]], list[str]]:
    """[(device, mount point, INFO_UF2.TXT text)] for the UF2 drives
    plugged in, mounting them if needed; and the USB block devices that
    wouldn't mount, for the error message."""
    lsblk = subprocess.run(
        ["lsblk", "-J", "-p", "-o", "NAME,TRAN,MOUNTPOINT"],
        check=False,
        capture_output=True,
        text=True,
    )
    if lsblk.returncode:
        die(f"lsblk failed: {lsblk.stderr.strip()}")
    out = lsblk.stdout
    found: list[dict[str, Any]] = []

    def walk(devices: list[dict[str, Any]], tran: str | None = None) -> None:
        for d in devices:
            t = d.get("tran") or tran
            if t == "usb" and not d.get("children"):
                found.append(d)
            walk(d.get("children", []), t)

    walk(json.loads(out)["blockdevices"])
    drives: list[tuple[str, str, str]] = []
    unmountable: list[str] = []
    for d in found:
        mount = d.get("mountpoint")
        if not mount:
            r = subprocess.run(
                ["udisksctl", "mount", "-b", d["name"]],
                check=False,  # an empty card reader doesn't mount: reported on timeout
                capture_output=True,
                text=True,
            )
            if r.returncode:
                unmountable.append(f"  {d['name']}: {r.stderr.strip()}")
                continue
            mount = r.stdout.strip().rsplit(" at ", 1)[-1].rstrip(".")
        info = os.path.join(mount, "INFO_UF2.TXT")
        if os.path.exists(info):
            with open(info, errors="replace") as f:
                drives.append((d["name"], mount, f.read()))
    return drives, unmountable


def wait_for_drive(board: str, which: str) -> tuple[str, str]:
    """(device, mount point) of the drive of the half named `which`, once
    it appears and is the expected keyboard's."""
    keyboard = KEYBOARDS[board][0]
    logger.info(
        "Double-tap reset on the %s's %s (waiting up to %d s)...", keyboard, which, WAIT_FOR_DRIVE_S
    )
    deadline = time.monotonic() + WAIT_FOR_DRIVE_S
    while True:
        drives, unmountable = uf2_drives()
        if len(drives) > 1:
            die(
                "several UF2 drives: "
                + ", ".join(m for _, m, _ in drives)
                + ". Plug in only the half to flash."
            )
        if drives:
            device, mount, text = drives[0]
            seen = next((k for k in KEYBOARDS if k in text.lower()), None)
            if seen is None:
                die(
                    f"unknown board at {mount}: add its Board-ID to KEYBOARDS in "
                    f"tools/flash.py.\n{text}"
                )
            if seen != board:
                other = "with --halcyon" if seen == "halcyon" else "without --halcyon"
                die(
                    f"this is the {KEYBOARDS[seen][0]}'s drive, not the {keyboard}'s: "
                    f"run it {other}."
                )
            return device, mount
        if time.monotonic() > deadline:
            die(
                f"no half in bootloader mode within {WAIT_FOR_DRIVE_S} s."
                + (
                    "\nUSB drives that didn't mount (an empty card reader is normal):\n"
                    + "\n".join(unmountable)
                    if unmountable
                    else ""
                )
            )
        time.sleep(0.5)


def copy(uf2: str, device: str, mount: str) -> None:
    """Copy, then wait for the half to reboot (its drive goes away). An
    error while the drive is still there is a real failure.

    The bootloader reboots as soon as it has the firmware's last block,
    without waiting for the kernel's FAT updates (the file's directory
    entry, the FAT table), so the copy usually ends in an I/O error from
    fsync or close once the drive is gone. Seen on the Sputnik's left
    half (2026-12-13): only FAT sectors were lost, and the half came
    back as ZMK a second later. An error with the drive gone is
    therefore a reboot; the key check confirms the new firmware.
    """
    logger.info("  %s -> %s", os.path.basename(uf2), mount)
    target = os.path.join(mount, os.path.basename(uf2))
    try:
        with open(uf2, "rb") as src, open(target, "wb") as dst:
            dst.write(src.read())
            dst.flush()
            os.fsync(dst.fileno())
    except OSError as e:
        time.sleep(1)  # let udev remove the device node
        if os.path.exists(device):
            die(
                f"copy to {mount} failed while the drive is still there ({e}). Double-tap "
                "reset and flash again: the bootloader survives a half-written firmware."
            )
        # The half rebooted before the kernel finished its FAT updates.
    deadline = time.monotonic() + REBOOT_TIMEOUT_S
    while os.path.exists(device):
        if time.monotonic() > deadline:
            die(
                f"the half didn't reboot within {REBOOT_TIMEOUT_S} s: its drive {device} is "
                "still there, so the firmware was probably not taken. Look at the drive."
            )
        time.sleep(0.5)


def halcyon_reminder(board: str) -> None:
    if board == "halcyon":
        logger.info(
            "  Halcyon: press reset once more now (bootloader bug that drains the battery)."
        )


def confirm(question: str) -> None:
    if not sys.stdin.isatty():
        die(f"{question} needs an answer: run it in a terminal.")
    if input(f"{question} [y/N] ").strip().lower() != "y":
        die("cancelled.")


def plan(mode: str, board: str, files: dict[str, str], folder: str) -> list[str]:
    """The halves to flash, saying why for each."""
    if mode in ("left", "right"):
        return [mode]
    halves: list[str] = []
    record = load_record().get(board, {})
    for half in ("left", "right"):
        last = record.get(half)
        if (
            mode == "guided"
            and last
            and last["sha256"] == sha256(os.path.join(folder, files[half]))
        ):
            logger.info(
                "  %s: same file as run %s (flashed %s from this machine): skipped",
                half,
                last["run"],
                last["flashed"],
            )
            continue
        why = (
            "--all"
            if mode == "all"
            else "no record of its last flash here"
            if not last
            else "new file"
        )
        logger.info("  %s: %s: to flash", half, why)
        halves.append(half)
    return halves


def main() -> None:
    mode, run_id, board = parse(sys.argv[1:])
    keyboard, files = KEYBOARDS[board]
    run = pick_run(run_id)
    folder = download(run["databaseId"], files)
    when = datetime.fromisoformat(run["createdAt"].replace("Z", "+00:00")).astimezone(PARIS)
    logger.info(
        "%s, run %s (main %s, %s Paris): %s",
        keyboard,
        run["databaseId"],
        run["headSha"][:7],
        f"{when:%Y-%m-%d %H:%M}",
        run["displayTitle"],
    )
    halcyon = " --halcyon" if board == "halcyon" else ""

    if mode == "reset":
        confirm(
            f"settings_reset clears every pairing of the {keyboard} half you plug in. Continue?"
        )
        device, mount = wait_for_drive(board, "half to reset")
        copy(os.path.join(folder, files["reset"]), device, mount)
        halcyon_reminder(board)
        # Which half got it can't be known: forget both, so the next
        # flash gives both their firmware again.
        record = load_record()
        record.pop(board, None)
        write_record(record)
        logger.info(
            "Done: that half is reset. Reset the other half too, then "
            "`pixi run flash --all%s` and pair each computer again "
            "(the work PC on profile 1).",
            halcyon,
        )
        return

    halves = plan(mode, board, files, folder)
    if not halves:
        logger.info("Nothing to flash: both halves already have this build's files.")
        return
    for half in halves:
        device, mount = wait_for_drive(board, f"{half.upper()} half")
        uf2 = os.path.join(folder, files[half])
        copy(uf2, device, mount)
        record_flash(board, half, run["databaseId"], sha256(uf2))
        logger.info("  %s half rebooted.", half)
        halcyon_reminder(board)
    logger.info("Done. Next: check the changed keys with %s.", KEY_CHECK)


if __name__ == "__main__":
    logging.basicConfig(format="%(message)s", level=logging.INFO)
    main()
