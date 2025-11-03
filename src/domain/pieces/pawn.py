
from .piece import Piece, Position, PieceType, PieceColor


class Pawn(Piece):

    def __init__(self, color: PieceColor):
        super().__init__(color, PieceType.PAWN)
        self.fixed_moves = [Position(0, 1)]
        self.eating_moves = [Position(-1, 1), Position(1, 1)]
        self.BLACK_PAWN_ROW_NUMBER = 6
        self.WHITE_PAWN_ROW_NUMBER = 1

    def get_default_moves(self, position: Position, board) -> list:
        moves = self.fixed_moves.copy()

        if self.is_first_move(position):
            moves.append(Position(0, 2))

        if self._color == PieceColor.BLACK:
            moves = Position.invert_positions(moves)

        futur_positions = []
        for vector in moves:
            futur_position = position + vector

            if futur_position.is_in_board():
                piece = board.get_piece(futur_position)

                if piece is None:
                    futur_positions.append(futur_position)

        valid_eating_positions = self.get_valid_eating_moves(position, board)

        return futur_positions + valid_eating_positions

    def get_valid_eating_moves(self, position: Position, board) -> list:
        moves = self.eating_moves.copy()
        valid_eating_positions = []

        if self.get_color() == PieceColor.BLACK:
            moves = Position.invert_positions(moves)

        for vector in moves:
            futur_position = position + vector
            if futur_position.is_in_board():
                piece = board.get_piece(futur_position)

                if piece is not None:
                    if piece.get_color() != self.get_color():
                        valid_eating_positions.append(futur_position)

        return valid_eating_positions

    def is_first_move(self, pawn_position: Position) -> bool:
        print(f"pawn position y : {pawn_position.y}")
        if self.get_color() == PieceColor.BLACK:
            return pawn_position.y == self.BLACK_PAWN_ROW_NUMBER

        else:
            return pawn_position.y == self.WHITE_PAWN_ROW_NUMBER

    def copy(self):
        return Pawn(self.get_color())