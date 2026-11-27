"""Ship the committed front-page image to the grader output directory.

Stdlib only: the grading harness runs this file with `python3 -P -s`,
so it must not import Pillow, must not touch the network, and must only
use the standard library. It copies entry.png (which lives next to this
file) into $MAKEFUN_OUTPUT_DIR/entry.png and verifies the copy
byte-for-byte before reporting success.
"""

import hashlib
import os
import shutil
import sys

IMAGE_NAME = "entry.png"


def _digest(path):
    hasher = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 16), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def main(argv):
    del argv  # no command-line arguments are used
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, IMAGE_NAME)
    target_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "")
    if not target_dir:
        print("MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 2
    if not os.path.isfile(source):
        print("missing source image: " + source, file=sys.stderr)
        return 2
    os.makedirs(target_dir, exist_ok=True)
    target = os.path.join(target_dir, IMAGE_NAME)
    shutil.copyfile(source, target)
    before = _digest(source)
    after = _digest(target)
    size = os.path.getsize(target)
    if before != after:
        print("copy mismatch: " + before + " != " + after, file=sys.stderr)
        return 1
    print("copied " + IMAGE_NAME + " (" + str(size) + " bytes) sha256=" + after)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
