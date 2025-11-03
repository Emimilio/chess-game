
from .piece_color import PieceColor
from .piece_type import PieceType
from ..position import Position
from abc import ABC, abstractmethod

class Piece(ABC):

    def __init__(self, color: PieceColor, type: PieceType):
        self._color = color
        self._type = type
        self.sliding_moves = []
        self.fixed_moves = []

    @abstractmethod
    def get_valid_moves(self, position: Position, board) -> list:
        """
        Get the valid moves for a piece at a given position
        The vectors are the possible moves for the piece
        :param position: the position (index) of the piece on the board (i, j)
        :param vectors: list of the possible moves for the piece
        """
        pass

    @abstractmethod
    def can_eat_king(self, position: Position, board) -> bool:

        valid_moves = self.get_valid_moves(position, board)
        oponent_color = PieceColor.get_oposit_color(self.get_color())

        oponent_king_position = board.get_piece_position(PieceType.KING, oponent_color)

        return oponent_king_position in valid_moves

    def get_type(self) -> PieceType:
        return self._type
    
    def get_color(self) -> PieceColor:
        return self._color

    def get_valid_fixed_moves(self, position: Position, board) -> list:

        futur_positions = []
        for vector in self.fixed_moves:
            futur_position = position + vector

            if futur_position.is_in_board():
                piece = board.get_piece(futur_position)

                if piece is None:
                    futur_positions.append(futur_position)
                elif piece.get_color() != self.get_color():
                    futur_positions.append(futur_position)

        return futur_positions

    def get_valid_sliding_moves(self, position: Position, board) -> list:

        futur_positions = []
        for vector in self.sliding_moves:
            futur_position = position + vector

            while futur_position.is_in_board():

                piece = board.get_piece(futur_position)

                if piece is None:
                    futur_positions.append(futur_position)
                elif piece.get_color() != self.get_color():
                    futur_positions.append(futur_position)
                    break
                else:
                    break

                futur_position += vector

        return futur_positions

