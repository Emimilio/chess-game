from .piece import Piece

class Knight(Piece):

    def __init__(self, color):
        super().__init__(color)
        self.value = 3
        self.indice = 1

    def __str__(self):
        if self.color == 2:
            return ' ♘ '
        if self.color == 1:
            return ' ♞ '

    def check_moves(self, plateau, move):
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
        futur_posi = [(move[0]+2, move[1]+1),
                       (move[0]+2, move[1]-1),
                       (move[0]-2, move[1]+1),
                       (move[0]-2, move[1]-1),
                       (move[0]+1, move[1]+2),
                       (move[0]-1, move[1]+2),
                       (move[0]+1, move[1]-2),
                       (move[0]-1, move[1]-2)
                       ]
        positions = []
        for posi in futur_posi:
            if posi[0] not in range(8) or posi[1] not in range(8):
                continue
            if plateau[7-posi[1]][posi[0]] is None:
                positions.append(posi)
                continue
            if plateau[7-posi[1]][posi[0]].color == self.color:
                continue
            positions.append(posi)

        return positions