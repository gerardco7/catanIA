"""Renderer implementations for the Catan environment."""
from __future__ import annotations

from .terminal import TerminalRenderer

__all__ = ["TerminalRenderer", "GuiRenderer"]


def __getattr__(name: str):  # pragma: no cover - simple lazy import shim
    if name == "GuiRenderer":
        from .gui import GuiRenderer

        return GuiRenderer
    raise AttributeError(f"module 'renderers' has no attribute {name!r}")
