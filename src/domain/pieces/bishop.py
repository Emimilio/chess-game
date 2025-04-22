from .piece import Piece

class Bishop(Piece):

    def __init__(self, color):
        super().__init__(color)
        self.value = 3
        self.indice = 2

    def __str__(self):
        if self._color == 2:
            return ' ♗ '
        if self._color == 1:
            return ' ♝ '

    def get_valid_moves(self, position):
        """
        find number of case available
        on the right on the left on top and under

        then find list for the 4 diagonals
        """
        top_R = [
            (position[0]+1, position[1]+1),
            (position[0]+2, position[1]+2),
            (position[0]+3, position[1]+3),
            (position[0]+4, position[1]+4),
            (position[0]+5, position[1]+5),
            (position[0]+6, position[1]+6),
            (position[0]+7, position[1]+7)
        ]
        top_L = [
            (position[0]-1, position[1]+1),
            (position[0]-2, position[1]+2),
            (position[0]-3, position[1]+3),
            (position[0]-4, position[1]+4),
            (position[0]-5, position[1]+5),
            (position[0]-6, position[1]+6),
            (position[0]-7, position[1]+7)
        ]
        bot_L = [
            (position[0]-1, position[1]-1),
            (position[0]-2, position[1]-2),
            (position[0]-3, position[1]-3),
            (position[0]-4, position[1]-4),
            (position[0]-5, position[1]-5),
            (position[0]-6, position[1]-6),
            (position[0]-7, position[1]-7)
        ]
        bot_R = [
            (position[0]+1, position[1]-1),
            (position[0]+2, position[1]-2),
            (position[0]+3, position[1]-3),
            (position[0]+4, position[1]-4),
            (position[0]+5, position[1]-5),
            (position[0]+6, position[1]-6),
            (position[0]+7, position[1]-7)
        ]

        futur_positions = []
        moves = top_L + top_R + bot_L + bot_R
        for pos in moves:
            if pos[0] > 0 and pos[1] > 0 and pos[0] < 8 and pos[1] < 8:
                futur_positions.append(pos)
                

        return futur_positions