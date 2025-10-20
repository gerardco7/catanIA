"""Utility helpers to preview the game board in different renderers."""
from __future__ import annotations

from Board import Board
from renderers import GuiRenderer, TerminalRenderer


def show_terminal(board: Board | None = None) -> None:
    """Render the current board in the terminal."""
    board = board or Board()
    TerminalRenderer(board).print()


def show_gui(board: Board | None = None) -> None:
    """Launch the Tkinter GUI renderer for the given board."""
    board = board or Board()
    GuiRenderer(board).launch()


if __name__ == "__main__":
    show_terminal()
