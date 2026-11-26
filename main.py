#!/usr/bin/env python3
"""news-image-20261126: write the 26 Nov 2026 world-news front page to /output/entry.png.

The entry is one image, asset.jpg (a 1024x1024 JPEG front page, "THE WORLD
TODAY - Thursday 26 November 2026"). This program validates it and copies it
byte-for-byte to /output/entry.png. Standard library only, no network.
Running it twice produces byte-identical output.
"""
import hashlib
import os
import struct
import sys

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "asset.jpg")
DST = "/output/entry.png"
MAX_BYTES = 1048576
MAX_SIDE = 1024


def jpeg_size(data):
    """Return (width, height) from the first SOF segment of a JPEG."""
    i = 2  # skip the SOI marker
    while i < len(data) - 1:
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        # Any SOF marker carries the dimensions: baseline, extended
        # sequential/progressive, and lossless variants alike.
        if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
                      0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            height, width = struct.unpack(">HH", data[i + 5:i + 9])
            return width, height
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            i += 2  # standalone marker, no length field
            continue
        size = struct.unpack(">H", data[i + 2:i + 4])[0]
        i += 2 + size
    raise ValueError("no SOF marker found in JPEG")


def main():
    with open(SRC, "rb") as f:
        data = f.read()
    if data[:2] != b"\xff\xd8" or data[-2:] != b"\xff\xd9":
        sys.exit("asset.jpg is not a complete JPEG")
    width, height = jpeg_size(data)
    if width > MAX_SIDE or height > MAX_SIDE:
        sys.exit("image too large: %dx%d" % (width, height))
    if len(data) > MAX_BYTES:
        sys.exit("image over 1 MiB")
    os.makedirs(os.path.dirname(DST), exist_ok=True)
    with open(DST, "wb") as f:
        f.write(data)
    os.chmod(DST, 0o644)
    with open(DST, "rb") as f:
        out = f.read()
    if out != data:
        sys.exit("output differs from source")
    digest = hashlib.sha256(out).hexdigest()
    print("wrote %s: %d bytes, %dx%d, sha256 %s" % (DST, len(out), width, height, digest))


if __name__ == "__main__":
    main()
