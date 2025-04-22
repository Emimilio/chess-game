
from .piece_color import PieceColor
from .piece_type import PieceType
from ...domain import Position
from abc import ABC, abstractmethod

class Piece(ABC):

    def __init__(self, color: PieceColor, piece_type: PieceType):
        self._color = color
        self._piece_type = piece_type

    @abstractmethod
    def get_valide_moves(self, position: Position) -> list:
        """
        Get the valid moves for a piece at a given position
        The vectors are the possible moves for the piece
        :param position: the position (index) of the piece on the board (i, j)
        :param vectors: list of the possible moves for the piece
        """
        pass

    def get_type(self) -> PieceType:
        return self._piece_type
    
    def get_color(self) -> PieceColor:
        return self._color