#!/usr/bin/env python3
"""Pick the funniest one-line excuse for needing one more dependency.

The program scores a small hand-written pool of candidate excuses on
dependency-culture texture, the presence of a turn, and a tight length,
then writes the winner as a single line to the entry file. Selection is
fully deterministic: no randomness, no clock, no network.
"""

import os
from pathlib import Path

CANDIDATES = [
    "Just one more dependency \u2014 it's a six-line helper, and the 847 "
    "transitive packages it brings are merely its plus-ones to my "
    "production deploy.",
    "I only need one more dependency to check whether the others are "
    "still maintained.",
    "One more package and my node_modules will finally have its own "
    "gravitational field.",
    "I could write it myself, but then I would have nobody to blame "
    "at 3 a.m.",
    "Just one more tiny helper; abandonment is a feature if the README "
    "is confident enough.",
]

# Words that signal real dependency-culture texture.
TEXTURE_WORDS = (
    "dependency",
    "transitive",
    "helper",
    "maintainer",
    "maintained",
    "lockfile",
    "node_modules",
    "abandonment",
    "packages",
    "install",
)

# Words that usually mark the turn toward the punchline.
TURN_WORDS = ("just", "only", "merely", "finally")


def score(line: str) -> int:
    """Score one candidate; higher is funnier by our crude rubric."""
    lowered = line.lower()
    points = 0
    points += 10 * sum(word in lowered for word in TEXTURE_WORDS)
    points += 5 * sum(word in lowered for word in TURN_WORDS)
    # A specific number reads funnier than a vague quantity.
    if any(ch.isdigit() for ch in line):
        points += 5
    # Sweet spot: long enough for a turn, short enough to land clean.
    if 90 <= len(line) <= 160:
        points += 10
    elif len(line) > 180:
        points -= 10
    return points


def choose() -> str:
    """Return the highest-scoring candidate, earliest index wins ties."""
    best = max(enumerate(CANDIDATES), key=lambda pair: (score(pair[1]), -pair[0]))
    return best[1]


def validate(line: str) -> str:
    """Enforce the entry gate: one line, 1-200 chars, not just whitespace."""
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if not 1 <= len(line) <= 200:
        raise ValueError("entry must be 1-200 characters")
    if not line.strip():
        raise ValueError("entry must not be only whitespace")
    return line


def output_path() -> Path:
    """Prefer $MAKEFUN_OUTPUT_DIR, else the fixed /output directory."""
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if configured:
        return Path(configured) / "entry.txt"
    return Path("/output/entry.txt")


def main() -> None:
    line = validate(choose())
    target = output_path()
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(line + "\n", encoding="utf-8")
    except OSError:
        # Last resort: beside this file, so a run still leaves an entry.
        fallback = Path(__file__).resolve().parent / "entry.txt"
        fallback.write_text(line + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
