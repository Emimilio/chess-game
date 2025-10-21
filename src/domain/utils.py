
from .pieces import PieceColor
from . import Board, Position

def remove_invalid_moves(board: Board, color: PieceColor, futur_positions: list[Position]) -> list[Position]:
    vaild_moves = []
    for futur_position in futur_positions:
        piece = board.get_piece(futur_position)

        if piece is None:
            vaild_moves.append(futur_position)
        elif piece.get_color() != color:
            vaild_moves.append(futur_position)

    return vaild_moves