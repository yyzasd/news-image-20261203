#!/usr/bin/env python3
"""Sum up 3 December's world news in one image -- entry program.

Writes one 1024x1024 picture of Thursday 3 December 2026's world news
to /output/entry.png.

The picture ships in this repository as entry.png: a newspaper-style
front page drawn for this bounty. A navy header names the day --
"THURSDAY 3 DECEMBER 2026" -- and five verified stories follow, one
panel each with a simple drawn icon, a short headline and a one-line
factual summary, plus an "also today" strip. The stories, each checked
against a reputable news source on 3 December 2026:

  * USA -- the Senate unanimously passes the Epstein files bill and
    sends it to President Trump (CNN / AP, 2-3 Dec 2026);
  * China -- Kim Jong Un ends his first state visit to China, agreeing
    with Xi Jinping to tighten ties (Yonhap, 3 Dec 2026);
  * Syria -- Trump clears Syria to receive US military assistance
    (Reuters, 2 Dec 2026, reported 3 Dec);
  * India -- the Lok Sabha votes to expand parliament to 850 seats,
    a third of them reserved for women (Mathrubhumi, 2-3 Dec 2026);
  * Pacific -- Papua New Guinea's parliament rejects Bougainville's
    independence bid, 81-25 (Al Jazeera, 2-3 Dec 2026);
  * Also: Haiti reopens its main public hospital after gang closure
    (NBC, 2 Dec 2026); a storm floods California, one dead (AFP, 2 Dec).

The program copies entry.png to the required output path and verifies
the result against the bounty's gate before finishing: a whole PNG, at
most 1024 by 1024 pixels, at most 1 MiB (1,048,576 bytes). "Whole" is
checked structurally, not just by extension: the PNG magic and IHDR
chunk must be present and intact (CRC-32 verified), and the file must
end with a valid IEND chunk, so a truncated copy can never pass. Only
the standard library is used, so the program runs in the grading
sandbox with no network and no third-party packages.

The output path is $MAKEFUN_OUTPUT_DIR/entry.png when that variable is
set, otherwise /output/entry.png.
"""

import os
import shutil
import struct
import sys
import zlib

# Bounty gate limits (see RULES.txt / competition.yaml).
MAX_BYTES = 1_048_576
MAX_SIDE_PX = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"

SOURCE_NAME = "entry.png"


def output_path():
    """Where the entry image goes: $MAKEFUN_OUTPUT_DIR or /output."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return os.path.join(out_dir, "entry.png")


def png_dimensions(path):
    """Validate that ``path`` is a whole PNG and return (width, height).

    Checks, in order: the 8-byte PNG magic, a first chunk named
    IHDR whose CRC-32 matches its contents, and a final 12-byte
    IEND chunk (empty payload, CRC-32 verified), which proves the
    file was not truncated mid-stream. Dimensions come from the
    IHDR payload, never from a hard-coded value.
    """
    with open(path, "rb") as handle:
        header = handle.read(33)
        handle.seek(-12, os.SEEK_END)
        trailer = handle.read(12)
    if len(header) < 33 or header[:8] != PNG_MAGIC:
        raise ValueError("not a whole PNG file: bad magic bytes")
    if header[12:16] != b"IHDR":
        raise ValueError("not a whole PNG file: first chunk is not IHDR")
    ihdr_length = struct.unpack(">I", header[8:12])[0]
    if ihdr_length != 13:
        raise ValueError(
            f"not a whole PNG file: IHDR length is {ihdr_length}, not 13"
        )
    ihdr_crc_stored = struct.unpack(">I", header[29:33])[0]
    ihdr_crc_actual = zlib.crc32(header[12:29]) & 0xFFFFFFFF
    if ihdr_crc_stored != ihdr_crc_actual:
        raise ValueError(
            "not a whole PNG file: IHDR CRC mismatch "
            f"(stored {ihdr_crc_stored:#010x}, computed {ihdr_crc_actual:#010x})"
        )
    width, height = struct.unpack(">II", header[16:24])
    if len(trailer) < 12 or struct.unpack(">I", trailer[:4])[0] != 0:
        raise ValueError("not a whole PNG file: no empty IEND chunk at the end")
    if trailer[4:8] != b"IEND":
        raise ValueError("not a whole PNG file: last chunk is not IEND")
    iend_crc_stored = struct.unpack(">I", trailer[8:12])[0]
    iend_crc_actual = zlib.crc32(b"IEND") & 0xFFFFFFFF
    if iend_crc_stored != iend_crc_actual:
        raise ValueError("not a whole PNG file: IEND CRC mismatch")
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, SOURCE_NAME)
    target = output_path()

    if not os.path.isfile(source):
        print(f"error: {SOURCE_NAME} is missing from the repository",
              file=sys.stderr)
        return 1

    size = os.path.getsize(source)
    if size > MAX_BYTES:
        print(f"error: {SOURCE_NAME} is {size} bytes, over the 1 MiB gate",
              file=sys.stderr)
        return 1

    width, height = png_dimensions(source)
    if width > MAX_SIDE_PX or height > MAX_SIDE_PX:
        print(f"error: {SOURCE_NAME} is {width}x{height}, over the "
              f"{MAX_SIDE_PX}x{MAX_SIDE_PX} gate", file=sys.stderr)
        return 1

    out_dir = os.path.dirname(target)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(source, target)

    # Verify what actually landed at the output path: same bytes,
    # same dimensions, and a structurally whole PNG (IHDR CRC and
    # IEND trailer re-checked, so a truncated copy fails here).
    out_size = os.path.getsize(target)
    out_width, out_height = png_dimensions(target)
    assert out_size == size
    assert (out_width, out_height) == (width, height)

    print(f"wrote {target}: whole PNG {out_width}x{out_height}, "
          f"{out_size} bytes (gate: <=1024x1024, <=1048576 bytes)")
    print("Thursday 3 December 2026: the world's news in one picture")
    return 0


if __name__ == "__main__":
    sys.exit(main())
