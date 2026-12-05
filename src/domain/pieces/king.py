from .piece import Piece, PieceColor, PieceType, Position


class King(Piece):
    def __init__(self, color: PieceColor):
        super().__init__(color, PieceType.KING)
        self.fixed_moves = [
            Position(1, 1),
            Position(1, 0),
            Position(0, 1),
            Position(-1, 1),
            Position(-1, 0),
            Position(-1, -1),
            Position(0, -1),
            Position(1, -1),
        ]

    def get_default_moves(self, position: Position, board) -> list[Position]:
        return self.get_valid_fixed_moves(position, board)

    def get_valid_moves(self, position: Position, board) -> list[Position]:
        """Return legal 1-square king moves plus any legal castling moves."""
        valid_moves = super().get_valid_moves(position, board)
        valid_moves.extend(self._get_castling_moves(position, board))
        return valid_moves

    def _get_castling_moves(self, position: Position, board) -> list[Position]:
        if self.has_moved:
            return []

        home_y = 0 if self._color == PieceColor.WHITE else 7
        if position.x != 4 or position.y != home_y:
            return []

        if board.is_king_in_check(self._color):
            return []

        castling_moves = []
        if self._can_castle_side(position, board, rook_x=7, step_x=1, empty_xs=(5, 6)):
            castling_moves.append(Position(6, home_y))
        if self._can_castle_side(position, board, rook_x=0, step_x=-1, empty_xs=(1, 2, 3)):
            castling_moves.append(Position(2, home_y))

        return castling_moves

    def _can_castle_side(
        self,
        king_pos: Position,
        board,
        rook_x: int,
        step_x: int,
        empty_xs: tuple[int, ...],
    ) -> bool:
        rook = board.get_piece(Position(rook_x, king_pos.y))
        if (
            rook is None
            or rook.get_type() != PieceType.ROOK
            or rook.get_color() != self._color
            or rook.has_moved
        ):
            return False

        if any(board.get_piece(Position(x, king_pos.y)) is not None for x in empty_xs):
            return False

        # King cannot pass through or end on an attacked square
        for offset in (1, 2):
            step_pos = Position(king_pos.x + step_x * offset, king_pos.y)
            board_copy = board.copy()
            board_copy.move_piece(king_pos, step_pos)
            if board_copy.is_king_in_check(self._color):
                return False

        return True
