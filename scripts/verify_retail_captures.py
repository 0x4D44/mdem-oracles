#!/usr/bin/env python3
"""Verify the archived Win16 retail-capture screenshots.

Checks every row of retail-captures/win16/MANIFEST.tsv:

* the PNG exists and its SHA-256 matches the manifest;
* it decodes with the recorded width, height and mode;
* for a PNG converted from an mdem BMP capture, the 8-bit palettised BMP is rebuilt
  from the PNG's palette and indices in mdem's capture layout, and its SHA-256 must
  equal the recorded source BMP hash (so pixels and palette are exactly the BMP's);
* for a PNG copied as-is, its SHA-256 must equal the recorded source hash;
* no PNG exists under retail-captures/win16 that the manifest does not list.

With --source ROOT (repeatable), it also re-opens each source file found under a
root whose directory name matches the first component of the manifest source path,
and compares mode, size, pixel bytes, palette and transparency with the PNG.

Requires Python 3.9+ and Pillow.
"""
import argparse
import hashlib
import os
import struct
import sys

from PIL import Image

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(REPO, "retail-captures", "win16")
MANIFEST = os.path.join(BASE, "MANIFEST.tsv")
COLUMNS = ["record", "png_path", "source_path", "source_sha256", "png_sha256",
           "width", "height", "mode"]


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def rebuild_bmp(im):
    """Return mdem's 8-bit BMP encoding of a 'P' image (bottom-up, 256-entry RGBQUAD
    palette, BITMAPINFOHEADER, zero resolution, biClrUsed 256, biClrImportant 0)."""
    if im.mode != "P":
        raise ValueError("BMP rebuild needs mode P, got %s" % im.mode)
    w, h = im.size
    pal = im.getpalette() or []
    if len(pal) != 768:
        raise ValueError("palette has %d entries, expected 256" % (len(pal) // 3))
    stride = (w + 3) & ~3
    pixels = im.tobytes()
    rows = [pixels[y * w:(y + 1) * w] + b"\0" * (stride - w) for y in range(h - 1, -1, -1)]
    body = b"".join(rows)
    quads = b"".join(bytes((pal[i + 2], pal[i + 1], pal[i], 0)) for i in range(0, 768, 3))
    offset = 14 + 40 + len(quads)
    file_header = struct.pack("<2sIHHI", b"BM", offset + len(body), 0, 0, offset)
    info = struct.pack("<IiiHHIIiiII", 40, w, h, 1, 8, 0, len(body), 0, 0, 256, 0)
    return file_header + info + quads + body


def same_image(a, b):
    problems = []
    if a.mode != b.mode:
        problems.append("mode %s != %s" % (a.mode, b.mode))
    if a.size != b.size:
        problems.append("size %s != %s" % (a.size, b.size))
    if not problems and a.tobytes() != b.tobytes():
        problems.append("pixel bytes differ")
    if a.getpalette() != b.getpalette():
        problems.append("palette differs")
    if a.info.get("transparency") != b.info.get("transparency"):
        problems.append("transparency differs")
    return problems


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--source", action="append", default=[], metavar="ROOT",
                    help="source root to compare against (e.g. .../_evidence)")
    args = ap.parse_args()
    sources = {os.path.basename(os.path.normpath(r)): r for r in args.source}

    with open(MANIFEST, encoding="utf-8", newline="") as f:
        lines = f.read().splitlines()
    if lines[0].split("\t") != COLUMNS:
        print("FAIL manifest header: %r" % lines[0])
        return 1
    failures = 0
    listed = set()
    compared = 0
    for n, line in enumerate(lines[1:], 2):
        row = dict(zip(COLUMNS, line.split("\t")))
        rel = row["png_path"]
        listed.add(rel)
        path = os.path.join(BASE, *rel.split("/"))
        errs = []
        try:
            data = open(path, "rb").read()
            if sha256(data) != row["png_sha256"]:
                errs.append("png sha256 mismatch")
            im = Image.open(path)
            im.load()
            if im.format != "PNG":
                errs.append("not a PNG")
            if (str(im.size[0]), str(im.size[1]), im.mode) != (row["width"], row["height"], row["mode"]):
                errs.append("size/mode differ from manifest")
            if row["source_path"].lower().endswith(".bmp"):
                if sha256(rebuild_bmp(im)) != row["source_sha256"]:
                    errs.append("rebuilt BMP sha256 != source BMP sha256")
            elif row["source_sha256"] != row["png_sha256"]:
                errs.append("copied PNG sha256 != source sha256")
            root_name, _, src_rel = row["source_path"].partition("/")
            if root_name in sources:
                src = os.path.join(sources[root_name], *src_rel.split("/"))
                if sha256(open(src, "rb").read()) != row["source_sha256"]:
                    errs.append("source file sha256 changed")
                s = Image.open(src)
                s.load()
                errs += ["vs source: " + p for p in same_image(s, im)]
                compared += 1
        except Exception as e:  # report and continue
            errs.append("%s: %s" % (type(e).__name__, e))
        if errs:
            failures += 1
            print("FAIL line %d %s: %s" % (n, rel, "; ".join(errs)))

    for d, _, files in os.walk(BASE):
        for name in files:
            if name.lower().endswith(".png"):
                rel = os.path.relpath(os.path.join(d, name), BASE).replace(os.sep, "/")
                if rel not in listed:
                    failures += 1
                    print("FAIL unlisted PNG: %s" % rel)

    total = len(lines) - 1
    print("%d images checked, %d compared with sources, %d failures"
          % (total, compared, failures))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
