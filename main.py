#!/usr/bin/env python3
"""Publish the front page for Thursday 26 November 2026.

The finished page ships next to this file as ``asset.jpg``: a
broadsheet front page for 26 November 2026. The lead is Ukraine's
strike on a major Russian air base, damaging five planes, with
Moscow's own figures putting its war dead near 500,000. Three more
stories share the page: Kim Jong Un ordering a wider deployment of
tactical nuclear weapons, a US judge blocking the birthright
citizenship order, and Pakistan's first astronaut heading for
China's space station.

This script draws nothing itself. It inspects the shipped picture
(a whole JPEG, inside the contest limits), copies its bytes to the
output directory as ``entry.png`` (the contest tells PNG from JPEG
by the first bytes, so JPEG bytes under that name are fine), leaves
the copy readable by everyone, and then re-checks the copy by size,
digest and dimensions. It touches no network, no clock and no
random source, so two runs always write the same bytes.
"""

from __future__ import annotations

import hashlib
import os
import struct
import sys
from pathlib import Path

PICTURE = "asset.jpg"
TARGET_NAME = "entry.png"
BYTE_LIMIT = 1_048_576
SIDE_LIMIT = 1_024


class BadPicture(Exception):
    """The shipped picture breaks a contest rule."""


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def frame_size(data: bytes) -> tuple[int, int]:
    """Read (width, height) from a JPEG's first frame segment.

    Segments run 0xFF, marker byte, big-endian length; the frame
    markers 0xC0-0xC3 carry height then width. Standalone markers
    (SOI, EOI, RSTn) carry no length and are skipped by two bytes.
    """
    if data[:2] != b"\xff\xd8":
        raise BadPicture("picture does not start with a JPEG SOI marker")
    offset = 2
    while offset + 4 <= len(data):
        if data[offset] != 0xFF:
            raise BadPicture("picture has a broken JPEG marker chain")
        marker = data[offset + 1]
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            offset += 2
            continue
        (seg_len,) = struct.unpack_from(">H", data, offset + 2)
        if 0xC0 <= marker <= 0xC3:
            height, width = struct.unpack_from(">HH", data, offset + 5)
            return width, height
        offset += 2 + seg_len
    raise BadPicture("picture has no JPEG frame segment")


def validate(data: bytes) -> tuple[int, int]:
    """Check the picture against every contest limit; return its size."""
    if not data:
        raise BadPicture("picture is empty")
    if len(data) > BYTE_LIMIT:
        raise BadPicture(
            f"picture is {len(data)} bytes, over the {BYTE_LIMIT} limit"
        )
    if data[:3] != b"\xff\xd8\xff":
        raise BadPicture("picture does not open with the JPEG start marker")
    if data[-2:] != b"\xff\xd9":
        raise BadPicture("picture does not end with the JPEG end marker")
    width, height = frame_size(data)
    if width <= 0 or height <= 0:
        raise BadPicture("picture reports a zero side")
    if width > SIDE_LIMIT or height > SIDE_LIMIT:
        raise BadPicture(
            f"picture is {width}x{height}, over the "
            f"{SIDE_LIMIT}x{SIDE_LIMIT} limit"
        )
    return width, height


def main() -> int:
    here = Path(__file__).resolve().parent
    picture_path = here / PICTURE
    if not picture_path.is_file():
        print(f"error: no {PICTURE} beside main.py", file=sys.stderr)
        return 1
    blob = picture_path.read_bytes()
    try:
        width, height = validate(blob)
    except BadPicture as problem:
        print(f"error: {problem}", file=sys.stderr)
        return 1
    print(f"{PICTURE} is {width}x{height} and {len(blob)} bytes, within limits")

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / TARGET_NAME
    target.write_bytes(blob)
    os.chmod(target, 0o644)

    again = target.read_bytes()
    if len(again) != len(blob) or sha256_hex(again) != sha256_hex(blob):
        print("error: output bytes differ from the picture", file=sys.stderr)
        return 1
    if frame_size(again) != (width, height):
        print("error: output dimensions differ from the picture", file=sys.stderr)
        return 1

    print(f"wrote {target} ({len(blob)} bytes, sha256 {sha256_hex(blob)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
