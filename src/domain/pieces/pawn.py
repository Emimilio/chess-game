
from .piece import Piece

class Pawn(Piece):

    def __init__(self, color):
        super().__init__(color)
        self.value = 1
        self.indice = 0
        
    
    def __str__(self):
        if self.color == 2:
            return ' ♙ '
        if self.color == 1:
            return ' ♟ '
    
    def check_moves(self, plateau, move):
        if self.color == 1:
            futur_posi = [(move[0], move[1]+1)]
            eat_other = [(move[0]+1, move[1]+1), (move[0]-1, move[1]+1)]
            if move[1] == 1:
                futur_posi.append((move[0], move[1]+2))
        else:
            futur_posi = [(move[0], move[1]-1)]
            eat_other = [(move[0]-1, move[1]-1), (move[0]+1, move[1]-1)]
            if move[1] == 6:
                futur_posi.append((move[0], move[1]-2))

        positions = []
        for posi in futur_posi:
            if posi[1] not in [0, 1, 2, 3, 4, 5, 6, 7]:
                continue
            if plateau[7-posi[1]][posi[0]] is None:
                positions.append(posi)
                continue
            if plateau[7-posi[1]][posi[0]].color == self.color:
                continue

        for posi in eat_other:
            if posi[1] not in range(8) or posi[0] not in range(8):
                continue
            if plateau[7-posi[1]][posi[0]] is None:
                continue
            if plateau[7-posi[1]][posi[0]].color == self.color:
                continue
            positions.append(posi)

        return positions