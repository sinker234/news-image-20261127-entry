#!/usr/bin/env python3
"""Copy the pre-rendered entry.png to the output dir and validate it.

STDLIB ONLY: the grader is stock python:3.13-slim (no Pillow, no fonts,
no network). The image is rendered locally by draw.py and committed;
this script only copies it and checks it is a valid 1024x1024 PNG.

Usage: python3 main.py [output_dir]   (default: ./output)
"""
import hashlib
import os
import shutil
import struct
import sys

EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024


def png_dimensions(path):
    """Read width/height from a PNG IHDR chunk using only the stdlib."""
    with open(path, "rb") as f:
        header = f.read(33)
    if len(header) < 33 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file: %s" % path)
    if header[12:16] != b"IHDR":
        raise ValueError("missing IHDR chunk: %s" % path)
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main(argv):
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.isfile(src):
        raise SystemExit("missing committed image: %s" % src)
    outdir = argv[1] if len(argv) > 1 else os.environ.get("OUTPUT_DIR", "output")
    os.makedirs(outdir, exist_ok=True)
    dst = os.path.join(outdir, "entry.png")
    shutil.copyfile(src, dst)

    width, height = png_dimensions(dst)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise SystemExit(
            "bad dimensions: %dx%d, expected %dx%d"
            % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT)
        )
    size = os.path.getsize(dst)
    if size <= 0:
        raise SystemExit("empty output file: %s" % dst)
    print("ok: %s (%dx%d, %d bytes, sha256 %s)"
          % (dst, width, height, size, sha256_file(dst)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
