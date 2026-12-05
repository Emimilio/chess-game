from .piece import Piece, PieceColor, PieceType, Position


class Knight(Piece):
    def __init__(self, color: PieceColor):
        super().__init__(color, PieceType.KNIGHT)
        self.fixed_moves = [
            Position(2, 1),
            Position(2, -1),
            Position(-2, 1),
            Position(-2, -1),
            Position(1, 2),
            Position(-1, 2),
            Position(1, -2),
            Position(-1, -2),
        ]

    def get_default_moves(self, position: Position, board) -> list[Position]:
        return self.get_valid_fixed_moves(position, board)
