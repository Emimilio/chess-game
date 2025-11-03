from .piece import Piece, Position, PieceType


class Rook(Piece):
    def __init__(self, color):
        super().__init__(color, PieceType.ROOK)
        self.sliding_moves = [
            Position(0, 1),
            Position(0, -1),
            Position(1, 0),
            Position(-1,0)
        ]

    def get_default_moves(self, position: Position, board) -> list[Position]:
        futur_positions = self.get_valid_sliding_moves(position, board)

        return futur_positions

    def copy(self):
        return Rook(self.get_color())