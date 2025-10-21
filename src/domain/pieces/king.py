from .piece import Piece, Position, PieceType

class King(Piece):

    def __init__(self, color):
        super().__init__(color, PieceType.KING)
        self.value = 30
        self.indice = 5

    def get_valid_moves(self, position: Position, board) -> list:
        
        moves = [
            Position(1, 1),
            Position(1, 0),
            Position(0, 1),
            Position(-1, 1),
            Position(-1, 0),
            Position(-1, -1),
            Position(0, -1),
            Position(1, -1)
        ]

        futur_positions = []
        for vector in moves:
            futur_position = position + vector
            if futur_position.is_in_board():
                piece = board.get_piece(futur_position)

                if piece is None:
                    futur_positions.append(futur_position)
                elif piece.get_color() != self.get_color():
                    futur_positions.append(futur_position)

        return futur_positions