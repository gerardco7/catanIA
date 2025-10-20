"""Tkinter based GUI renderer for the Settlers of Catan board."""
from __future__ import annotations

import math
import tkinter as tk
from typing import Callable, Dict, List, Optional, Tuple

from GameConstants import ResourceTypes, Structure, value2key

HEX_RADIUS = 60
PADDING = 40

# Pre-computed axial coordinates for a radius-2 Catan layout.
AXIAL_COORDS = [
    (-2, 0), (-1, -1), (0, -2),
    (-2, 1), (-1, 0), (0, -1), (1, -2),
    (-2, 2), (-1, 1), (0, 0), (1, -1), (2, -2),
    (-1, 2), (0, 1), (1, 0), (2, -1),
    (0, 2), (1, 1), (2, 0),
]

RESOURCE_COLOURS: Dict[int, str] = {
    ResourceTypes["BRICK "]: "#cc6633",
    ResourceTypes[" WOOL "]: "#6b8e23",
    ResourceTypes[" ORE  "]: "#708090",
    ResourceTypes["GRAIN "]: "#d2b48c",
    ResourceTypes["LUMBER"]: "#2e8b57",
    ResourceTypes[" NONE "]: "#c2b280",
}

PLAYER_COLOURS = ["#d7263d", "#1b998b", "#2e294e", "#f46036"]


