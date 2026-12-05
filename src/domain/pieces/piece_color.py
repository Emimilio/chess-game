from enum import Enum


class PieceColor(Enum):
    WHITE = 1
    BLACK = 2

    @staticmethod
    def opposite(piece_color: "PieceColor") -> "PieceColor":
        """Return the opposing player color."""
        return PieceColor.WHITE if piece_color == PieceColor.BLACK else PieceColor.BLACK

    @staticmethod
    def get_oposit_color(piece_color: "PieceColor") -> "PieceColor":
        """Backward-compatible alias for opposite()."""
        return PieceColor.opposite(piece_color)
