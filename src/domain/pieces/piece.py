
chess_piece_values = {
    1: ["♟", "♞", "♝", "♜", "♛", "♚"],
    2: ["♙", "♘", "♗", "♖", "♕", "♔"],
}

class Piece:

    def __init__(self, color: str):
        self.color = color