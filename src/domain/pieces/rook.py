from .piece import Piece

class Rook(Piece):
    def __init__(self, color):
        super().__init__(color)
        self.value = 5
        self.indice = 3

    def __str__(self):
        if self.color == 2:
            return ' ♖ '
        if self.color == 1:
            return ' ♜ '

    def check_moves(self, plateau, move):

        top = [(move[0], move[1]+1),
               (move[0], move[1]+2),
               (move[0], move[1]+3),
               (move[0], move[1]+4),
               (move[0], move[1]+5),
               (move[0], move[1]+6),
               (move[0], move[1]+7)
               ]

        bot = [(move[0], move[1]-1),
               (move[0], move[1]-2),
               (move[0], move[1]-3),
               (move[0], move[1]-4),
               (move[0], move[1]-5),
               (move[0], move[1]-6),
               (move[0], move[1]-7)
               ]

        right = [(move[0]+1, move[1]),
                 (move[0]+2, move[1]),
                 (move[0]+3, move[1]),
                 (move[0]+4, move[1]),
                 (move[0]+5, move[1]),
                 (move[0]+6, move[1]),
                 (move[0]+7, move[1])
                 ]

        left = [(move[0]-1, move[1]),
                (move[0]-2, move[1]),
                (move[0]-3, move[1]),
                (move[0]-4, move[1]),
                (move[0]-5, move[1]),
                (move[0]-6, move[1]),
                (move[0]-7, move[1])
                ]

        positions = []
        for liste in [top, bot, right, left]:
            for posi in liste:
                if posi[0] == move[0] and posi[1] == move[1]:
                    continue
                if posi[0] not in range(8) or posi[1] not in range(8):
                    break
                if plateau[7-posi[1]][posi[0]] is None:
                    positions.append(posi)
                    continue
                if plateau[7-posi[1]][posi[0]].color == self.color:
                    break
                else:
                    positions.append(posi)
                    break

        return positions