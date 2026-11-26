#!/usr/bin/env python3
"""Copy-only entrypoint: copies the pre-rendered entry.png to the output dir.

The image is drawn at build time by render.py and committed to the repo;
this program never renders inside the grader sandbox.
"""
import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    src = os.path.join(HERE, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    with open(src, "rb") as f:
        src_hash = hashlib.sha256(f.read()).hexdigest()
    with open(dst, "rb") as f:
        dst_hash = hashlib.sha256(f.read()).hexdigest()
    assert src_hash == dst_hash, "copy mismatch"
    print(f"entry.png copied ({os.path.getsize(dst)} bytes, sha256={dst_hash})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
