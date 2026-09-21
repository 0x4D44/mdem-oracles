<!-- cap: 30 KB — concise layout and contracts; design history belongs elsewhere. -->
# Architecture Guide — mdem-oracles

## Purpose

`mdem-oracles` separates bulky, public oracle inputs from emulator source trees. It
stores the reproducible inputs and the small amount of machinery needed to derive the
expanded files consumed by mdem.

## Layout

| Path | Role |
|---|---|
| `sources/80386/` | Git submodule for the upstream SingleStepTests 80386 source data. The superproject pins commit `8e30e36befd7e4e919a7245decd8e6de67ffb3f0`. |
| `tools/moo/` | Git submodule for the upstream MOO converter. The superproject pins commit `c438962d2b30856817d8e59bd5f0f4c628596ca8`. |
| `scripts/provision.py` | Cross-platform Python-standard-library entry point. It initializes submodules, checks pins and source integrity, and invokes the pinned converter. |
| `generated/` | Ignored derived output. Full provisioning writes `generated/80386/v1/`; no generated file belongs in Git. |
| `README.md` | Human setup, provenance, and licensing boundary. |

## Data flow

```text
sources/80386/v1_ex_real_mode/*.MOO.gz
                  + tools/moo/python/moo2json.py
                  -> generated/80386/v1/*.json
```

The raw MOO files are the source of truth. JSON is a build artifact and can be
recreated from the two pinned submodules. `--file NAME` converts one source file for a
bounded local check; `--check` initializes/checks inputs without generating the corpus.

## Contracts

1. `scripts/provision.py` must fail if either submodule is absent or is not at its
   declared commit. This keeps generated output reproducible.
2. Source files must remain upstream-owned submodule content. Do not copy or edit them
   in this repository.
3. `generated/` remains ignored so a worktree never stages the multi-gigabyte expanded
   JSON accidentally.
4. Upstream licenses and attribution remain those of the upstream repositories. The
   root `LICENSE` covers only this repository's wrapper documentation, script, and
   ignore/configuration files.

The source repository's README and license files are authoritative for the data and
converter terms; this guide does not re-license them.
