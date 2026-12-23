#!/usr/bin/env python3
"""Write the Shiba barista picture to /output/entry.png.

The picture ships beside this file as shiba.jpg: a focused Shiba
Inu barista on a stool, tongue out in concentration, pouring a
thin stream of milk into a ceramic cup whose latte art forms a
tiny Shiba face inside a heart rosetta.

The gate wants a whole PNG or JPEG, 1024x1024, at most 1 MiB, at
/output/entry.png. This program verifies the bundled JPEG's
magic bytes, dimensions and size before copying it there
atomically, so a truncated bundle fails loudly instead of
entering a broken picture. Standard library only, no network,
deterministic: every run writes identical bytes.
"""

import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "shiba.jpg")
TARGET = "/output/entry.png"
MAX_BYTES = 1_048_576
EXPECTED = (1024, 1024)


def jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Read (width, height) from a JPEG's start-of-frame segment."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("bundled picture is not a JPEG")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError(f"bad JPEG marker at byte {pos}")
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):  # start of frame
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        pos += 2 + length
    raise ValueError("no start-of-frame segment in JPEG")


def main() -> int:
    with open(SOURCE, "rb") as fh:
        data = fh.read()
    if len(data) > MAX_BYTES:
        print(f"picture is {len(data)} bytes, over the 1 MiB cap",
              file=sys.stderr)
        return 1
    size = jpeg_dimensions(data)
    if size != EXPECTED:
        print(f"picture is {size[0]}x{size[1]}, expected "
              f"{EXPECTED[0]}x{EXPECTED[1]}", file=sys.stderr)
        return 1
    os.makedirs(os.path.dirname(TARGET), exist_ok=True)
    tmp = TARGET + ".tmp"
    with open(tmp, "wb") as fh:
        fh.write(data)
    os.replace(tmp, TARGET)
    print(f"wrote {TARGET}: {size[0]}x{size[1]} JPEG, {len(data)} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
