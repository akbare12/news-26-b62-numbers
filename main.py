#!/usr/bin/env python3
"""news-26 b62 V60 entry program (stdlib only).

The image is rendered at build time by gen.py (Pillow) and committed
as entry.png next to this file. At grade time this program only copies
that pre-rendered image into the output directory the grader provides.

No network, no third-party imports: os and shutil only, so it runs in
the grader's stdlib-only environment.

Revision 27 Nov 2026: bundled image re-rendered after the
tag-correction pass (10 items [R] -> [C]); this program is unchanged
in behaviour — it still copies the bundled image byte-for-byte.
"""

import os
import shutil


# Name of the pre-rendered image shipped in this repository.
SOURCE_NAME = "entry.png"


def _source_path():
    """Absolute path of entry.png next to this program file."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, SOURCE_NAME)


def _output_path():
    """Grader output path, honouring MAKEFUN_OUTPUT_DIR when set."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    return os.path.join(out_dir, "entry.png")


def _ensure_parent(path):
    parent = os.path.dirname(os.path.abspath(path))
    if parent and not os.path.isdir(parent):
        os.makedirs(parent, exist_ok=True)


def _check_png_magic(path):
    """Refuse to ship anything that is not a PNG image (magic bytes)."""
    with open(path, "rb") as fh:
        magic = fh.read(8)
    if magic != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("bundled image is not a PNG: %s" % path)


def _verify_copy(src, dst):
    """Fail loudly if the copied file differs in size from the source."""
    if os.path.getsize(src) != os.path.getsize(dst):
        raise SystemExit("size mismatch after copy: %s -> %s" % (src, dst))


def main():
    """Copy the bundled entry image to the grader output directory."""
    src = _source_path()
    dst = _output_path()
    if not os.path.isfile(src):
        raise SystemExit("missing bundled image: %s" % src)
    _check_png_magic(src)
    _ensure_parent(dst)
    shutil.copyfile(src, dst)
    _verify_copy(src, dst)
    if not os.path.isfile(dst):
        raise SystemExit("copy failed: %s" % dst)
    print("wrote %s (%d bytes)" % (dst, os.path.getsize(dst)))


# The entry point stays at the end of the file by design: every helper
# above is defined before the program is allowed to run, so importing
# this module never has side effects on the grader's filesystem. The
# copy is byte-for-byte identical to the bundled image, which is what
# the stdlib-only grader expects to find in its output directory.
# (27 Nov 2026: image re-rendered for the [R] -> [C] tag corrections;
# the copy path and its size check are untouched by that revision.)
if __name__ == "__main__":
    main()
