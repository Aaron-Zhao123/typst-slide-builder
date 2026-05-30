---
description: Convert existing slides or documents (LaTeX/Beamer, PDF, PowerPoint .pptx, or images) into an editable Typst deck. Use when the user has material they want re-created or modernized as Typst slides.
argument-hint: "path(s) to the source material to convert"
allowed-tools: ["*"]
---

# typst-slide-builder: convert

Convert the given material into an editable Typst deck under `slides/`.

Source(s): **$ARGUMENTS**

1. Ensure the workspace exists: `${CLAUDE_PLUGIN_ROOT}/bin/tsb init`.
2. Normalize the inputs:
   `${CLAUDE_PLUGIN_ROOT}/bin/tsb ingest --src $ARGUMENTS`.
3. Inspect `slides/build/manifest.json`, then **Read the rendered page PNGs**
   (`slides/build/rendered/*.png`) to see the original layout/structure, plus the
   extracted text (`slides/build/extracted/*.txt`). For images/LaTeX, Read the
   sources directly.
4. Recreate the content as Typst in `slides/deck.typ`, slide-for-slide where it makes
   sense, using `theme.typ` helpers. Faithfully carry over headings, bullets, and
   structure; redraw diagrams with `diagrams.typ` (CeTZ/Fletcher) rather than
   embedding blurry screenshots. Reuse extracted figures/logos from
   `slides/build/media/` by copying into `slides/assets/`.
5. Start/refresh the live preview (`${CLAUDE_PLUGIN_ROOT}/bin/tsb preview`,
   run_in_background) and show the user.
6. Ask what to refine; iterate. Export with the `export` skill when approved.

Tip: if a source slide is mostly a photo/illustration, keep it as an image
(`img-slide`); if it's a structured diagram, redraw it natively for crisp output.
