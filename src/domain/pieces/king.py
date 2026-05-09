from .piece import Piece, Position, PieceType

class King(Piece):

    def __init__(self, color):
        super().__init__(color, PieceType.KING)
        self.fixed_moves = [
            Position(1, 1),
            Position(1, 0),
            Position(0, 1),
            Position(-1, 1),
            Position(-1, 0),
            Position(-1, -1),
            Position(0, -1),
            Position(1, -1)
        ]
        self.sliding_moves = []

    def get_default_moves(self, position: Position, board) -> list:
        futur_positions = self.get_valid_fixed_moves(position, board)

        return futur_positions

    def copy(self):
        return King(self.get_color())