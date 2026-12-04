"""News-image entry for Thursday 3 December 2026 (make.fun).

The broadsheet is drawn in advance by renderer.py (PIL, code-drawn art
only) and shipped beside this file as entry.png. This program is the
entrypoint the harness runs: standard library only, no network, it just
copies entry.png to the output directory so both runs write identical
bytes. Exits non-zero if entry.png is missing or fails the gate limits
(size, PNG magic, dimensions), so a bad output can never pass as success.
Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in
for /output:

    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MAX_BYTES = 1048576
MAX_SIDE = 1024


def check_png(path):
    """Gate limits the starter's main.ts also prints: size, PNG magic, IHDR."""
    problems = []
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        problems.append(f"picture cap: entry.png is {size} bytes "
                        f"(max {MAX_BYTES})")
    with open(path, "rb") as f:
        head = f.read(33)
    if head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        problems.append("picture: entry.png is not a PNG")
    else:
        w, h = struct.unpack(">II", head[16:24])
        if w > MAX_SIDE or h > MAX_SIDE:
            problems.append(f"picture cap: entry.png is {w}x{h} pixels "
                            f"(max {MAX_SIDE}x{MAX_SIDE})")
    return problems


def main():
    src = os.path.join(HERE, "entry.png")
    if not os.path.isfile(src):
        print(f"missing: {src} not found", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    size = os.path.getsize(dst)
    print(f"wrote {dst} ({size} bytes)")
    problems = check_png(dst)
    for problem in problems:
        print(problem, file=sys.stderr)
    # A gate failure must fail the run, not exit 0 with a bad image.
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
