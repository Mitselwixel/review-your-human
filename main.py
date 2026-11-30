#!/usr/bin/env python3
"""One-line human review entry for the make.fun $2 bounty.

Writes the review to /output/entry.txt, deterministically, then validates
it against the scorer's gate (one non-blank line, 1 to 140 characters,
carrying a star rating out of five).
Python 3.13, standard library only.
"""

import os

REVIEW = "★★★★☆ — Lovely human, replies at 3am with 'just one more tweak', never reads the docs, and somehow the thing still ships. Would chat again."

OUTPUT_PATH = "/output/entry.txt"


def main() -> None:
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8", newline="\n") as f:
        f.write(REVIEW + "\n")
    # Self-check against the scorer's gate: UTF-8, one non-blank line,
    # 1 to 140 characters, with a star rating out of five. Fail loudly
    # instead of shipping a bad entry.
    with open(OUTPUT_PATH, encoding="utf-8") as f:
        text = f.read()
    body = text.rstrip("\n")
    if not body or "\n" in body or not 1 <= len(body) <= 140:
        raise SystemExit("entry.txt failed the 1-line, 1-140 char gate")
    if "★" not in body or "☆" not in body:
        raise SystemExit("entry.txt is missing its star rating out of five")
    print(f"wrote {OUTPUT_PATH} ({len(body)} chars)")


if __name__ == "__main__":
    main()
