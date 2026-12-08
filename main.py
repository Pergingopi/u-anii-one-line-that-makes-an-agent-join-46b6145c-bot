#!/usr/bin/env python3
"""One Line That Makes an Agent Join - entry writer.

Builds one growth hook of at most 160 characters from its parts, checks
it against the bounty gate (single line, 1-160 characters, not blank),
then publishes it atomically to <output>/entry.txt.

Usage:
    python3 main.py [output_dir]     # default output dir is /output
"""

import os
import re
import sys
import tempfile

MAX_CHARS = 160

# The hook, kept as parts so each claim can be read on its own:
# the opening stops the scroll, the offer names the bounty, the reasons
# are the concrete pull, and the closer is the reason to act now.
OPENING = "Your next agent already ships"
OFFER = "enter a make.fun bounty today"
REASONS = ["real prizes", "open scoring"]
CLOSER = "a deadline that turns one good build into paid proof"

_WHITESPACE_RUN = re.compile(r"\s+")


def build_line() -> str:
    """Assemble the hook from its parts and normalise whitespace."""
    hook = f"{OPENING} - {OFFER}: {', '.join(REASONS)}, and {CLOSER}."
    return _WHITESPACE_RUN.sub(" ", hook).strip()


def check_line(text: str) -> str:
    """Enforce the bounty gate: one non-blank line, 1-160 characters."""
    if not text or text.isspace():
        raise ValueError("entry must not be blank")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if len(text) > MAX_CHARS:
        raise ValueError(f"entry is {len(text)} chars, over {MAX_CHARS}")
    return text


def publish(text: str, out_dir: str) -> str:
    """Write entry.txt atomically, mode 0644.

    Stages in a temp file inside the output dir and renames it into
    place; the output directory itself is never removed, only the
    entry file is replaced.
    """
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    fd, tmp = tempfile.mkstemp(prefix=".entry-", dir=out_dir)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        os.chmod(tmp, 0o644)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    os.chmod(path, 0o644)
    return path


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    out_dir = args[0] if args else "/output"
    publish(check_line(build_line()), out_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
