from enum import Enum

class PieceColor(Enum):
    WHITE = 1
    BLACK = 2

    @staticmethod
    def get_oposit_color(piece_color):

        if piece_color == PieceColor.BLACK:
            return PieceColor.WHITE
        else:
            return PieceColor.BLACK