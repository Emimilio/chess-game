
from .piece_color import PieceColor
from .piece_type import PieceType
from ..position import Position
from abc import ABC, abstractmethod

class Piece(ABC):

    def __init__(self, color: PieceColor, type: PieceType, moves: list):
        self._color = color
        self._type = type
        self._moves = moves

    @abstractmethod
    def get_valid_moves(self, position: Position) -> list:
        """
        Get the valid moves for a piece at a given position
        The vectors are the possible moves for the piece
        :param position: the position (index) of the piece on the board (i, j)
        :param vectors: list of the possible moves for the piece
        """
        pass

    def get_type(self) -> PieceType:
        return self._type
    
    def get_color(self) -> PieceColor:
        return self._color