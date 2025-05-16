from .piece import Piece, Position, PieceType

class Bishop(Piece):

    def __init__(self, color):
        super().__init__(color, PieceType.BISHOP)
        self.value = 3
        self.indice = 2

    def __str__(self):
        if self._color == 2:
            return ' ♗ '
        if self._color == 1:
            return ' ♝ '

    def get_valid_moves(self, position: Position) -> list:
        
        moves = [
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