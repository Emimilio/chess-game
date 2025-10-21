
from .piece import Piece, Position, PieceType, PieceColor


class Pawn(Piece):

    def __init__(self, color: PieceColor):
        super().__init__(color, PieceType.PAWN)
        self.value = 1
        self.indice = 0
        self._first_move = True 

    def get_valid_moves(self, position: Position, board) -> list:
        moves = [Position(0, 1)]

        if self._first_move:
            moves.append(Position(0, 2))

        if self._color == PieceColor.BLACK:
            moves = Position.invert_positions(moves)

        futur_positions = []
        for vector in moves:
            futur_position = position + vector
            if futur_position.is_in_board():
                futur_positions.append(futur_position)
        
        return futur_positions