#!/usr/bin/env python3
# Distributed under the terms of the GNU General Public License v2
#
# Python equivalent of the single-symlink selector module.
# Edit only the CONFIG block below.

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

###### CONFIG - the only part you normally edit ######################
# Paths as seen INSIDE the root (no EROOT prefix); EROOT is added on use,
# so this also works with ROOT=/mnt/gentoo and in chroots.
LINK_PATH = "/usr/bin/example"           # the symlink we manage
CAND_DIR = "/usr/lib/example/candidates"  # directory holding candidates
CAND_GLOB = "*"                          # which entries count as candidates
######################################################################


def get_eroot() -> str:
    """Match Gentoo/eselect EROOT handling from EROOT or ROOT."""
    eroot = os.environ.get("EROOT")
    if eroot is None:
        eroot = os.environ.get("ROOT", "/")
    return eroot.rstrip("/")


def resolved_link_path(eroot: str) -> Path:
    return Path(f"{eroot}{LINK_PATH}")


def resolved_cand_dir(eroot: str) -> Path:
    return Path(f"{eroot}{CAND_DIR}")


def die(message: str, code: int = 1) -> None:
    print(f"Error: {message}", file=sys.stderr)
    sys.exit(code)


def find_targets(eroot: str) -> list[str]:
    """Candidate names, sorted."""
    cand_dir = resolved_cand_dir(eroot)
    if not cand_dir.exists():
        return []
    targets = [
        entry.name
        for entry in cand_dir.glob(CAND_GLOB)
        if entry.exists()
    ]
    return sorted(targets)


def current_target(eroot: str) -> str | None:
    """Name of the currently selected candidate, or None if unset/dangling."""
    link = resolved_link_path(eroot)
    if not link.is_symlink():
        return None
    raw_target = os.readlink(link)
    name = os.path.basename(raw_target)
    if not name:
        return None
    if not (resolved_cand_dir(eroot) / name).exists():
        return None
    return name


def set_symlink(eroot: str, target: str) -> None:
    """Atomic replace: build link under a temp name, then rename over the old one."""
    cand_file = resolved_cand_dir(eroot) / target
    if not cand_file.exists():
        die(f"No such candidate: {target}")

    link = resolved_link_path(eroot)
    try:
        link.parent.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        die(f"Cannot create {link.parent}: {exc}")

    tmp_link = Path(f"{link}.new.{os.getpid()}")
    link_target = f"{CAND_DIR}/{target}"
    try:
        os.symlink(link_target, tmp_link)
    except OSError as exc:
        die(f"Cannot create temporary link: {exc}")

    try:
        os.replace(tmp_link, link)
    except OSError as exc:
        tmp_link.unlink(missing_ok=True)
        die(f"Cannot replace {link}: {exc}")


def cmd_list(eroot: str) -> int:
    targets = find_targets(eroot)
    cur = current_target(eroot)
    print(f"Available candidates for {LINK_PATH}:")
    if not targets:
        print("  (none found)")
        return 0
    for idx, name in enumerate(targets, start=1):
        marker = " *" if name == cur else ""
        print(f"  [{idx}] {name}{marker}")
    return 0


def cmd_show(eroot: str) -> int:
    cur = current_target(eroot)
    if cur is None:
        print("(unset)")
        return 1
    print(cur)
    return 0


def cmd_set(eroot: str, raw_selector: str) -> int:
    targets = find_targets(eroot)
    target = raw_selector
    if raw_selector.isdigit():
        index = int(raw_selector)
        if not (1 <= index <= len(targets)):
            die(f"Number out of range: {raw_selector}")
        target = targets[index - 1]
    set_symlink(eroot, target)
    return 0


def cmd_update(eroot: str) -> int:
    if current_target(eroot) is not None:
        return 0
    targets = find_targets(eroot)
    if not targets:
        die("No candidates available")
    set_symlink(eroot, targets[0])
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=f"Manage the {LINK_PATH} symlink"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser(
        "list",
        help=f"List available candidates for {LINK_PATH}",
    )
    subparsers.add_parser(
        "show",
        help="Show the current selection",
    )

    set_parser = subparsers.add_parser(
        "set",
        help=f"Select the candidate {LINK_PATH} points to",
    )
    set_parser.add_argument(
        "target",
        help="Target name or number (from 'list' action)",
    )

    subparsers.add_parser(
        "update",
        help="Select the first candidate if nothing valid is selected",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    eroot = get_eroot()

    if args.command == "list":
        return cmd_list(eroot)
    if args.command == "show":
        return cmd_show(eroot)
    if args.command == "set":
        return cmd_set(eroot, args.target)
    if args.command == "update":
        return cmd_update(eroot)
    return 1


if __name__ == "__main__":
    sys.exit(main())
