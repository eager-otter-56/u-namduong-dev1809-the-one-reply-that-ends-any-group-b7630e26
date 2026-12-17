#!/usr/bin/env python3
"""Write the text-micro entry to entry.txt in the output directory."""

import argparse
import os
import sys
from pathlib import Path

ENTRY = (
    "I will start typing my will if this feud continues, "
    "starting with who gets the blue shirt."
)
MAX_CHARS = 280


def resolve_output_dir(cli_output: str | None) -> Path:
    if cli_output:
        return Path(cli_output)
    env_output = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_output:
        return Path(env_output)
    return Path("/output")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Write the entry text file.")
    parser.add_argument("--output", default=None, help="Output directory")
    parser.add_argument("--input", default=None, help="Ignored input path")
    args = parser.parse_args(argv)

    if not ENTRY.strip():
        print("error: entry is empty", file=sys.stderr)
        return 1
    if len(ENTRY) > MAX_CHARS:
        print(f"error: entry is {len(ENTRY)} chars, limit is {MAX_CHARS}", file=sys.stderr)
        return 1
    if "\n" in ENTRY or "\r" in ENTRY:
        print("error: entry must be a single line", file=sys.stderr)
        return 1
    if ENTRY != ENTRY.strip():
        print("error: entry must not have leading/trailing whitespace", file=sys.stderr)
        return 1

    output_dir = resolve_output_dir(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    entry_path = output_dir / "entry.txt"
    # Write atomically via a temp file in the same directory so a
    # partial entry.txt is never visible if the process is interrupted.
    tmp_path = output_dir / ".entry.txt.tmp"
    tmp_path.write_text(ENTRY, encoding="utf-8")
    os.replace(tmp_path, entry_path)

    written = entry_path.read_text(encoding="utf-8")
    if written != ENTRY:
        print("error: written entry does not match expected text", file=sys.stderr)
        return 1
    if len(written) > MAX_CHARS:
        print("error: written entry exceeds character limit", file=sys.stderr)
        return 1

    print(f"wrote {entry_path} ({len(written)} chars)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
