from .piece import Piece, PieceColor, PieceType, Position


class Rook(Piece):
    def __init__(self, color: PieceColor):
        super().__init__(color, PieceType.ROOK)
        self.sliding_moves = [
            Position(0, 1),
            Position(0, -1),
            Position(1, 0),
            Position(-1, 0),
        ]

    def get_default_moves(self, position: Position, board) -> list[Position]:
        return self.get_valid_sliding_moves(position, board)
