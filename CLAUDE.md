<!-- cap: 15 KB — basic repo facts and signposts only. -->
# CLAUDE.md — mdem-oracles

Fleet-wide doctrine lives in the harness instructions. This file carries only the
specific rules for this small public oracle-data repository.

## What this is

Pinned upstream sources and reproducible provisioning machinery for generated CPU
oracle data used by the mdem emulator. The repository contains source data and tools;
the expanded JSON corpus is derived locally and is never committed.

## Provision and check

```text
python3 scripts/provision.py --check
python3 scripts/provision.py --file 00.MOO.gz
python3 scripts/provision.py
```

On Windows, use `py -3` in place of `python3`. The script initializes the pinned
submodules, checks their revisions, and writes generated data below `generated/`.

## Signposts

| Need | Read |
|---|---|
| Repository layout and data-flow contracts | `ARCHITECTURE-GUIDE.md` |
| Public wrapper license and upstream license boundary | `README.md`, `LICENSE` |
| Pinned source data | `sources/80386/` |
| MOO-to-JSON converter | `tools/moo/` |
| Provisioning and integrity checks | `scripts/provision.py` |

## Hard rules with no guard yet

- Never commit anything under `generated/`; it is the expanded, reproducible output.
- Keep both submodules at the pinned revisions declared by `scripts/provision.py`.
- Preserve upstream attribution and licensing; this repository's MIT license covers
  only its wrapper files.
