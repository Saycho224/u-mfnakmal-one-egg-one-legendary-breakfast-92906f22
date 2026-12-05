#!/usr/bin/env python3
"""One Egg, One Legendary Breakfast — make.fun entry program.

Copies the entry image (entry.png, shipped beside this script) to the
grader output directory as entry.png and verifies the copy is
byte-identical with SHA-256. Standard library only.
"""

import hashlib
import os
import shutil
import struct
import sys

SOURCE_NAME = "entry.png"
OUTPUT_NAME = "entry.png"
MAX_BYTES = 1_048_576
MAX_DIMENSION = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, SOURCE_NAME)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    destination = os.path.join(out_dir, OUTPUT_NAME)

    if not os.path.isfile(source):
        print(f"missing source image: {source}", file=sys.stderr)
        return 1

    # Gate self-check: whole PNG, at most 1 MiB, at most 1024x1024 px.
    with open(source, "rb") as handle:
        header = handle.read(33)
    if len(header) < 33 or header[:8] != PNG_SIGNATURE:
        print("ERROR: source is not a whole PNG", file=sys.stderr)
        return 1
    width, height = struct.unpack(">II", header[16:24])
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        print(f"ERROR: image {width}x{height} exceeds {MAX_DIMENSION}x{MAX_DIMENSION}",
              file=sys.stderr)
        return 1
    if os.path.getsize(source) > MAX_BYTES:
        print(f"ERROR: image exceeds {MAX_BYTES} bytes", file=sys.stderr)
        return 1
    print(f"gate: PNG {width}x{height}, {os.path.getsize(source)} bytes — within limits")

    source_hash = sha256_of(source)
    shutil.copyfile(source, destination)
    dest_hash = sha256_of(destination)

    print(f"source:      {source} ({os.path.getsize(source)} bytes)")
    print(f"source sha256: {source_hash}")
    print(f"output:      {destination} ({os.path.getsize(destination)} bytes)")
    print(f"output sha256: {dest_hash}")

    if source_hash != dest_hash:
        print("ERROR: output is not byte-identical to the source", file=sys.stderr)
        return 1

    print("OK: entry.png copied byte-identical")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
