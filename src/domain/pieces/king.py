from .piece import Piece

class King(Piece):

    def __init__(self, color):
        super().__init__(color)
        self.value = 30
        self.indice = 5

    def __str__(self):
        if self.color == 2:
            return ' ♔ '
        if self.color == 1:
            return ' ♚ '

    def check_moves(self, plateau, move):
        '''check for the casl
        (x, y)
        '''
        futur_posi = [(move[0]+1,move[1]+1),
                       (move[0],move[1]+1),
                       (move[0]-1,move[1]+1),
                       (move[0]-1,move[1]),
                       (move[0]-1,move[1]-1),
                       (move[0],move[1]-1),
                       (move[0]+1,move[1]-1),
                       (move[0]+1,move[1])
                       ]
        self.positions = []
        for posi in futur_posi:
            if posi[0] not in range(8) or posi[1] not in range(8):
                continue
            if plateau[7-posi[1]][posi[0]] is None:
                self.positions.append(posi)
                continue
            if plateau[7-posi[1]][posi[0]].color == self.color:
                continue
            self.positions.append(posi)

        all_other_posi = []
        for i, line in enumerate(plateau):
            for j, case in enumerate(line):
                if case is None:
                    continue
                if isinstance(case, King):
                    continue
                if case.color != self.color:
                    all_other_posi += case.check_moves(plateau, (j, 7-i))

        real_posi = []
        for posi in self.positions:
            if posi not in all_other_posi:
                real_posi.append(posi)
                continue
            if plateau[7-posi[1]][posi[0]] is None:
                continue
            if plateau[7-posi[1]][posi[0]].color != self.color:
                real_posi.append(posi)
                continue
        
        return real_posi