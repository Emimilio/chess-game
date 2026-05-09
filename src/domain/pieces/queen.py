from .piece import Piece, Position, PieceType

class Queen(Piece):

    def __init__(self, color):
        super().__init__(color, PieceType.QUEEN)
        self.sliding_moves = [
            Position(0, 1),
            Position(0, -1),
            Position(1, 0),
            Position(-1, 0),
            Position(1, 1),
            Position(1, -1),
            Position(-1, 1),
            Position(-1, -1)
        ]

    def get_default_moves(self, position: Position, board) -> list:
        futur_positions = self.get_valid_sliding_moves(position, board)

        return futur_positions

    def copy(self):
        return Queen(self.get_color())