class GuiRenderer:
    """Clickable GUI renderer built with Tkinter."""

    def __init__(
        self,
        board,
        *,
        title: str = "Catan Board",
        on_hex_click: Optional[Callable[[int], None]] = None,
        hex_radius: int = HEX_RADIUS,
    ) -> None:
        self.board = board
        self.title = title
        self.hex_radius = hex_radius
        self.on_hex_click = on_hex_click

        self._root: Optional[tk.Tk] = None
        self._canvas: Optional[tk.Canvas] = None
        self._hex_items: Dict[int, int] = {}
        self._hex_polygons: Dict[int, List[Tuple[float, float]]] = {}
        self._status_var: Optional[tk.StringVar] = None
        self._selected_hex: Optional[int] = None

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def launch(self) -> None:
        """Create the Tk window and start the main loop."""
        self._root = tk.Tk()
        self._root.title(self.title)

        self._status_var = tk.StringVar()

        width, height = self._compute_canvas_size()
        self._canvas = tk.Canvas(self._root, width=width, height=height, bg="#1e1e1e", highlightthickness=0)
        self._canvas.pack(fill=tk.BOTH, expand=True)

        self._status_var.set("Click on a hex to inspect it.")
        status_bar = tk.Label(self._root, textvariable=self._status_var, anchor="w", bg="#2b2b2b", fg="white")
        status_bar.pack(fill=tk.X)

        self._canvas.bind("<Configure>", self._on_resize)
        self._canvas.bind("<Button-1>", self._handle_click)

        self._draw_board()
        self._root.mainloop()

    # ------------------------------------------------------------------
    # Drawing helpers
    # ------------------------------------------------------------------
    def _compute_canvas_size(self) -> Tuple[int, int]:
        width = int((self.hex_radius * math.sqrt(3) * 5) + PADDING * 2)
        height = int((self.hex_radius * 1.5 * 5) + PADDING * 2)
        return width, height

    def _draw_board(self) -> None:
        if self._canvas is None:
            return
        self._canvas.delete("all")
        self._hex_items.clear()
        self._hex_polygons.clear()

        for hex_id, axial in enumerate(AXIAL_COORDS):
            center = self._axial_to_pixel(axial)
            polygon = self._hexagon_points(center)
            fill = RESOURCE_COLOURS.get(self.board.hexagons[hex_id].resource, "#999999")
            outline = "#ffffff" if hex_id != self._selected_hex else "#ffd700"
            polygon_id = self._canvas.create_polygon(
                polygon,
                fill=fill,
                outline=outline,
                width=2,
            )
            self._hex_items[hex_id] = polygon_id
            self._hex_polygons[hex_id] = polygon

            self._draw_hex_contents(hex_id, center)

    def _draw_hex_contents(self, hex_id: int, center: Tuple[float, float]) -> None:
        if self._canvas is None:
            return
        hexagon = self.board.hexagons[hex_id]
        resource = value2key(ResourceTypes, hexagon.resource)
        resource_label = "DESERT" if resource is None or resource.strip() == "NONE" else resource.strip()
        number_label = "" if hexagon.number is None else str(hexagon.number)

        cx, cy = center
        self._canvas.create_text(cx, cy - self.hex_radius * 0.45, text=resource_label, fill="white", font=("Helvetica", 12, "bold"))
        if number_label:
            self._canvas.create_oval(
                cx - 18,
                cy - 18,
                cx + 18,
                cy + 18,
                fill="#f0e68c",
                outline="#333",
                width=2,
            )
            self._canvas.create_text(cx, cy, text=number_label, font=("Helvetica", 14, "bold"))

        tokens = self._collect_tokens(hex_id)
        offsets = self._token_offsets()
        for idx, token in enumerate(tokens):
            ox, oy = offsets[idx]
            self._canvas.create_text(cx + ox, cy + oy, text=token[0], fill=token[1], font=("Helvetica", 10, "bold"))

    def _collect_tokens(self, hex_id: int) -> List[Tuple[str, str]]:
        tokens: List[Tuple[str, str]] = []
        hexagon = self.board.hexagons[hex_id]
        for tile_stub in hexagon.tiles:
            tile = self.board.getTile(tile_stub.x, tile_stub.y)
            tokens.append(self._token_for_tile(tile))
        while len(tokens) < 6:
            tokens.append(("", "white"))
        return tokens

    def _token_for_tile(self, tile) -> Tuple[str, str]:
        if tile is None or tile.isWater() or tile.structure == Structure["NONE"]:
            return ("", "white")
        colour = PLAYER_COLOURS[tile.player % len(PLAYER_COLOURS)] if tile.player is not None else "white"
        if tile.structure == Structure["ROAD"]:
            label = f"R{tile.player}"
        elif tile.structure == Structure["SETTLEMENT"]:
            label = f"S{tile.player}"
        elif tile.structure == Structure["CITY"]:
            label = f"C{tile.player}"
        else:
            label = "?"
        return (label, colour)

    def _token_offsets(self) -> List[Tuple[float, float]]:
        r = self.hex_radius * 0.7
        angles = [150, 90, 30, -30, -90, -150]
        return [
            (
                r * math.cos(math.radians(angle)),
                r * math.sin(math.radians(angle)),
            )
            for angle in angles
        ]

    def _axial_to_pixel(self, axial: Tuple[int, int]) -> Tuple[float, float]:
        q, r = axial
        x = self.hex_radius * math.sqrt(3) * (q + r / 2) + PADDING + self.hex_radius * 2
        y = self.hex_radius * 1.5 * r + PADDING + self.hex_radius
        return x, y

    def _hexagon_points(self, center: Tuple[float, float]) -> List[float]:
        cx, cy = center
        points: List[float] = []
        for i in range(6):
            angle_deg = 60 * i - 30
            angle_rad = math.radians(angle_deg)
            points.extend(
                [
                    cx + self.hex_radius * math.cos(angle_rad),
                    cy + self.hex_radius * math.sin(angle_rad),
                ]
            )
        return points

    # ------------------------------------------------------------------
    # Events
    # ------------------------------------------------------------------
    def _on_resize(self, event) -> None:
        if self._canvas is None:
            return
        # Adjust the scaling factor based on the new height.
        new_radius = min(event.width / (math.sqrt(3) * 5), event.height / (1.5 * 5))
        self.hex_radius = max(30, int(new_radius))
        self._draw_board()

    def _handle_click(self, event) -> None:
        clicked_hex = self._hex_at_point(event.x, event.y)
        if clicked_hex is None:
            return
        self._selected_hex = clicked_hex
        self._draw_board()
        hexagon = self.board.hexagons[clicked_hex]
        resource = value2key(ResourceTypes, hexagon.resource)
        resource_label = "Desert" if resource is None or resource.strip() == "NONE" else resource.strip().title()
        number_label = "-" if hexagon.number is None else str(hexagon.number)
        structures = ", ".join(label for label, _ in self._collect_tokens(clicked_hex) if label)
        if not structures:
            structures = "No structures yet"
        if self._status_var is not None:
            self._status_var.set(f"Hex {clicked_hex}: {resource_label} (token {number_label}) | {structures}")
        if self.on_hex_click:
            self.on_hex_click(clicked_hex)

    def _hex_at_point(self, x: float, y: float) -> Optional[int]:
        for hex_id, polygon in self._hex_polygons.items():
            if _point_in_polygon(x, y, polygon):
                return hex_id
        return None


def _point_in_polygon(x: float, y: float, polygon: List[float]) -> bool:
    points = list(zip(polygon[::2], polygon[1::2]))
    inside = False
    j = len(points) - 1
    for i, point in enumerate(points):
        xi, yi = point
        xj, yj = points[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-9) + xi):
            inside = not inside
        j = i
    return inside
