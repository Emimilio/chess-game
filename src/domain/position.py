from __future__ import annotations

BOARD_SIZE = 8


class Position:
    """Represents a board square in (x, y) chess coordinates and (i, j) grid indices."""

    def __init__(self, x: int, y: int):
        self.i = BOARD_SIZE - y - 1
        self.j = x
        self.x = x
        self.y = y

    def __add__(self, other: Position) -> Position:
        return Position(self.x + other.x, self.y + other.y)

    def __radd__(self, other: Position) -> Position:
        return Position(self.x + other.x, self.y + other.y)

    def __sub__(self, other: Position) -> Position:
        return Position(self.x - other.x, self.y - other.y)

    def __rsub__(self, other: Position) -> Position:
        return Position(self.x - other.x, self.y - other.y)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Position):
            return NotImplemented
        return self.x == other.x and self.y == other.y

    def __hash__(self) -> int:
        return hash((self.x, self.y))

    def __repr__(self) -> str:
        return f"Position(x={self.x}, y={self.y})"

    def is_in_board(self) -> bool:
        """Return True if this position lies within the 8x8 board."""
        return 0 <= self.x < BOARD_SIZE and 0 <= self.y < BOARD_SIZE

    @staticmethod
    def invert_positions(positions: list[Position]) -> list[Position]:
        """Flip vertical y-offsets for black pieces."""
        return [Position(pos.x, -pos.y) for pos in positions]

    @staticmethod
    def from_grid(row: int, col: int) -> Position:
        """Convert 0-based GUI (row, col) indices to a chess Position."""
        return Position(col, BOARD_SIZE - row - 1)

    @staticmethod
    def convert_gui_pos_to_chess_position(i: int, j: int) -> Position:
        """Convert 0-based GUI (row, col) indices to a chess Position."""
        return Position.from_grid(i, j)
