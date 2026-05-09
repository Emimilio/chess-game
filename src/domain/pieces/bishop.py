from .piece import Piece, Position, PieceType

class Bishop(Piece):

    def __init__(self, color):
        super().__init__(color, PieceType.BISHOP)
        self.sliding_moves = [
            Position(1, 1),
            Position(1, -1),
            Position(-1, 1),
            Position(-1, -1)
        ]

    def get_default_moves(self, position: Position, board) -> list:
        futur_positions = self.get_valid_sliding_moves(position, board)

        return futur_positions

    def copy(self):
        return Bishop(self.get_color())
