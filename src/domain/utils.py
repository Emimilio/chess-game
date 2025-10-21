from src.domain import PieceColor, Position


def adapt_moves_to_color(moves: list[Position], color: PieceColor):
    new_moves = []
    if color == PieceColor.BLACK:
        new_moves.append(Position())
        pass