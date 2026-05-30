"""`tsb doctor` — check required + optional tooling and report status."""
from __future__ import annotations

import os
import shutil
import subprocess

from .platform import have


def _ver(cmd: list[str]) -> str:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True)
        return (r.stdout or r.stderr).strip().splitlines()[0]
    except Exception:
        return ""


def run(_args) -> int:
    print("typst-slide-builder · environment check\n")

    ok = True

    # Required.
    if have("typst"):
        print(f"  [ok]   typst        {_ver(['typst', '--version'])}")
    else:
        ok = False
        print("  [MISS] typst        REQUIRED — install: brew install typst")

    if have("python3"):
        print(f"  [ok]   python3      {_ver(['python3', '--version'])}")

    # Chrome (mac path or PATH).
    chrome_app = "/Applications/Google Chrome.app"
    if os.path.exists(chrome_app) or shutil.which("google-chrome") or shutil.which("chromium"):
        print("  [ok]   Google Chrome found")
    else:
        print("  [warn] Google Chrome not found — preview falls back to default browser")

    # OpenAI (image-gen).
    try:
        import openai  # noqa: F401
        has_openai = True
    except ImportError:
        has_openai = False
    key = bool(os.environ.get("OPENAI_API_KEY"))
    if has_openai and key:
        print("  [ok]   openai pkg + OPENAI_API_KEY  (gpt-image-2 ready)")
    elif has_openai and not key:
        print("  [warn] openai installed but OPENAI_API_KEY unset — image-gen disabled")
    else:
        print("  [warn] openai not installed — image-gen disabled "
              "(pip install -r requirements.txt). CeTZ/Fletcher diagrams still work.")

    # Optional ingest helpers.
    print()
    print("  ingest helpers (optional — degrade gracefully):")
    print(f"    pdftoppm  (PDF/PPTX render) : {'yes' if have('pdftoppm') else 'no  — brew install poppler'}")
    print(f"    pdftotext (PDF text)        : {'yes' if have('pdftotext') else 'no  — brew install poppler'}")
    soffice = have("soffice") or have("libreoffice")
    print(f"    soffice   (PPTX -> PDF)     : {'yes' if soffice else 'no  — brew install --cask libreoffice'}")
    print(f"    latexmk   (LaTeX -> PDF)    : {'yes' if have('latexmk') else 'no  — optional, for rendered TeX pages'}")

    print()
    print("Required tooling OK." if ok else "Missing required tooling (see [MISS] above).")
    return 0 if ok else 1
