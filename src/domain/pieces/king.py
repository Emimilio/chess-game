from .piece import Piece

class King(Piece):

    def __init__(self, color):
        super().__init__(color)
        self.value = 30
        self.indice = 5

    def __str__(self):
        if self._color == 2:
            return ' ♔ '
        if self._color == 1:
            return ' ♚ '

    def get_valid_moves(self, position):
        valid_moves = [
            (position[0]+1,position[1]+1),
            (position[0],position[1]+1),
            (position[0]-1,position[1]+1),
            (position[0]-1,position[1]),
            (position[0]-1,position[1]-1),
            (position[0],position[1]-1),
            (position[0]+1,position[1]-1),
            (position[0]+1,position[1])
        ]
        
        futur_positions = []
        for posi in valid_moves:
            if posi[0] > 0 and posi[1] > 0 and posi[0] < 8 and posi[1] < 8:
                futur_positions.append(posi)

        return futur_positions