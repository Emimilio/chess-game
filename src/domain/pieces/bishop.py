from .piece import Piece, PieceColor, PieceType, Position


class Bishop(Piece):
    def __init__(self, color: PieceColor):
        super().__init__(color, PieceType.BISHOP)
        self.sliding_moves = [
            Position(1, 1),
            Position(1, -1),
            Position(-1, 1),
            Position(-1, -1),
        ]

    def get_default_moves(self, position: Position, board) -> list[Position]:
        return self.get_valid_sliding_moves(position, board)
