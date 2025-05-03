from .piece import Piece, Position, PieceType

class Queen(Piece):

    def __init__(self, color):
        super().__init__(color, PieceType.QUEEN)
        self.value = 9
        self.indice = 4

    def __str__(self):
        if self._color == 2:
            return ' ♕ '
        if self._color == 1:
            return ' ♛ '

    def get_valid_moves(self, position: Position) -> list:
        moves = [
            Position(0, 1),
            Position(0, -1),
            Position(1, 0),
            Position(-1, 0),
            Position(1, 1),
            Position(1, -1),
            Position(-1, 1),
            Position(-1, -1)
        ]

        futur_positions = []
        for vector in moves:
            futur_position = position + vector
            while futur_position.is_in_board():
                futur_positions.append(futur_position)
                futur_position += vector

        return futur_positions