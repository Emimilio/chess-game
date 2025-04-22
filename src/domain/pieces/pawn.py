
from .piece import Piece

class Pawn(Piece):

    def __init__(self, color):
        super().__init__(color)
        self.value = 1
        self.indice = 0
        
    
    def __str__(self):
        if self._color == 2:
            return ' ♙ '
        if self._color == 1:
            return ' ♟ '
    
    def check_moves(self, position):

        moves = [
            (position[0], position[1]+1),
            (position[0]+1, position[1]+1),
            (position[0]-1, position[1]+1),
        ]

        futur_positions = []
        for pos in moves:
            if pos[0] > 0 and pos[1] > 0 and pos[0] < 8 and pos[1] < 8:
                futur_positions.append(pos)

        return futur_positions