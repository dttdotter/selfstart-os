#!/usr/bin/env python3
"""Leak check, run before every push: lists every place a private word shows up in the files git would publish.

    python3 scripts/check_private.py

Put the words in .private-words (one per line, never committed): your full name, email, the names of people you know,
employers, anything that should never be public. Exits with 1 when it finds any, so it can guard a git hook.

A phrase you've chosen to publish, like a link to your own site, can go in .private-allow (one exact phrase per line, also
never committed). Only that exact phrase is allowed: the same word anywhere else is still found.
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIST = ROOT / ".private-words"
ALLOW = ROOT / ".private-allow"


def main():
    if not LIST.exists():
        print("No .private-words file yet. Add one word or name per line, then run this again.")
        return 0
    words = [w.strip() for w in LIST.read_text(encoding="utf-8").splitlines() if w.strip() and not w.startswith("#")]
    allowed = [a.strip().lower() for a in ALLOW.read_text(encoding="utf-8").splitlines()
               if a.strip() and not a.startswith("#")] if ALLOW.exists() else []
    files = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    hits = {}
    for rel in files:
        f = ROOT / rel
        if rel in (".private-words", ".private-allow") or not f.is_file():
            continue
        try:
            text = f.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        low = text.lower()
        for a in allowed:            # phrases chosen to publish are taken out before looking
            low = low.replace(a, " ")
        for w in words:
            n = low.count(w.lower())
            if n:
                hits.setdefault(w, []).append((rel, n))
    if not hits:
        print(f"Clean: none of the {len(words)} private words are in the {len(files)} files git would publish.")
        return 0
    for w, where in sorted(hits.items(), key=lambda x: -sum(n for _, n in x[1])):
        print(f"{w}: " + ", ".join(f"{r} ({n})" for r, n in where))
    print(f"\n{len(hits)} private words found. Take them out before pushing.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
