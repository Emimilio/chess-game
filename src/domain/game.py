from enum import Enum

from .board import Board
from .pieces import Piece, PieceColor, PieceType
from .position import Position


class GameStatus(Enum):
    PLAYING = "playing"
    CHECK = "check"
    CHECKMATE = "checkmate"
    STALEMATE = "stalemate"


class Game:
    """Manages turn order, piece selection, captures, promotion, and win state."""

    def __init__(self):
        self.colors = [PieceColor.WHITE, PieceColor.BLACK]
        self.mode = "human"
        self.board = Board()
        self.turn_index = 0
        self.selected_piece: Piece | None = None
        self.selected_position: Position | None = None
        self.pending_promotion_position: Position | None = None
        self.pending_promotion_color: PieceColor | None = None
        self.captured_pieces: dict[PieceColor, list[Piece]] = {
            PieceColor.WHITE: [],
            PieceColor.BLACK: [],
        }

    def initialize(self, mode: str = "human") -> None:
        """Reset the game state for the requested mode ('human' or 'bot')."""
        self.mode = mode
        self.board = Board()
        self.turn_index = 0
        self.selected_piece = None
        self.selected_position = None
        self.pending_promotion_position = None
        self.pending_promotion_color = None
        self.captured_pieces = {
            PieceColor.WHITE: [],
            PieceColor.BLACK: [],
        }

    def select_piece(self, position_clicked: Position) -> None:
        """Handle selecting a piece or moving the selected piece to position_clicked."""
        if self.pending_promotion_position is not None:
            return

        piece_clicked = self.board.get_piece(position_clicked)
        current_color = self.get_current_colors_turn()

        if piece_clicked is not None and piece_clicked.get_color() == current_color:
            self.selected_piece = piece_clicked
            self.selected_position = position_clicked
            return

        if self.selected_piece is None or self.selected_position is None:
            return

        valid_moves = self.selected_piece.get_valid_moves(
            self.selected_position, self.board
        )
        if position_clicked not in valid_moves:
            return

        moved_piece = self.selected_piece
        captured_piece = self.board.move_piece(self.selected_position, position_clicked)
        if captured_piece is not None:
            self.captured_pieces[current_color].append(captured_piece)

        self.selected_piece = None
        self.selected_position = None

        promotion_row = 7 if current_color == PieceColor.WHITE else 0
        if moved_piece.get_type() == PieceType.PAWN and position_clicked.y == promotion_row:
            self.pending_promotion_position = position_clicked
            self.pending_promotion_color = current_color
            return

        self.change_current_colors_turn()

    def promote_pawn(self, piece_type: PieceType) -> bool:
        """Complete a pending pawn promotion and advance to the next player's turn."""
        if self.pending_promotion_position is None or self.pending_promotion_color is None:
            return False

        self.board.promote_pawn(
            self.pending_promotion_position,
            piece_type,
            self.pending_promotion_color,
        )
        self.pending_promotion_position = None
        self.pending_promotion_color = None
        self.change_current_colors_turn()
        return True

    def get_valid_moves(self) -> list[Position]:
        """Return legal moves for the currently selected piece."""
        if self.selected_piece is None or self.selected_position is None:
            return []
        return self.selected_piece.get_valid_moves(self.selected_position, self.board)

    def get_current_colors_turn(self) -> PieceColor:
        return self.colors[self.turn_index]

    def change_current_colors_turn(self) -> None:
        self.turn_index = (self.turn_index + 1) % len(self.colors)

    def get_status(self) -> GameStatus:
        """Evaluate the current player's game status (playing, check, checkmate, stalemate)."""
        current_color = self.get_current_colors_turn()
        in_check = self.board.is_king_in_check(current_color)
        has_moves = len(self.board.get_all_players_valid_moves(current_color)) > 0

        if in_check and not has_moves:
            return GameStatus.CHECKMATE
        if not has_moves:
            return GameStatus.STALEMATE
        if in_check:
            return GameStatus.CHECK
        return GameStatus.PLAYING

    def check_win(self) -> bool:
        """Return True if the game has ended by checkmate."""
        return self.get_status() == GameStatus.CHECKMATE
