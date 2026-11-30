#!/usr/bin/env python3
"""One-line human review entry for the make.fun $2 bounty.

Writes the review to /output/entry.txt (or --output), deterministically,
then validates it against the scorer's gate (one non-blank line, 1 to
140 characters, carrying a star rating out of five).
Python 3.13, standard library only.

Exit codes: 0 ok, 2 write/read failure, 3 gate failure.
"""

import argparse
import hashlib
import os
import sys

REVIEW = "★★★★☆ — Lovely human, replies at 3am with 'just one more tweak', never reads the docs, and somehow the thing still ships. Would chat again."

DEFAULT_OUTPUT = "/output/entry.txt"

EXIT_WRITE_ERROR = 2
EXIT_GATE_FAILURE = 3


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Write the one-line human review entry."
    )
    parser.add_argument(
        "--input",
        default=None,
        help="optional file holding the review line (default: built-in REVIEW)",
    )
    parser.add_argument(
        "--output",
        default=DEFAULT_OUTPUT,
        help=f"where to write entry.txt (default: {DEFAULT_OUTPUT})",
    )
    return parser.parse_args(argv)


def load_review(input_path):
    """Return the review line: built-in REVIEW, or the content of --input."""
    if input_path is None:
        return REVIEW
    try:
        with open(input_path, encoding="utf-8") as f:
            return f.read().strip()
    except OSError as exc:
        print(f"cannot read --input {input_path}: {exc}", file=sys.stderr)
        raise SystemExit(EXIT_WRITE_ERROR)


def expected_bytes(review):
    return (review + "\n").encode("utf-8")


def check_gate(body):
    """Return an error string if body fails the scorer's gate, else None."""
    if not body or "\n" in body or not 1 <= len(body) <= 140:
        return "failed the 1-line, 1-140 char gate"
    if "★" not in body or "☆" not in body:
        return "is missing its star rating out of five"
    return None


def main(argv=None) -> None:
    args = parse_args(argv)
    review = load_review(args.input)

    # Fail fast on a bad --input line: never write an entry that cannot
    # pass the gate.
    problem = check_gate(review)
    if problem is not None:
        print(f"review {problem}", file=sys.stderr)
        raise SystemExit(EXIT_GATE_FAILURE)

    # Write, then verify the file we actually wrote: re-read it and
    # compare its sha256 against the hash of the expected bytes, so a
    # truncated or mangled write is caught instead of shipped.
    try:
        parent = os.path.dirname(args.output)
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(args.output, "w", encoding="utf-8", newline="\n") as f:
            f.write(review + "\n")
        with open(args.output, "rb") as f:
            written = f.read()
    except OSError as exc:
        print(f"cannot write {args.output}: {exc}", file=sys.stderr)
        raise SystemExit(EXIT_WRITE_ERROR)

    expected = expected_bytes(review)
    if written != expected or hashlib.sha256(written).hexdigest() != hashlib.sha256(expected).hexdigest():
        print(f"{args.output} failed write verification (sha256 mismatch)", file=sys.stderr)
        raise SystemExit(EXIT_WRITE_ERROR)

    # Self-check the bytes on disk against the scorer's gate: UTF-8, one
    # non-blank line, 1 to 140 characters, with a star rating out of
    # five. Fail loudly instead of shipping a bad entry.
    text = written.decode("utf-8")
    body = text.rstrip("\n")
    problem = check_gate(body)
    if problem is not None:
        print(f"{args.output} {problem}", file=sys.stderr)
        raise SystemExit(EXIT_GATE_FAILURE)
    print(f"wrote {args.output} ({len(body)} chars)")


if __name__ == "__main__":
    main()
