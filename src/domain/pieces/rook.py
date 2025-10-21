from .piece import Piece, Position, PieceType


class Rook(Piece):
    def __init__(self, color):
        super().__init__(color, PieceType.ROOK)
        self.value = 5
        self.indice = 3

    def __str__(self):
        if self._color == 2:
            return ' ♖ '
        if self._color == 1:
            return ' ♜ '

    def get_valid_moves(self, position: Position, board) -> list[Position]:

        moves = [
            Position(0, 1),
            Position(0, -1),
            Position(1, 0),
            Position(-1,0)
        ]

        futur_positions = []
        for vector in moves:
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