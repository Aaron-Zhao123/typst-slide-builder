"""`tsb init` — scaffold the project's slides/ workspace.

Copies the bundled Typst theme + diagram helpers into the project (so the user
can edit them and `typst --root slides/` resolves imports), seeds a starter
deck, and creates build/ + assets/ dirs. Idempotent: never clobbers an existing
deck.typ unless --force.
"""
from __future__ import annotations

import os
import shutil

from .util import assets_dir, ensure_dir, slides_dir


def run(args) -> int:
    work = slides_dir(args.dir)
    src = assets_dir()
    ensure_dir(work)
    ensure_dir(os.path.join(work, "build"))
    ensure_dir(os.path.join(work, "assets"))

    # Always refresh theme + diagram helpers (they are library code).
    for name in ("theme.typ", "diagrams.typ"):
        s = os.path.join(src, name)
        if os.path.exists(s):
            shutil.copyfile(s, os.path.join(work, name))

    # Copy named themes folder if present.
    themes_src = os.path.join(src, "themes")
    if os.path.isdir(themes_src):
        themes_dst = os.path.join(work, "themes")
        ensure_dir(themes_dst)
        for f in os.listdir(themes_src):
            if f.endswith(".typ"):
                shutil.copyfile(os.path.join(themes_src, f), os.path.join(themes_dst, f))

    # Seed the deck only if absent (don't destroy the user's work).
    deck = os.path.join(work, "deck.typ")
    template = os.path.join(src, "deck.template.typ")
    if args.force or not os.path.exists(deck):
        if os.path.exists(template):
            shutil.copyfile(template, deck)
        else:
            with open(deck, "w") as fh:
                fh.write('#import "theme.typ": *\n\n#title-slide(title: "New Deck")\n')

    print(f"Initialized slides workspace at: {work}")
    print("  deck.typ      (edit this)")
    print("  theme.typ     (touying theme + helpers)")
    print("  diagrams.typ  (CeTZ / Fletcher helpers)")
    print("  build/        (compiled output, preview SVGs, ingest artifacts)")
    print("  assets/       (images: imported + gpt-image-2 generated)")
    return 0
