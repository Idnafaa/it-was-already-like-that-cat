#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Deliver the alibi.

The joke needs no explanation once seen: a grey cat perched on
the kitchen table, paw still in the air, eyes wide with practiced
innocence, red mug already on its side and coffee spreading
across the boards. This little program is only the courier. It
locates the bundled square artwork, refuses anything that would
break the one-mebibyte ceiling, and places a copy where the
judging harness expects to collect it.
"""

from __future__ import annotations

import os
from pathlib import Path

CEILING = 1024 * 1024
ARTWORK_NAME = "picture.png"
DELIVERED_NAME = "entry.png"


def artwork_path() -> Path:
    """Search next to this file before falling back to the cwd."""
    search_roots = [Path(__file__).resolve().parent, Path.cwd()]
    for root in search_roots:
        guess = root / ARTWORK_NAME
        if guess.is_file():
            return guess
    raise SystemExit(f"cannot find {ARTWORK_NAME} beside main.py")


def collection_folder() -> Path:
    """Honour harness hints, then /output, then a local folder."""
    for variable in ("MAKEFUN_OUTPUT_DIR", "OUTPUT_DIR"):
        hinted = os.environ.get(variable)
        if hinted:
            folder = Path(hinted)
            folder.mkdir(parents=True, exist_ok=True)
            return folder
    for fallback in (Path("/output"), Path.cwd() / "output"):
        try:
            fallback.mkdir(parents=True, exist_ok=True)
        except OSError:
            continue
        return fallback
    raise SystemExit("no writable output folder available")


def check_png_header(blob: bytes) -> None:
    """A tiny sanity pass: signature plus a square IHDR."""
    if blob[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("bundled artwork is not a PNG")
    width = int.from_bytes(blob[16:20], "big")
    height = int.from_bytes(blob[20:24], "big")
    if width != height:
        raise SystemExit(f"artwork must be square, got {width}x{height}")


def run() -> int:
    source = artwork_path()
    payload = source.read_bytes()
    if len(payload) > CEILING:
        raise SystemExit(
            f"artwork is {len(payload)} bytes, ceiling is {CEILING}"
        )
    check_png_header(payload)
    destination = collection_folder() / DELIVERED_NAME
    destination.write_bytes(payload)
    print(f"alibi delivered to {destination} ({len(payload)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
