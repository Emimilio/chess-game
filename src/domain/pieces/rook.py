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

    def check_moves(self, plateau, move):

        top = [
            (move[0], move[1]+1),
            (move[0], move[1]+2),
            (move[0], move[1]+3),
            (move[0], move[1]+4),
            (move[0], move[1]+5),
            (move[0], move[1]+6),
            (move[0], move[1]+7)
        ]

        bot = [
            (move[0], move[1]-1),
            (move[0], move[1]-2),
            (move[0], move[1]-3),
            (move[0], move[1]-4),
            (move[0], move[1]-5),
            (move[0], move[1]-6),
            (move[0], move[1]-7)
        ]

        right = [
            (move[0]+1, move[1]),
            (move[0]+2, move[1]),
            (move[0]+3, move[1]),
            (move[0]+4, move[1]),
            (move[0]+5, move[1]),
            (move[0]+6, move[1]),
            (move[0]+7, move[1])
        ]

        left = [
            (move[0]-1, move[1]),
            (move[0]-2, move[1]),
            (move[0]-3, move[1]),
            (move[0]-4, move[1]),
            (move[0]-5, move[1]),
            (move[0]-6, move[1]),
            (move[0]-7, move[1])
        ]

        futur_positions = []
        moves = top + bot + right + left
        for pos in moves:
            if pos[0] > 0 and pos[1] > 0 and pos[0] < 8 and pos[1] < 8:
                futur_positions.append(pos)
        return futur_positions