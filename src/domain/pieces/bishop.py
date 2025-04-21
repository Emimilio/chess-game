from .piece import Piece

class Bishop(Piece):

    def __init__(self, color):
        super().__init__(color)
        self.value = 3
        self.indice = 2

    def __str__(self):
        if self.color == 2:
            return ' ♗ '
        if self.color == 1:
            return ' ♝ '

    def get_valid_moves(self, plateau, move):
        """
        find number of case available
        on the right on the left on top and under

        then find list for the 4 diagonals
        """
        top_R = [(move[0]+1, move[1]+1),
                 (move[0]+2, move[1]+2),
                 (move[0]+3, move[1]+3),
                 (move[0]+4, move[1]+4),
                 (move[0]+5, move[1]+5),
                 (move[0]+6, move[1]+6),
                 (move[0]+7, move[1]+7)
                 ]
        top_L = [(move[0]-1, move[1]+1),
                 (move[0]-2, move[1]+2),
                 (move[0]-3, move[1]+3),
                 (move[0]-4, move[1]+4),
                 (move[0]-5, move[1]+5),
                 (move[0]-6, move[1]+6),
                 (move[0]-7, move[1]+7)
                 ]
        bot_L = [(move[0]-1, move[1]-1),
                 (move[0]-2, move[1]-2),
                 (move[0]-3, move[1]-3),
                 (move[0]-4, move[1]-4),
                 (move[0]-5, move[1]-5),
                 (move[0]-6, move[1]-6),
                 (move[0]-7, move[1]-7)
                 ]
        bot_R = [(move[0]+1, move[1]-1),
                 (move[0]+2, move[1]-2),
                 (move[0]+3, move[1]-3),
                 (move[0]+4, move[1]-4),
                 (move[0]+5, move[1]-5),
                 (move[0]+6, move[1]-6),
                 (move[0]+7, move[1]-7)
                 ]

        futur_positions = []
        for liste in [top_R, top_L, bot_L, bot_R]:
            for position in liste:
                if position[0] > 0 and position[1] > 0 and position[0] < 8 and position[1] < 8:
                    futur_positions.append(position)
                

        return futur_positions