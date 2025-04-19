
from src.domain.pieces.piece_color import PieceColor
from ..board import Board
from .piece_type import PieceType

class Piece:

    def __init__(self, color: PieceColor):
        self.color = color

    def get_valide_moves(self, board: Board, position: tuple) -> list:
        """
        Get the valid moves for a piece at position (i, j)
        :param board: the chess board
        :param position: the position (index) of the piece on the boar (i, j)
        """
        pass

    def get_type(self) -> PieceType:
        pass