#!/usr/bin/env python3
"""Entry program for make.fun news-image-20261206.

Copies the committed entry.png to /output/entry.png (or
$MAKEFUN_OUTPUT_DIR/entry.png for local runs), byte for byte, and
leaves the output readable by everyone (mode 0644). Standard library
only; runs with no network.
"""
import os
import shutil
import sys
from pathlib import Path


def main() -> int:
    here = Path(__file__).resolve().parent
    src = here / "entry.png"
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(out_dir, 0o755)
    except OSError:
        pass
    dst = out_dir / "entry.png"
    data = src.read_bytes()
    # Write via a temp file in the same directory, then rename, so the
    # output is never a partial copy. chmod before rename keeps 0644.
    tmp = out_dir / ".entry.png.tmp"
    tmp.write_bytes(data)
    os.chmod(tmp, 0o644)
    os.replace(tmp, dst)
    os.chmod(dst, 0o644)
    if len(data) > 1048576:
        print(f"main.py: entry.png is {len(data)} bytes (max 1048576)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
