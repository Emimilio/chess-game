from .bot import BotDifficulty, StockfishBot
from .game import CaptureEvent, Game, GameStatus
from .pieces import Piece, PieceColor, PieceType
from .position import Position
from .time_control import TimeControl


class Controller:
    """Application facade mediating between GUI views and the chess Game model."""

    def __init__(self):
        self.game = Game()

    def initialize_game(
        self,
        mode: str,
        difficulty: BotDifficulty = BotDifficulty.MEDIUM,
        bot: StockfishBot | None = None,
        time_control: TimeControl | None = None,
    ) -> None:
        """Initialize a new game in the given mode, difficulty, and time control."""
        self.game.initialize(
            mode, difficulty=difficulty, bot=bot, time_control=time_control
        )

    def handle_square_click(self, position: Position) -> list[Position]:
        """Process a square interaction and return legal moves for any selected piece."""
        self.game.select_piece(position)
        return self.game.get_valid_moves()

    def select_piece(self, position: Position) -> None:
        self.game.select_piece(position)

    def get_valid_moves(self) -> list[Position]:
        """Return legal moves for the currently selected piece."""
        return self.game.get_valid_moves()

    def get_board_state(self) -> list[list[Piece | None]]:
        """Return the current 8x8 board matrix."""
        return self.game.board.get_board()

    def get_current_turn(self) -> PieceColor:
        """Return the color of the player whose turn it currently is."""
        return self.game.get_current_colors_turn()

    def get_selected_position(self) -> Position | None:
        """Return the currently selected square, if any."""
        return self.game.selected_position

    def get_checked_king_position(self) -> Position | None:
        """Return the active player's king position if currently in check, else None."""
        current_color = self.game.get_current_colors_turn()
        if self.game.board.is_king_in_check(current_color):
            return self.game.board.get_piece_position(PieceType.KING, current_color)
        return None

    def get_game_status(self) -> GameStatus:
        """Return the current GameStatus."""
        return self.game.get_status()

    def get_captured_pieces(self) -> dict[PieceColor, list[Piece]]:
        """Return pieces captured by each player color."""
        return self.game.captured_pieces

    def consume_last_capture(self) -> CaptureEvent | None:
        """Return and clear the most recent CaptureEvent."""
        return self.game.consume_last_capture()

    def has_pending_promotion(self) -> bool:
        """Return True when a pawn reached the back row and awaits promotion."""
        return self.game.pending_promotion_position is not None

    def get_pending_promotion_color(self) -> PieceColor | None:
        """Return the PieceColor of the pawn awaiting promotion."""
        return self.game.pending_promotion_color

    def promote_pawn(self, piece_type: PieceType) -> bool:
        """Promote the pending pawn to the chosen PieceType."""
        return self.game.promote_pawn(piece_type)

    def tick_clock(self, elapsed_seconds: float) -> bool:
        """Advance the active player's clock by elapsed_seconds."""
        return self.game.tick_clock(elapsed_seconds)

    def get_remaining_time(self, color: PieceColor) -> float | None:
        """Return remaining seconds for color, or None when untimed."""
        return self.game.get_remaining_time(color)

    def get_timed_out_color(self) -> PieceColor | None:
        """Return the player color whose clock hit zero, if any."""
        return self.game.timed_out_color

    def get_time_control(self) -> TimeControl:
        """Return the active TimeControl."""
        return self.game.time_control

    def is_bot_turn(self) -> bool:
        """Return True when Stockfish should play the next move."""
        return self.game.is_bot_turn()

    def compute_bot_move(self):
        """Compute Stockfish's move for the current turn."""
        return self.game.compute_bot_move()

    def apply_bot_move(self, move) -> bool:
        """Apply a computed Stockfish move."""
        return self.game.apply_bot_move(move)

    def play_bot_turn(self) -> bool:
        """Execute Stockfish's move for the current turn."""
        return self.game.play_bot_turn()

    def get_bot_difficulty(self) -> BotDifficulty:
        """Return the configured Stockfish difficulty level."""
        return self.game.bot_difficulty

    def close(self) -> None:
        """Shut down any active bot subprocess."""
        self.game.close()
