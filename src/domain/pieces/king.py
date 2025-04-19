from .piece import Piece
from board import Board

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

    def check_moves(self, board: Board, position):
        '''check for the casl
        (x, y)
        '''
        futur_posi = [(position[0]+1,position[1]+1),
                       (position[0],position[1]+1),
                       (position[0]-1,position[1]+1),
                       (position[0]-1,position[1]),
                       (position[0]-1,position[1]-1),
                       (position[0],position[1]-1),
                       (position[0]+1,position[1]-1),
                       (position[0]+1,position[1])
                       ]
        self.positions = []
        for posi in futur_posi:
            if posi[0] not in range(8) or posi[1] not in range(8):
                continue
            if board[7-posi[1]][posi[0]] is None:
                self.positions.append(posi)
                continue
            if board[7-posi[1]][posi[0]].color == self.color:
                continue
            self.positions.append(posi)

        all_other_posi = []
        for i, line in enumerate(board):
            for j, case in enumerate(line):
                if case is None:
                    continue
                if isinstance(case, King):
                    continue
                if case.color != self.color:
                    all_other_posi += case.check_moves(board, (j, 7-i))

        real_posi = []
        for posi in self.positions:
            if posi not in all_other_posi:
                real_posi.append(posi)
                continue
            if board[7-posi[1]][posi[0]] is None:
                continue
            if board[7-posi[1]][posi[0]].color != self.color:
                real_posi.append(posi)
                continue
        
        return real_posi