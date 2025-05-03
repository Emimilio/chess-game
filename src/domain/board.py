

from .pieces import Pawn, Knight, Bishop, Rook, Queen, King, PieceColor
from .exceptions import ChessError


class Board:
    def __init__(self):
        white = PieceColor.WHITE
        black = PieceColor.BLACK
        self.board = [
            [Rook(black), Knight(black), Bishop(black), Queen(black), King(black), Bishop(black), Knight(black), Rook(black)],
            [Pawn(black), Pawn(black), Pawn(black), Pawn(black), Pawn(black), Pawn(black), Pawn(black), Pawn(black)],
            [None, None, None, None, None, None, None, None],
            [None, None, None, None, None, None, None, None],
            [None, None, None, None, None, None, None, None],
            [None, None, None, None, None, None, None, None],
            [Pawn(white), Pawn(white), Pawn(white), Pawn(white), Pawn(white), Pawn(white), Pawn(white), Pawn(white)],
            [Rook(white), Knight(white), Bishop(white), Queen(white), King(white), Bishop(white), Knight(white), Rook(white)]
        ]

    def __str__(self):
        print('')
        plato = ''
        indice = 8
        for line in self.board:
            indice -= 1
            sortie = f"{indice} |"
            for case in line:
                if case is None:
                    sortie += '   '
                else:
                    sortie += case.__str__()
                sortie += '|'

            plato += f" {sortie}\n   ---------------------------------\n"
        plato += '     a   b   c   d   e   f   g   h\n'
        return plato

    def get_board(self) -> list:
        """
        Get the current state of the board
        :return: list of pieces on the board
        """
        board_state = []
        for line in self.board:
            line_state = []
            for piece in line:
                if piece is None:
                    line_state.append(None)
                else:
                    line_state.append(piece.get_type())
                    
            board_state.append(line_state)

        return board_state
    
    def remove_piece(self, x, y):
        
        piece = self.board[7-y][x]
        self.board[7-y][x] = None
        return piece
    
    def place_piece(self,x ,y , piece):
        if self.board[7-y][x] == None:
            self.board[7-y][x] = piece
        else:
            if self.board[7-y][x].color == piece.color:
                raise ChessError('You are trying to eat one of your own pieces')
            self.board[7-y][x] = piece

    def get_piece(self, i, j):
        """
        Get the valid moves for a piece at position (x, y)
        :param i: index of the row from 0 to 7
        :param j: index of the column from 0 to 7
        """

        if i < 0 or i > 7 or j < 0 or j > 7:
            raise ChessError('Invalid position')
        
        return self.board[7-i][j]
    
    def get_board_state(self) -> list:

        board = []
        for line in self.board:
            board_line = []

            for piece in line:
                if piece is None:
                    board_line.append(None)
                else:
                    board_line.append(piece.get_type())
        
        return board