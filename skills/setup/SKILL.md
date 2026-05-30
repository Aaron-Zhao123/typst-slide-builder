---
description: One-time setup for typst-slide-builder — install the optional Python dependency (openai, for gpt-image-2) and verify required/optional tools (typst, Chrome, poppler, LibreOffice). Use when the user first installs the plugin or hits a missing-tool error.
allowed-tools: ["Bash", "Read"]
---

# typst-slide-builder: setup

1. **Verify tooling** — run:
   ```bash
   "${CLAUDE_PLUGIN_ROOT}/bin/tsb" doctor
   ```
   Report the result. `typst` is the only hard requirement.

2. **Install the image-gen dependency** (only needed for gpt-image-2):
   ```bash
   python3 -m pip install -r "${CLAUDE_PLUGIN_ROOT}/requirements.txt"
   ```
   If `pip` is externally managed, suggest a venv or `pip install --user openai`.

3. **Optional renderers** — if the user will convert PDFs or PowerPoint and `doctor`
   shows them missing, suggest:
   - `brew install poppler`  (PDF/PPTX → page images + PDF text)
   - `brew install --cask libreoffice`  (PPTX → PDF)
   - `latexmk`/MacTeX is optional (only to render LaTeX sources to pages).

4. Confirm `OPENAI_API_KEY` is set in the environment if the user wants gpt-image-2.
   Without it, Typst-native CeTZ/Fletcher diagrams remain fully available.

Re-run `tsb doctor` at the end and summarize what's ready.
