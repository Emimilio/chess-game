from .piece import Piece
from .rook import Rook
from .bishop import Bishop

class Queen(Piece):

    def __init__(self, color):
        super().__init__(color)
        self.value = 9
        self.indice = 4

    def __str__(self):
        if self.color == 2:
            return ' ♕ '
        if self.color == 1:
            return ' ♛ '

    def check_moves(self, plateau, move):
        rook = Rook(self.color)
        bish = Bishop(self.color)
        futur_posi = rook.check_moves(plateau, move) + bish.get_valid_moves(plateau, move)
        return futur_posi