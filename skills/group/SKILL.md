---
description: Curate and assemble a deck by selectively picking from MULTIPLE sources — e.g. choose specific slides from several decks, or specific images/figures from a folder — and merge the chosen pieces into one cohesive Typst deck. Use when the user wants to compose from many materials, not convert just one.
argument-hint: "path(s) to the pool of materials to choose from"
allowed-tools: ["*"]
---

# typst-slide-builder: group (curate / compose)

Build one cohesive deck by selecting from a pool of materials.

Material pool: **$ARGUMENTS**

1. `${CLAUDE_PLUGIN_ROOT}/bin/tsb init` (if needed).
2. Normalize everything: `${CLAUDE_PLUGIN_ROOT}/bin/tsb ingest --src $ARGUMENTS`.
3. Read `slides/build/manifest.json` and the rendered pages / images so you can see
   what's available. **Present the user an indexed inventory** — list candidate slides
   (by source + page thumbnail reference) and candidate images/figures.
4. Use AskUserQuestion (or a direct prompt) to let the user **select** which slides and
   which images/figures to include, and the desired order. Offer a sensible default
   selection + ordering if they want you to choose.
5. Assemble `slides/deck.typ` from the chosen pieces: rebuild selected slides as native
   Typst (don't just paste screenshots), place selected images via `img-slide`/`#image`,
   and add light connective slides (section dividers, a title) so the merged deck flows.
   Normalize styling so mixed sources look like one deck (single theme).
6. Live preview (`${CLAUDE_PLUGIN_ROOT}/bin/tsb preview`, run_in_background); loop on
   feedback; export via the `export` skill on approval.
