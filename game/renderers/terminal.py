"""Terminal renderer for the Settlers of Catan board."""
from __future__ import annotations

from typing import List

from GameConstants import COLORS, END_COLOR, ResourceTypes, Structure, value2key


HEX_ROWS = [
    [0, 1, 2],
    [3, 4, 5, 6],
    [7, 8, 9, 10, 11],
    [12, 13, 14, 15],
    [16, 17, 18],
]

ROW_INDENTS = [16, 10, 4, 10, 16]
SPACING = "    "


class TerminalRenderer:
    """Render the current board state using a hex-inspired ASCII layout."""

    def __init__(self, board):
        self.board = board

    def render(self) -> str:
        """Return the multi-line string representing the board."""
        rendered_rows: List[str] = []
        for row_index, hexagon_ids in enumerate(HEX_ROWS):
            hex_lines = [self._render_hexagon(hexagon_id) for hexagon_id in hexagon_ids]
            indent = " " * ROW_INDENTS[row_index]
            for line_index in range(len(hex_lines[0])):
                row_line = indent + SPACING.join(hex_line[line_index] for hex_line in hex_lines)
                rendered_rows.append(row_line)
        return "\n".join(rendered_rows)

    def print(self) -> None:
        """Print the rendered board to stdout."""
        print(self.render())

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------
    def _render_hexagon(self, hexagon_id: int) -> List[str]:
        hexagon = self.board.hexagons[hexagon_id]
        resource_key = value2key(ResourceTypes, hexagon.resource)
        if resource_key is None:
            resource_label = "???"
        else:
            resource_label = resource_key.strip()[:3].upper()
        if resource_label == "NON":
            resource_label = "DES"

        tokens = self._hexagon_tokens(hexagon_id)
        number_label = " " if hexagon.number is None else str(hexagon.number)

        return [
            "  _____  ",
            f" / {resource_label:^5} \\",
            f"/ {tokens[0]} {tokens[1]} {tokens[2]} \\",
            f"\\ {tokens[3]} {tokens[4]} {tokens[5]} /",
            f" \\_{number_label:^5}_/",
        ]

    def _hexagon_tokens(self, hexagon_id: int) -> List[str]:
        tokens: List[str] = []
        hexagon = self.board.hexagons[hexagon_id]
        for tile_stub in hexagon.tiles:
            tile = self.board.getTile(tile_stub.x, tile_stub.y)
            tokens.append(self._format_tile(tile))
        while len(tokens) < 6:
            tokens.append("--")
        return tokens

    def _format_tile(self, tile) -> str:
        if tile is None:
            return "--"
        if tile.isWater():
            return "~~"
        if tile.structure == Structure["NONE"]:
            return "--"
        player_color = ""
        color_reset = ""
        if tile.player is not None and 0 <= tile.player < len(COLORS):
            player_color = COLORS[tile.player]
            color_reset = END_COLOR
        if tile.structure == Structure["ROAD"]:
            token = f"R{tile.player}"
        elif tile.structure == Structure["SETTLEMENT"]:
            token = f"S{tile.player}"
        elif tile.structure == Structure["CITY"]:
            token = f"C{tile.player}"
        else:
            token = "??"
        return f"{player_color}{token}{color_reset}"
