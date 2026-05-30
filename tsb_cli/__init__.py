"""typst-slide-builder bundled CLI (`tsb`).

Pure-stdlib except the optional `openai` dependency, which is lazy-imported
only by the `image` command. Everything else (init/ingest/preview/pdf) runs
with no third-party packages installed.
"""

__version__ = "0.1.0"
