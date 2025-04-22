from .piece import Piece
from .rook import Rook
from .bishop import Bishop

class Queen(Piece):

    def __init__(self, color):
        super().__init__(color)
        self.value = 9
        self.indice = 4

    def __str__(self):
        if self._color == 2:
            return ' ♕ '
        if self._color == 1:
            return ' ♛ '

    def check_moves(self, move):
        rook = Rook(self._color)
        bish = Bishop(self._color)
        return []