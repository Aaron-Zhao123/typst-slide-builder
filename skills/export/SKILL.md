---
description: Compile the current Typst deck to a final PDF (the confirm step). Use when the user approves the preview and wants the finished PDF.
argument-hint: "optional output path; default slides/build/deck.pdf"
allowed-tools: ["Bash", "Read"]
---

# typst-slide-builder: export

1. Compile the deck to PDF:
   ```bash
   "${CLAUDE_PLUGIN_ROOT}/bin/tsb" pdf ${ARGUMENTS:+--out "$ARGUMENTS"}
   ```
   This runs `typst compile --root slides/` and opens the resulting PDF.
2. If compilation fails, surface the `typst` error, fix `slides/deck.typ`, and retry.
3. Report the final PDF path (default `slides/build/deck.pdf`).

Note: the PDF is the authoritative output. The Chrome preview is for iteration; the PDF is
what to share/submit.
