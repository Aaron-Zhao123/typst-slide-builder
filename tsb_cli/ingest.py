"""`tsb ingest` — normalize raw materials for the authoring session.

Produces three things Claude Code can reason over:
  * text          -> slides/build/extracted/<name>.txt
  * rendered pages -> slides/build/rendered/<name>-NNN.png   (so the session can SEE layouts)
  * extracted media-> slides/build/media/<name>/<file>       (logos/figures to reuse)
and an index at slides/build/manifest.json.

Supported inputs: PDF, PPTX, LaTeX/Beamer (.tex), images. External renderers
(poppler `pdftoppm`/`pdftotext`, LibreOffice `soffice`) are used when present
and degrade gracefully to text-only / file-listing when absent.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import zipfile

from .platform import have
from .util import ensure_dir, natural_key, slides_dir

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tiff", ".webp", ".svg"}
TEXT_EXTS = {".tex", ".md", ".markdown", ".txt", ".csv", ".bib", ".rst", ".org"}


def classify(path: str) -> str:
    ext = os.path.splitext(path)[1].lower()
    if ext == ".pdf":
        return "pdf"
    if ext == ".pptx":
        return "pptx"
    if ext in (".ppt",):
        return "ppt"
    if ext == ".tex":
        return "latex"
    if ext in IMAGE_EXTS:
        return "image"
    if ext in TEXT_EXTS:
        return "text"
    if ext == ".docx":
        return "doc"
    return "other"


def _collect(paths: list[str]) -> list[str]:
    """Expand dirs into a flat, sorted list of files."""
    files: list[str] = []
    for p in paths:
        p = os.path.abspath(p)
        if os.path.isdir(p):
            for root, _dirs, names in os.walk(p):
                # skip our own output dir if user points --src at the project
                if os.sep + "build" + os.sep in root + os.sep:
                    continue
                for n in names:
                    if n.startswith("."):
                        continue
                    files.append(os.path.join(root, n))
        elif os.path.isfile(p):
            files.append(p)
    return sorted(set(files), key=natural_key)


def _render_pdf(pdf_path: str, out_dir: str, stem: str, dpi: int) -> list[str]:
    """Render a PDF's pages to PNGs via poppler `pdftoppm`. Returns relative paths."""
    if not have("pdftoppm"):
        return []
    ensure_dir(out_dir)
    prefix = os.path.join(out_dir, stem)
    subprocess.run(
        ["pdftoppm", "-png", "-r", str(dpi), pdf_path, prefix],
        check=False, capture_output=True,
    )
    pages = sorted(
        (f for f in os.listdir(out_dir) if f.startswith(stem + "-") and f.endswith(".png")),
        key=natural_key,
    )
    return [os.path.join(out_dir, f) for f in pages]


def _pdf_text(pdf_path: str, out_txt: str) -> bool:
    """Extract text via poppler `pdftotext`, else `pypdf` if installed."""
    if have("pdftotext"):
        r = subprocess.run(["pdftotext", "-layout", pdf_path, out_txt], capture_output=True)
        return r.returncode == 0
    try:
        from pypdf import PdfReader  # type: ignore
        reader = PdfReader(pdf_path)
        with open(out_txt, "w") as fh:
            for i, page in enumerate(reader.pages):
                fh.write(f"\n----- page {i + 1} -----\n")
                fh.write(page.extract_text() or "")
        return True
    except Exception:
        return False


def _pptx_to_pdf(pptx_path: str, tmp_dir: str) -> str | None:
    """Convert PPTX -> PDF via LibreOffice headless. Returns the PDF path or None."""
    if not (have("soffice") or have("libreoffice")):
        return None
    exe = "soffice" if have("soffice") else "libreoffice"
    ensure_dir(tmp_dir)
    subprocess.run(
        [exe, "--headless", "--convert-to", "pdf", "--outdir", tmp_dir, pptx_path],
        check=False, capture_output=True,
    )
    stem = os.path.splitext(os.path.basename(pptx_path))[0]
    out = os.path.join(tmp_dir, stem + ".pdf")
    return out if os.path.exists(out) else None


def _pptx_media(pptx_path: str, media_dir: str) -> list[str]:
    """Pull embedded media (images) out of the .pptx zip."""
    extracted: list[str] = []
    try:
        with zipfile.ZipFile(pptx_path) as z:
            for name in z.namelist():
                if name.startswith("ppt/media/"):
                    ensure_dir(media_dir)
                    target = os.path.join(media_dir, os.path.basename(name))
                    with z.open(name) as s, open(target, "wb") as d:
                        shutil.copyfileobj(s, d)
                    extracted.append(target)
    except Exception:
        pass
    return extracted


def _pptx_text(pptx_path: str, out_txt: str) -> bool:
    try:
        from pptx import Presentation  # type: ignore
        prs = Presentation(pptx_path)
        lines: list[str] = []
        for i, slide in enumerate(prs.slides, 1):
            lines.append(f"\n----- slide {i} -----")
            for shape in slide.shapes:
                if shape.has_text_frame:
                    for para in shape.text_frame.paragraphs:
                        t = "".join(r.text for r in para.runs)
                        if t.strip():
                            lines.append(t)
        with open(out_txt, "w") as fh:
            fh.write("\n".join(lines))
        return True
    except Exception:
        return False


