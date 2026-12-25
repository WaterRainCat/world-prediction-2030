#!/usr/bin/env python3
"""Funniest One-Line World Prediction for 2030.

Prints the prediction (with a short forecast animation) and writes the
exact line to ``entry.txt``. The line is validated against the
competition gate (1-180 characters, one line) before anything is
written, and the written file is read back and compared verbatim.
Pass ``--check`` to validate and report the character count without
writing anything.

Environment variables:
    MAKEFUN_OUTPUT_DIR: directory for ``entry.txt`` (default ``/output``;
        created if missing).
    MAKEFUN_QUIET: set to ``1``/``true``/``yes`` to skip the animation,
        same as passing ``--quiet``.
"""

import argparse
import os
import sys
import time
from pathlib import Path

MAX_CHARS = 180  # competition gate: entry.txt must be 1-180 characters

PREDICTION = (
    "In 2030, couples won't fight over the thermostat — they'll fight over "
    "whose AI set it, unaware both AIs already agreed who's right: neither of them."
)


# (step text, pause after printing it) -- the forecast narrows from the
# whole planet down to one living room.
STEPS = (
    ("Scanning 2030...", 0.35),
    ("Checking the living rooms...", 0.45),
    ("Listening to the assistants agree...", 0.55),
)


def _quiet_requested(cli_quiet: bool) -> bool:
    """--quiet wins; otherwise honour MAKEFUN_QUIET=1/true/yes."""
    if cli_quiet:
        return True
    return os.environ.get("MAKEFUN_QUIET", "").strip().lower() in {"1", "true", "yes"}


def validate_entry() -> int:
    """Check PREDICTION against the gate; return its character count.

    Fails fast (before any file is written) if the line is empty, over
    the limit, padded, multi-line, or missing the year it predicts.
    """
    problems = []
    if not 1 <= len(PREDICTION) <= MAX_CHARS:
        problems.append(f"{len(PREDICTION)} characters, gate is 1-{MAX_CHARS}")
    if PREDICTION != PREDICTION.strip():
        problems.append("leading/trailing whitespace")
    if "\n" in PREDICTION or "\r" in PREDICTION:
        problems.append("not a single line")
    if "2030" not in PREDICTION:
        problems.append("does not mention 2030")
    if problems:
        print(f"error: invalid entry: {'; '.join(problems)}", file=sys.stderr)
        raise SystemExit(1)
    return len(PREDICTION)


def write_entry() -> Path:
    """Write PREDICTION verbatim to entry.txt; exit cleanly on I/O errors."""
    validate_entry()
    # An empty MAKEFUN_OUTPUT_DIR means "unset", not the current directory.
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
        target = output_dir / "entry.txt"
        target.write_text(PREDICTION, encoding="utf-8")
        if target.read_text(encoding="utf-8") != PREDICTION:
            print(f"error: {target} does not match the prediction verbatim", file=sys.stderr)
            raise SystemExit(1)
    except OSError as exc:
        print(f"error: cannot write entry.txt under {output_dir}: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
    return target


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Print the one-line 2030 prediction and write it to entry.txt.",
        epilog="Set MAKEFUN_OUTPUT_DIR to choose where entry.txt goes (default /output); "
        "MAKEFUN_QUIET=1 also skips the animation.",
    )
    parser.add_argument("--quiet", action="store_true", help="skip the animation, print only the prediction")
    parser.add_argument("--check", action="store_true", help="validate the line and report its length; write nothing")
    args = parser.parse_args(argv)

    if args.check:
        print(f"ok: {validate_entry()}/{MAX_CHARS} characters")
        return

    if not _quiet_requested(args.quiet):
        for step, pause in STEPS:
            print(f"[...] {step}", flush=True)
            time.sleep(pause)
        print("[...] Forecast: domestic, automated, unresolved.", flush=True)
        print()
    print(f'🔮 "{PREDICTION}"')
    write_entry()


if __name__ == "__main__":
    main()
