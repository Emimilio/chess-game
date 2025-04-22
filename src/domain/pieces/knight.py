from .piece import Piece

class Knight(Piece):

    def __init__(self, color):
        super().__init__(color)
        self.value = 3
        self.indice = 1

    def __str__(self):
        if self._color == 2:
            return ' ♘ '
        if self._color == 1:
            return ' ♞ '

    def get_valid_moves(self, position):
        """
        move = piece_position
        (x, y)
        8 valid moves
        1: y+2, x+1
        2: y+2, x-1
        3: y-2, x+1
        4: (y-2, x-1)
        5: (y+1, x+2)
        6: (y-1, x+2)
        7: (y+1, x-2)
        8: (y-1, x-2)

        as long as y+2 or x+2 are in [0, 1, 2, 3, 4, 5, 6, 7]
        """
        futur_posi = [
            (position[0]+2, position[1]+1),
            (position[0]+2, position[1]-1),
            (position[0]-2, position[1]+1),
            (position[0]-2, position[1]-1),
            (position[0]+1, position[1]+2),
            (position[0]-1, position[1]+2),
            (position[0]+1, position[1]-2),
            (position[0]-1, position[1]-2)
        ]
        
        futur_positions = []
        for pos in futur_posi:
            if pos[0] > 0 and pos[1] > 0 and pos[0] < 8 and pos[1] < 8:
                futur_positions.append(pos)

        return futur_positions