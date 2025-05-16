from ...domain import PieceType, PieceColor, Piece


class PieceFactory:

    def __init__(self):
        position = (0, 0)
        self.moves = {
            PieceType.PAWN: [
            (0, 1),
            (1, 1),
            (-1, 1),
            ],
            PieceType.KNIGHT: [
            (2, 1),
            (2, -1),
            (-2, 1),
            (-2, -1),
            (1, 2),
            (-1, 2),
            (+1, -2),
            (-1, -2)
            ],
            PieceType.BISHOP: [
            (position[0]+1, position[1]+1),
            (position[0]+2, position[1]+2),
            (position[0]+3, position[1]+3),
            (position[0]+4, position[1]+4),
            (position[0]+5, position[1]+5),
            (position[0]+6, position[1]+6),
            (position[0]+7, position[1]+7),

            (position[0]-1, position[1]+1),
            (position[0]-2, position[1]+2),
            (position[0]-3, position[1]+3),
            (position[0]-4, position[1]+4),
            (position[0]-5, position[1]+5),
            (position[0]-6, position[1]+6),
            (position[0]-7, position[1]+7),

            (position[0]-1, position[1]-1),
            (position[0]-2, position[1]-2),
            (position[0]-3, position[1]-3),
            (position[0]-4, position[1]-4),
            (position[0]-5, position[1]-5),
            (position[0]-6, position[1]-6),
            (position[0]-7, position[1]-7),

            (position[0]+1, position[1]-1),
            (position[0]+2, position[1]-2),
            (position[0]+3, position[1]-3),
            (position[0]+4, position[1]-4),
            (position[0]+5, position[1]-5),
            (position[0]+6, position[1]-6),
            (position[0]+7, position[1]-7)
        ],
            PieceType.ROOK: [
            (position[0], position[1]+1),
            (position[0], position[1]+2),
            (position[0], position[1]+3),
            (position[0], position[1]+4),
            (position[0], position[1]+5),
            (position[0], position[1]+6),
            (position[0], position[1]+7),

            (position[0], position[1]-1),
            (position[0], position[1]-2),
            (position[0], position[1]-3),
            (position[0], position[1]-4),
            (position[0], position[1]-5),
            (position[0], position[1]-6),
            (position[0], position[1]-7),

            (position[0]+1, position[1]),
            (position[0]+2, position[1]),
            (position[0]+3, position[1]),
            (position[0]+4, position[1]),
            (position[0]+5, position[1]),
            (position[0]+6, position[1]),
            (position[0]+7, position[1]),

            (position[0]-1, position[1]),
            (position[0]-2, position[1]),
            (position[0]-3, position[1]),
            (position[0]-4, position[1]),
            (position[0]-5, position[1]),
            (position[0]-6, position[1]),
            (position[0]-7, position[1])
        ],
            PieceType.QUEEN: {
            },
            PieceType.KING: [
                
            ]
        }

    def create_piece(self, piece_color: PieceColor, piece_type: PieceType) -> Piece:
        piece_moves = self.moves.get(piece_type)

        return Piece(piece_color, piece_type, piece_moves)