"""`python -m tsb_cli <command> [...]` dispatch."""
from __future__ import annotations

import argparse
import sys

from . import __version__


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="tsb",
        description="typst-slide-builder: turn LaTeX/PDF/PPTX/images into Typst slides.",
    )
    p.add_argument("--version", action="version", version=f"tsb {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    # init
    sp = sub.add_parser("init", help="scaffold the ./slides workspace in the project")
    sp.add_argument("--dir", default="slides", help="workspace dir name (default: slides)")
    sp.add_argument("--force", action="store_true", help="overwrite deck.typ if it exists")

    # ingest
    sp = sub.add_parser("ingest", help="normalize raw materials into text + rendered pages + media")
    sp.add_argument("--src", nargs="+", required=True, help="source file(s) or dir(s)")
    sp.add_argument("--dir", default="slides", help="workspace dir name (default: slides)")
    sp.add_argument("--dpi", type=int, default=150, help="render DPI for PDF/PPTX pages")

    # image
    sp = sub.add_parser("image", help="generate an image with OpenAI gpt-image-2")
    sp.add_argument("--prompt", required=True, help="image description")
    sp.add_argument("--out", required=True, help="output PNG path")
    sp.add_argument("--size", default="1536x1024",
                    help="1024x1024 | 1536x1024 | 1024x1536 | auto (default: 1536x1024)")
    sp.add_argument("--quality", default="high", choices=["low", "medium", "high", "auto"])
    sp.add_argument("--transparent", action="store_true",
                    help="transparent background (auto-falls back to opaque on models like "
                         "gpt-image-2 that don't support it)")
    sp.add_argument("--model", default="gpt-image-2", help="image model (default: gpt-image-2)")
    sp.add_argument("--reference", nargs="*", default=None,
                    help="reference image path(s) for edit/style transfer")

    # preview
    sp = sub.add_parser("preview", help="live-reloading Chrome preview (typst watch + SSE)")
    sp.add_argument("--dir", default="slides", help="workspace dir name (default: slides)")
    sp.add_argument("--deck", default="deck.typ", help="deck filename within the workspace")
    sp.add_argument("--port", type=int, default=8765)
    sp.add_argument("--no-open", action="store_true", help="do not auto-open Chrome")

    # pdf
    sp = sub.add_parser("pdf", help="compile the deck to a final PDF (confirm step)")
    sp.add_argument("--dir", default="slides", help="workspace dir name (default: slides)")
    sp.add_argument("--deck", default="deck.typ", help="deck filename within the workspace")
    sp.add_argument("--out", default=None, help="output PDF path (default: build/deck.pdf)")
    sp.add_argument("--no-open", action="store_true", help="do not auto-open the PDF")

    # doctor
    sub.add_parser("doctor", help="check for typst, Chrome, and optional ingest tools")

    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    cmd = args.command

    if cmd == "init":
        from .init import run
        return run(args)
    if cmd == "ingest":
        from .ingest import run
        return run(args)
    if cmd == "image":
        from .images import run
        return run(args)
    if cmd == "preview":
        from .preview import run
        return run(args)
    if cmd == "pdf":
        from .buildpdf import run
        return run(args)
    if cmd == "doctor":
        from .doctor import run
        return run(args)

    return 2


if __name__ == "__main__":
    sys.exit(main())
