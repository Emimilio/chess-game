
from src.domain.pieces.piece_color import PieceColor
chess_piece_values = {
    1: ["♟", "♞", "♝", "♜", "♛", "♚"],
    2: ["♙", "♘", "♗", "♖", "♕", "♔"],
}

class Piece:

    def __init__(self, color: PieceColor):
        self.color = color

    def get_valide_moves(self, board, position: tuple) -> list:
        """
        Get the valid moves for a piece at position (i, j)
        :param board: the chess board
        :param position: the position (index) of the piece on the boar (i, j)
        """
        pass