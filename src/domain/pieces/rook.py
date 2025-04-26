from .piece import Piece

class Rook(Piece):
    def __init__(self, color):
        super().__init__(color)
        self.value = 5
        self.indice = 3

    def __str__(self):
        if self._color == 2:
            return ' ♖ '
        if self._color == 1:
            return ' ♜ '

    def get_valid_moves(self, position):

        top = [
            (position[0], position[1]+1),
            (position[0], position[1]+2),
            (position[0], position[1]+3),
            (position[0], position[1]+4),
            (position[0], position[1]+5),
            (position[0], position[1]+6),
            (position[0], position[1]+7)
        ]

        bot = [
            (position[0], position[1]-1),
            (position[0], position[1]-2),
            (position[0], position[1]-3),
            (position[0], position[1]-4),
            (position[0], position[1]-5),
            (position[0], position[1]-6),
            (position[0], position[1]-7)
        ]

        right = [
            (position[0]+1, position[1]),
            (position[0]+2, position[1]),
            (position[0]+3, position[1]),
            (position[0]+4, position[1]),
            (position[0]+5, position[1]),
            (position[0]+6, position[1]),
            (position[0]+7, position[1])
        ]

        left = [
            (position[0]-1, position[1]),
            (position[0]-2, position[1]),
            (position[0]-3, position[1]),
            (position[0]-4, position[1]),
            (position[0]-5, position[1]),
            (position[0]-6, position[1]),
            (position[0]-7, position[1])
        ]

        futur_positions = []
        moves = top + bot + right + left
        for pos in moves:
            if pos[0] > 0 and pos[1] > 0 and pos[0] < 8 and pos[1] < 8:
                futur_positions.append(pos)
        return futur_positions