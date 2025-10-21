from .piece import Piece, Position, PieceType

class Knight(Piece):

    def __init__(self, color):
        super().__init__(color, PieceType.KNIGHT)
        self.value = 3
        self.indice = 1

    def get_valid_moves(self, position: Position, board) -> list:
        futur_posi = [
            Position(2, 1),
            Position(2, -1),
            Position(-2, 1),
            Position(-2, -1),
            Position(1, 2),
            Position(-1, 2),
            Position(1, -2),
            Position(-1, -2)
        ]
        
        futur_positions = []
        for vector in futur_posi:
            futur_position = position + vector
            if futur_position.is_in_board():
                piece = board.get_piece(futur_position)

                if piece is None:
                    futur_positions.append(futur_position)
                elif piece.get_color() != self.get_color():
                    futur_positions.append(futur_position)

        return futur_positions