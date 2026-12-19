# Retail-capture screenshots

These images are screenshots of third-party retail software: Microsoft Windows for
Workgroups 3.11 and applications running on it (for example Microsoft Excel 4,
CorelDRAW 4, Tetris for Windows and the Windows accessories). They were captured
inside the mdem emulator as test evidence for mdem bug records.

**Licence.** The content shown in these images belongs to its respective owners. It
is **not** covered by this repository's MIT licence. No software from those products
is included here, only screen images.

## Layout

`win16/<record>/<path>.png`, where `<record>` is the mdem bug record the capture
supports (for example `MDD-BUG-FLU-03549`; `03121-03399-retail` covers both of those
records). The rest of the path is the capture's original path, with `.BMP` turned into
`.png`. `win16/MDD-BUG-FLU-03552/batch1/` holds that record's first retail batch.

Most captures were 8-bit palettised BMPs. They are stored as PNGs with the same
palette and the same pixel indices. PNGs that already existed as evidence (crops,
side-by-side comparisons, text-mode frames) are copied byte for byte.

`hpux/<topic>/` holds captures from HP-UX guests on the emulated HP 9000/712, each with its own `README.md` (the mdem commit that made it, and file hashes); `win16/MANIFEST.tsv` and the verifier cover `win16/` only.

## Integrity

`win16/MANIFEST.tsv` has one row per image: record, PNG path, source path, source
SHA-256, PNG SHA-256, width, height and mode. For a converted capture the source hash
is the original BMP's, so a hash recorded in an mdem bug record can be re-checked.

```text
python3 scripts/verify_retail_captures.py
```

The script (Python 3.9+ and Pillow) checks every PNG hash, rebuilds each converted
capture's BMP from the PNG's palette and indices, and requires that BMP's SHA-256 to
match the source hash. Pass `--source <dir>` to also compare against the original
files when you have them.
