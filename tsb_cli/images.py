"""`tsb image` — generate diagrams/illustrations with OpenAI gpt-image-2.

Lazy-imports `openai` so the rest of the CLI runs with zero third-party deps.
Writes a PNG and prints the path. Reports the exact API error on failure
(missing key, org-not-verified, quota) so the session can fall back to
Typst-native CeTZ/Fletcher diagrams.

Prompting tips (from the OpenAI image-gen guide), surfaced in --help:
  * Name the subject, style, composition, palette, and background explicitly.
  * Say "flat vector / isometric / line diagram" etc. for crisp slide art.
  * Use --transparent for logos/icons/diagram overlays.
  * Avoid relying on long text inside the image; label in Typst instead.
"""
from __future__ import annotations

import base64
import os
import sys

from .util import ensure_dir


def _write_b64(b64: str, out: str) -> None:
    ensure_dir(os.path.dirname(os.path.abspath(out)) or ".")
    with open(out, "wb") as fh:
        fh.write(base64.b64decode(b64))


def run(args) -> int:
    try:
        from openai import OpenAI
    except ImportError:
        print(
            "error: the `openai` package is not installed.\n"
            "  Run: pip install -r \"$CLAUDE_PLUGIN_ROOT/requirements.txt\"  (or: pip install openai)\n"
            "  Or use /typst-slide-builder:setup.\n"
            "  Tip: Typst-native CeTZ/Fletcher diagrams need no API and are a full fallback.",
            file=sys.stderr,
        )
        return 1

    if not os.environ.get("OPENAI_API_KEY"):
        print("error: OPENAI_API_KEY is not set in the environment.", file=sys.stderr)
        return 1

    client = OpenAI()

    def _call(background: str | None):
        """Generate or edit; only send `background` when explicitly requested."""
        if args.reference:
            files = [open(p, "rb") for p in args.reference]
            try:
                kw = dict(model=args.model, prompt=args.prompt, size=args.size,
                          image=files if len(files) > 1 else files[0])
                if background:
                    kw["background"] = background
                return client.images.edit(**kw)
            finally:
                for f in files:
                    f.close()
        kw = dict(model=args.model, prompt=args.prompt, size=args.size, quality=args.quality)
        if background:
            kw["background"] = background
        return client.images.generate(**kw)

    want_bg = "transparent" if args.transparent else None
    used_bg = want_bg
    try:
        resp = _call(want_bg)
    except Exception as e:  # noqa: BLE001 — surface the real API message
        msg = str(e)
        # gpt-image-2 (and some models) reject transparent backgrounds — retry opaque.
        if want_bg == "transparent" and "transparent" in msg.lower() and "support" in msg.lower():
            print(f"note: {args.model} does not support transparent backgrounds; "
                  "generating opaque instead.", file=sys.stderr)
            try:
                resp = _call(None)
                used_bg = "auto"
            except Exception as e2:  # noqa: BLE001
                print(f"error: image generation failed: {e2}", file=sys.stderr)
                return 1
        else:
            print(f"error: image generation failed: {msg}", file=sys.stderr)
            if "verif" in msg.lower():
                print(
                    "  gpt-image models require a verified OpenAI organization.\n"
                    "  Verify at https://platform.openai.com/settings/organization/general\n"
                    "  Meanwhile, use Typst-native CeTZ/Fletcher diagrams (no API needed).",
                    file=sys.stderr,
                )
            return 1

    data = resp.data[0]
    b64 = getattr(data, "b64_json", None)
    if not b64:
        print("error: response contained no image data.", file=sys.stderr)
        return 1

    _write_b64(b64, args.out)
    print(f"Wrote {args.out}  (model={args.model}, size={args.size}, background={used_bg or 'auto'})")
    print(f'  Reference it in Typst: #image("assets/{os.path.basename(args.out)}")')
    return 0
