"""Shared path resolution and small utilities."""
from __future__ import annotations

import os
import re


def plugin_root() -> str:
    """Absolute path to the plugin root.

    Prefers $CLAUDE_PLUGIN_ROOT (set by Claude Code), else derives it from this
    file's location (PLUGIN_ROOT/tsb_cli/util.py).
    """
    env = os.environ.get("CLAUDE_PLUGIN_ROOT")
    if env:
        return os.path.abspath(env)
    return os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def project_dir() -> str:
    """Absolute path to the user's project (where the deck lives)."""
    env = os.environ.get("CLAUDE_PROJECT_DIR")
    if env:
        return os.path.abspath(env)
    return os.path.abspath(os.getcwd())


def slides_dir(dir_arg: str | None = None) -> str:
    """Resolve the working `slides/` workspace inside the project."""
    name = dir_arg or "slides"
    if os.path.isabs(name):
        return name
    return os.path.join(project_dir(), name)


def assets_dir() -> str:
    """Bundled Typst assets shipped with the plugin."""
    return os.path.join(plugin_root(), "assets")


def natural_key(s: str):
    """Sort key that orders embedded numbers naturally (page-2 < page-10)."""
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", s)]


def ensure_dir(path: str) -> str:
    os.makedirs(path, exist_ok=True)
    return path
