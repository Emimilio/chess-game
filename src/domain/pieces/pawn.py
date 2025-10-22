
from .piece import Piece, Position, PieceType, PieceColor


class Pawn(Piece):

    def __init__(self, color: PieceColor):
        super().__init__(color, PieceType.PAWN)
        self._first_move = True
        self._moves = [Position(0, 1)]

    def get_valid_moves(self, position: Position, board) -> list:

        if self._first_move:
            self._moves.append(Position(0, 2))

        if self._color == PieceColor.BLACK:
            self._moves = Position.invert_positions(self._moves)

        futur_positions = []
        for vector in self._moves:
            futur_position = position + vector

            if futur_position.is_in_board():
                piece = board.get_piece(futur_position)

                if piece is None:
                    futur_positions.append(futur_position)


        return futur_positions

