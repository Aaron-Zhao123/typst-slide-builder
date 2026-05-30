---
description: Start (or restart) the live-reloading slide preview in Google Chrome and run the feedback loop. The preview recompiles the Typst deck on every save and auto-reloads the browser. Use when the user wants to see the deck, preview changes live, or iterate on feedback.
argument-hint: "optional port, default 8765"
allowed-tools: ["*"]
---

# typst-slide-builder: preview

1. Make sure the deck exists (`slides/deck.typ`); if not, run `${CLAUDE_PLUGIN_ROOT}/bin/tsb init`.
2. Start the live preview **in the background** so it stays up for the session:
   ```bash
   "${CLAUDE_PLUGIN_ROOT}/bin/tsb" preview ${ARGUMENTS:+--port $ARGUMENTS}
   ```
   Launch it with run_in_background. It runs `typst watch` → per-page SVG and serves a
   self-refreshing deck viewer at http://127.0.0.1:8765/ (opens Chrome automatically).
3. Tell the user the preview is live and **edits to `slides/deck.typ` reload Chrome
   automatically**. If a compile error appears (the browser shows "No pages yet"), check
   the background task output for `[typst]` errors and fix `deck.typ`.
4. Run the feedback loop: ask what to change → edit `deck.typ` → it reloads → repeat.
5. When the user is happy, hand off to the `export` skill to produce the PDF.

Only one preview needs to run at a time; if it's already running, just point the user to
the URL instead of starting another.