def _read_text(path: str, out_txt: str) -> bool:
    try:
        with open(path, "r", errors="replace") as fh:
            data = fh.read()
        with open(out_txt, "w") as fh:
            fh.write(data)
        return True
    except Exception:
        return False


def _rel(base: str, path: str) -> str:
    try:
        return os.path.relpath(path, base)
    except ValueError:
        return path


def run(args) -> int:
    work = slides_dir(args.dir)
    build = ensure_dir(os.path.join(work, "build"))
    rendered = ensure_dir(os.path.join(build, "rendered"))
    extracted = ensure_dir(os.path.join(build, "extracted"))
    media_root = ensure_dir(os.path.join(build, "media"))
    tmp = ensure_dir(os.path.join(build, "tmp"))

    files = _collect(args.src)
    items = []
    for path in files:
        kind = classify(path)
        stem = os.path.splitext(os.path.basename(path))[0].replace(" ", "_")
        entry = {
            "path": path,
            "type": kind,
            "size": os.path.getsize(path) if os.path.exists(path) else 0,
            "text": None,
            "pages": [],
            "media": [],
            "note": None,
        }

        if kind == "pdf":
            txt = os.path.join(extracted, stem + ".txt")
            if _pdf_text(path, txt):
                entry["text"] = _rel(work, txt)
            pages = _render_pdf(path, rendered, stem, args.dpi)
            entry["pages"] = [_rel(work, p) for p in pages]
            if not pages:
                entry["note"] = "no pdftoppm (poppler): pages not rendered; Read the PDF directly"

        elif kind == "pptx":
            pdf = _pptx_to_pdf(path, tmp)
            if pdf:
                pages = _render_pdf(pdf, rendered, stem, args.dpi)
                entry["pages"] = [_rel(work, p) for p in pages]
                txt = os.path.join(extracted, stem + ".txt")
                if _pdf_text(pdf, txt):
                    entry["text"] = _rel(work, txt)
            else:
                txt = os.path.join(extracted, stem + ".txt")
                if _pptx_text(path, txt):
                    entry["text"] = _rel(work, txt)
                else:
                    entry["note"] = "no LibreOffice/python-pptx: text not extracted"
            media = _pptx_media(path, os.path.join(media_root, stem))
            entry["media"] = [_rel(work, m) for m in media]

        elif kind == "ppt":
            entry["note"] = "legacy .ppt: convert to .pptx/.pdf first (LibreOffice can)"

        elif kind == "latex":
            txt = os.path.join(extracted, stem + ".txt")
            if _read_text(path, txt):
                entry["text"] = _rel(work, txt)
            entry["note"] = "LaTeX source read as text; compile to PDF separately if you want rendered pages"

        elif kind in ("text",):
            txt = os.path.join(extracted, stem + os.path.splitext(path)[1])
            if _read_text(path, txt):
                entry["text"] = _rel(work, txt)

        elif kind == "image":
            dst_dir = ensure_dir(os.path.join(media_root, "_images"))
            dst = os.path.join(dst_dir, os.path.basename(path))
            try:
                shutil.copyfile(path, dst)
                entry["media"] = [_rel(work, dst)]
            except Exception:
                pass
            entry["note"] = "image — Read it directly to view"

        elif kind == "doc":
            entry["note"] = "docx not auto-extracted; convert to PDF or read directly"
        else:
            entry["note"] = "unrecognized type; Read directly if relevant"

        items.append(entry)

    # Clean tmp (LibreOffice intermediate PDFs).
    shutil.rmtree(tmp, ignore_errors=True)

    manifest = {
        "workspace": work,
        "sources": args.src,
        "count": len(items),
        "tools": {
            "pdftoppm": have("pdftoppm"),
            "pdftotext": have("pdftotext"),
            "soffice": have("soffice") or have("libreoffice"),
        },
        "items": items,
    }
    mpath = os.path.join(build, "manifest.json")
    with open(mpath, "w") as fh:
        json.dump(manifest, fh, indent=2)

    # Human summary.
    print(f"Ingested {len(items)} file(s). Manifest: {_rel(work, mpath)}")
    by_type: dict[str, int] = {}
    for it in items:
        by_type[it["type"]] = by_type.get(it["type"], 0) + 1
    for t, n in sorted(by_type.items()):
        print(f"  {t}: {n}")
    npages = sum(len(it["pages"]) for it in items)
    if npages:
        print(f"  rendered pages: {npages} -> {_rel(work, rendered)}")
    if not manifest["tools"]["pdftoppm"]:
        print("  note: install poppler for PDF/PPTX page rendering: brew install poppler")
    if not manifest["tools"]["soffice"]:
        print("  note: install LibreOffice for PPTX: brew install --cask libreoffice")
    return 0
