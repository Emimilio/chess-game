from .piece import Piece, Position, PieceType

class Knight(Piece):

    def __init__(self, color):
        super().__init__(color, PieceType.KNIGHT)
        self.fixed_moves = [
            Position(2, 1),
            Position(2, -1),
            Position(-2, 1),
            Position(-2, -1),
            Position(1, 2),
            Position(-1, 2),
            Position(1, -2),
            Position(-1, -2)
        ]
        self.sliding_moves = []

    def get_default_moves(self, position: Position, board) -> list:
        futur_positions = self.get_valid_fixed_moves(position, board)

        return futur_positions

    def copy(self):
        return Knight(self.get_color())