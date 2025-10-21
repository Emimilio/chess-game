from .pieces import Pawn, Knight, Bishop, Rook, Queen, King, PieceColor, Piece
from .exceptions import ChessError
from .position import Position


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

    def get_board(self) -> list:
        """
        Get the current state of the board
        :return: list of pieces on the board
        """
        return self.board

    def remove_piece(self, x, y):
        piece = self.board[7-y][x]
        self.board[7-y][x] = None
        return piece
    
    def place_piece(self, x, y, piece):
        if self.board[7-y][x] == None:
            self.board[7-y][x] = piece
        else:
            if self.board[7-y][x].color == piece.color:
                raise ChessError('You are trying to eat one of your own pieces')
            self.board[7-y][x] = piece

    def get_piece(self, position: Position) -> Piece:
        """
        Get the valid moves for a piece at position (x, y)
        :param position:
        """
        if not position.is_in_board():
            raise ChessError(f"Invalid position trying to get piece at position ({position.x}, {position.y})")

        return self.board[position.i][position.j]

    def get_valid_moves(self, position: Position) -> list:
        piece = self.get_piece(position)
        if piece is None:
            return []

        return piece.get_valid_moves(position, self)

