"""`tsb pdf` — compile the deck to a final PDF (the confirm step)."""
from __future__ import annotations

import os
import subprocess
import sys

from .platform import have, open_file
from .util import ensure_dir, slides_dir


def run(args) -> int:
    if not have("typst"):
        print("error: `typst` not found on PATH. Install: brew install typst", file=sys.stderr)
        return 1

    work = slides_dir(args.dir)
    deck = os.path.join(work, args.deck)
    if not os.path.exists(deck):
        print(f"error: deck not found: {deck}\n  Run `tsb init` first.", file=sys.stderr)
        return 1

    out = args.out or os.path.join(work, "build", "deck.pdf")
    ensure_dir(os.path.dirname(out))

    # --root work so imports like #image("assets/..") and theme.typ resolve.
    cmd = ["typst", "compile", "--root", work, deck, out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print("error: typst compile failed:\n" + (r.stderr or r.stdout), file=sys.stderr)
        return 1

    print(f"Compiled PDF -> {out}")
    if not args.no_open:
        open_file(out)
    return 0
