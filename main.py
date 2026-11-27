#!/usr/bin/env python3
"""Grader entry point (stdlib only — the scoring container is stock
python:3.13-slim with no third-party packages).

Copies the pre-rendered entry.png into the output directory and
verifies the copy byte-for-byte. No rendering happens here.

Usage: python3 main.py [output_dir]   (default: output)
"""
import hashlib
import os
import shutil
import sys


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "output"
    if not os.path.isabs(out_dir):
        out_dir = os.path.join(os.getcwd(), out_dir)
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")

    if not os.path.isfile(src):
        print("ERROR: entry.png missing next to main.py", file=sys.stderr)
        return 1
    shutil.copyfile(src, dst)

    src_hash = sha256_of(src)
    dst_hash = sha256_of(dst)
    size = os.path.getsize(dst)
    if src_hash != dst_hash:
        print("ERROR: copy verification failed (hash mismatch)", file=sys.stderr)
        return 1
    if size < 50000:
        print(f"ERROR: entry.png suspiciously small ({size} bytes)",
              file=sys.stderr)
        return 1
    with open(dst, "rb") as f:
        magic = f.read(8)
    if magic != b"\x89PNG\r\n\x1a\n":
        print("ERROR: output is not a PNG", file=sys.stderr)
        return 1
    print(f"OK entry.png sha256={dst_hash} size={size}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
