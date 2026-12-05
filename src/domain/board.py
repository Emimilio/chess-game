from .exceptions import ChessError
from .pieces import Bishop, King, Knight, Pawn, Piece, PieceColor, PieceType, Queen, Rook
from .position import Position


class Board:
    """Represents the 8x8 chess board and special board-level move rules."""

    def __init__(self):
        self.en_passant_target: Position | None = None
        self.board: list[list[Piece | None]] = self._build_initial_grid()

    @staticmethod
    def _build_initial_grid() -> list[list[Piece | None]]:
        white = PieceColor.WHITE
        black = PieceColor.BLACK
        back_rank = [Rook, Knight, Bishop, Queen, King, Bishop, Knight, Rook]

        return [
            [piece_cls(black) for piece_cls in back_rank],
            [Pawn(black) for _ in range(8)],
            [None] * 8,
            [None] * 8,
            [None] * 8,
            [None] * 8,
            [Pawn(white) for _ in range(8)],
            [piece_cls(white) for piece_cls in back_rank],
        ]

    def get_board(self) -> list[list[Piece | None]]:
        """Return the 8x8 matrix of pieces."""
        return self.board

    def move_piece(self, start_position: Position, end_position: Position) -> Piece | None:
        """Move a piece from start_position to end_position and return any captured piece."""
        moving_piece = self.board[start_position.i][start_position.j]
        captured_piece = self.board[end_position.i][end_position.j]

        if (
            moving_piece is not None
            and moving_piece.get_type() == PieceType.PAWN
            and self.en_passant_target is not None
            and end_position == self.en_passant_target
            and captured_piece is None
        ):
            captured_piece = self.board[start_position.i][end_position.j]
            self.board[start_position.i][end_position.j] = None

        self.board[start_position.i][start_position.j] = None
        self.board[end_position.i][end_position.j] = moving_piece
        if moving_piece is not None:
            moving_piece.has_moved = True

        self._move_castling_rook_if_needed(moving_piece, start_position, end_position)
        self._update_en_passant_target(moving_piece, start_position, end_position)

        return captured_piece

    def _move_castling_rook_if_needed(
        self, moving_piece: Piece | None, start_pos: Position, end_pos: Position
    ) -> None:
        if (
            moving_piece is None
            or moving_piece.get_type() != PieceType.KING
            or abs(end_pos.x - start_pos.x) != 2
        ):
            return

        rook_start_x = 7 if end_pos.x == 6 else 0
        rook_end_x = 5 if end_pos.x == 6 else 3
        rook_start = Position(rook_start_x, start_pos.y)
        rook_end = Position(rook_end_x, start_pos.y)
        rook = self.board[rook_start.i][rook_start.j]
        self.board[rook_start.i][rook_start.j] = None
        self.board[rook_end.i][rook_end.j] = rook
        if rook is not None:
            rook.has_moved = True

    def _update_en_passant_target(
        self, moving_piece: Piece | None, start_pos: Position, end_pos: Position
    ) -> None:
        if (
            moving_piece is not None
            and moving_piece.get_type() == PieceType.PAWN
            and abs(end_pos.y - start_pos.y) == 2
        ):
            self.en_passant_target = Position(
                start_pos.x, (start_pos.y + end_pos.y) // 2
            )
        else:
            self.en_passant_target = None

    def promote_pawn(
        self, position: Position, piece_type: PieceType, color: PieceColor
    ) -> None:
        """Replace a pawn at position with the chosen promoted piece."""
        promotion_map = {
            PieceType.QUEEN: Queen,
            PieceType.ROOK: Rook,
            PieceType.BISHOP: Bishop,
            PieceType.KNIGHT: Knight,
        }
        piece_cls = promotion_map.get(piece_type, Queen)
        new_piece = piece_cls(color)
        new_piece.has_moved = True
        self.board[position.i][position.j] = new_piece

    def get_piece(self, position: Position) -> Piece | None:
        """Return the piece at position, raising ChessError if out of bounds."""
        if not position.is_in_board():
            raise ChessError(f"Invalid position: {position.x}, {position.y}")
        return self.board[position.i][position.j]

    def get_piece_position(
        self, piece_type: PieceType, piece_color: PieceColor
    ) -> Position | None:
        """Return the first position matching piece_type and piece_color, or None."""
        for i, row in enumerate(self.board):
            for j, piece in enumerate(row):
                if (
                    piece is not None
                    and piece.get_color() == piece_color
                    and piece.get_type() == piece_type
                ):
                    return Position.from_grid(i, j)
        return None

    def is_king_in_check(self, piece_color: PieceColor) -> bool:
        """Return True if piece_color's king is attacked by any opponent piece."""
        opponent_color = PieceColor.opposite(piece_color)
        for i, row in enumerate(self.board):
            for j, piece in enumerate(row):
                if piece is not None and piece.get_color() == opponent_color:
                    position = Position.from_grid(i, j)
                    if piece.can_eat_king(position, self):
                        return True
        return False

    def get_all_players_valid_moves(self, player_color: PieceColor) -> list[Position]:
        """Return all legal destination squares available to player_color."""
        valid_moves = []
        for i, row in enumerate(self.board):
            for j, piece in enumerate(row):
                if piece is not None and piece.get_color() == player_color:
                    position = Position.from_grid(i, j)
                    valid_moves.extend(piece.get_valid_moves(position, self))
        return valid_moves

    def copy(self) -> "Board":
        """Create a deep copy of the board and its en passant state."""
        new_board = Board()
        new_board.board = [
            [piece.copy() if piece is not None else None for piece in row]
            for row in self.board
        ]
        new_board.en_passant_target = (
            Position(self.en_passant_target.x, self.en_passant_target.y)
            if self.en_passant_target is not None
            else None
        )
        return new_board
