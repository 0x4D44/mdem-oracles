#!/usr/bin/env python3
"""Provision the pinned 80386 oracle source and derived JSON corpus."""

from __future__ import annotations

import argparse
import gzip
import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE_REPO = ROOT / "sources" / "80386"
MOO_REPO = ROOT / "tools" / "moo"
RAW_DIR = SOURCE_REPO / "v1_ex_real_mode"
OUTPUT_DIR = ROOT / "generated" / "80386" / "v1"
CONVERTER = MOO_REPO / "python" / "moo2json.py"

PINNED = {
    SOURCE_REPO: "8e30e36befd7e4e919a7245decd8e6de67ffb3f0",
    MOO_REPO: "c438962d2b30856817d8e59bd5f0f4c628596ca8",
}


class ProvisionError(RuntimeError):
    """A local prerequisite or generated-output check failed."""


def run(command: list[str], *, cwd: Path = ROOT) -> subprocess.CompletedProcess[str]:
    """Run a command with a useful error if it fails."""

    try:
        return subprocess.run(command, cwd=cwd, check=True, text=True)
    except FileNotFoundError as exc:
        raise ProvisionError(f"required command is not on PATH: {command[0]}") from exc
    except subprocess.CalledProcessError as exc:
        rendered = " ".join(command)
        raise ProvisionError(f"command failed ({exc.returncode}): {rendered}") from exc


def git_revision(path: Path) -> str:
    try:
        result = subprocess.run(
            ["git", "-C", str(path), "rev-parse", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        )
    except FileNotFoundError as exc:
        raise ProvisionError("required command is not on PATH: git") from exc
    except subprocess.CalledProcessError as exc:
        raise ProvisionError(f"not a usable Git checkout: {path}") from exc
    return result.stdout.strip()


def ensure_clean(path: Path) -> None:
    try:
        result = subprocess.run(
            ["git", "-C", str(path), "status", "--porcelain"],
            check=True,
            capture_output=True,
            text=True,
        )
    except FileNotFoundError as exc:
        raise ProvisionError("required command is not on PATH: git") from exc
    except subprocess.CalledProcessError as exc:
        raise ProvisionError(f"cannot inspect submodule status: {path}") from exc
    if result.stdout.strip():
        raise ProvisionError(f"submodule has local changes: {path.relative_to(ROOT)}")


def initialize_submodules() -> None:
    """Materialize the gitlinks recorded by the superproject."""

    run(["git", "submodule", "update", "--init", "--recursive"])
    for path, revision in PINNED.items():
        actual = git_revision(path)
        if actual != revision:
            raise ProvisionError(
                f"{path.relative_to(ROOT)} is at {actual}, expected pinned {revision}"
            )
        ensure_clean(path)
    if not CONVERTER.is_file():
        raise ProvisionError(f"pinned converter is missing: {CONVERTER}")


def source_files() -> list[Path]:
    if not RAW_DIR.is_dir():
        raise ProvisionError(f"source directory is missing: {RAW_DIR}")
    files = sorted(
        path for path in RAW_DIR.iterdir() if path.is_file() and path.name.lower().endswith(".moo.gz")
    )
    if not files:
        raise ProvisionError(f"no .MOO.gz files found in {RAW_DIR}")
    return files


def check_sources(files: list[Path]) -> None:
    """Check compressed MOO headers without expanding the JSON corpus."""

    for path in files:
        try:
            with gzip.open(path, "rb") as stream:
                header = stream.read(8)
        except (OSError, EOFError) as exc:
            raise ProvisionError(f"cannot read compressed source {path.name}: {exc}") from exc
        if len(header) < 8 or header[:4] != b"MOO ":
            raise ProvisionError(f"{path.name} is not a valid MOO stream")


def output_name(source: Path) -> str:
    suffix = source.name
    if suffix.lower().endswith(".moo.gz"):
        return suffix[:-7] + ".json"
    raise ProvisionError(f"not a .MOO.gz source file: {source.name}")


def validate_json(path: Path) -> None:
    try:
        with path.open(encoding="utf-8") as stream:
            value = json.load(stream)
    except (OSError, json.JSONDecodeError) as exc:
        raise ProvisionError(f"converter did not produce valid JSON at {path}: {exc}") from exc
    if not isinstance(value, list) or not value:
        raise ProvisionError(f"converter produced an empty or non-array result at {path}")


def convert(files: list[Path], *, single: bool) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    if single:
        source = files[0]
        output = OUTPUT_DIR / output_name(source)
        run([sys.executable, str(CONVERTER), str(source), str(output)])
        if not output.is_file():
            raise ProvisionError(f"converter did not create {output}")
        validate_json(output)
        print(f"converted {source.name} -> {output.relative_to(ROOT)}")
        return

    run([sys.executable, str(CONVERTER), str(RAW_DIR), str(OUTPUT_DIR)])
    expected = {output_name(path) for path in files}
    actual = {path.name for path in OUTPUT_DIR.iterdir() if path.is_file() and path.suffix == ".json"}
    if actual != expected:
        missing = ", ".join(sorted(expected - actual))
        extra = ", ".join(sorted(actual - expected))
        details = []
        if missing:
            details.append(f"missing: {missing}")
        if extra:
            details.append(f"unexpected: {extra}")
        raise ProvisionError("generated output set does not match sources (" + "; ".join(details) + ")")
    print(f"converted {len(files)} files into {OUTPUT_DIR.relative_to(ROOT)}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Initialize pinned oracle sources and build the ignored 80386 JSON corpus."
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--check",
        action="store_true",
        help="initialize and verify submodules and compressed source headers; do not generate JSON",
    )
    mode.add_argument(
        "--file",
        metavar="NAME",
        help="convert one source basename, such as 00.MOO.gz, into generated/80386/v1",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        initialize_submodules()
        files = source_files()
        check_sources(files)
        if args.check:
            print(f"checked {len(files)} compressed MOO source files and both pinned submodules")
            return 0
        if args.file:
            candidate = Path(args.file)
            if candidate.is_absolute() or candidate.name != args.file or candidate.name in {".", ".."}:
                raise ProvisionError("--file accepts a source basename, not a path")
            selected = [path for path in files if path.name == candidate.name]
            if not selected:
                raise ProvisionError(f"source file not found: {args.file}")
            convert(selected, single=True)
        else:
            convert(files, single=False)
        return 0
    except ProvisionError as exc:
        print(f"provision.py: error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
