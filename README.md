# mdem-oracles

Public, reproducible oracle inputs for the mdem emulator. The repository keeps the
compressed 80386 SingleStepTests source data and the converter as pinned submodules;
it does not commit the expanded JSON corpus that emulator worktrees consume.

## Quick start

Requirements: Git, Python 3.9 or newer, and enough disk space for the upstream source
checkout plus any generated output. Python uses only the standard library.

```text
git clone https://github.com/0x4D44/mdem-oracles.git
cd mdem-oracles
python3 scripts/provision.py --check
python3 scripts/provision.py
```

On Windows, run the same commands with `py -3` instead of `python3`.

The full command converts all 941 `v1_ex_real_mode/*.MOO.gz` inputs into
`generated/80386/v1/*.json`. `generated/` is intentionally ignored by Git. To convert
one file while checking the provisioning path, use for example:

```text
python3 scripts/provision.py --file 00.MOO.gz
```

`--check` initializes the pinned submodules and performs cheap source/header and
revision checks without generating JSON.

## Pinned inputs

| Path | Upstream | Revision |
|---|---|---|
| `sources/80386` | [SingleStepTests/80386](https://github.com/SingleStepTests/80386) | `8e30e36befd7e4e919a7245decd8e6de67ffb3f0` |
| `tools/moo` | [dbalsom/moo](https://github.com/dbalsom/moo) | `c438962d2b30856817d8e59bd5f0f4c628596ca8` |

The superproject records these exact commits as gitlinks. `scripts/provision.py` checks
the checkout before converting, so a moving upstream branch cannot silently change the
generated oracle set.

## Licensing and provenance

The root `LICENSE` is the MIT license for this repository's wrapper files, including
the provisioning script and documentation. It does not relicense files in either
submodule.

The 80386 repository states that its software is MIT-licensed and its data files are
released into the public domain unless otherwise noted. The MOO converter repository
is MIT-licensed. Their own `README.md` and `LICENSE` files, included in the submodule
checkouts, remain the authoritative terms and attribution for those upstream works.

Please preserve the upstream notices when redistributing or mirroring this data.

## Retail-capture screenshots

[`retail-captures/`](retail-captures/README.md) archives Win16 screenshots used as mdem bug evidence, and HP-UX 9.07 Color Recovery screenshots under `hpux/`; their content is not covered by the MIT licence.

## Layout

See [ARCHITECTURE-GUIDE.md](ARCHITECTURE-GUIDE.md) for the source-to-generated data
flow and repository contracts.
