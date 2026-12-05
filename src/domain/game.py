from dataclasses import dataclass
from enum import Enum

from .board import Board
from .bot import BotDifficulty, StockfishBot
from .pieces import Piece, PieceColor, PieceType
from .position import Position
from .time_control import DEFAULT_TIME_CONTROL, TimeControl


@dataclass(frozen=True)
class CaptureEvent:
    """Details about a capture move for UI animation."""

    attacker_color: PieceColor
    attacker_type: PieceType
    attacker_from: Position
    attacker_to: Position
    captured_color: PieceColor
    captured_type: PieceType
    captured_at: Position


class GameStatus(Enum):
    PLAYING = "playing"
    CHECK = "check"
    CHECKMATE = "checkmate"
    STALEMATE = "stalemate"
    TIMEOUT = "timeout"


class Game:
    """Manages turn order, chess clocks, captures, promotion, bot turns, and win state."""

    def __init__(self):
        self.colors = [PieceColor.WHITE, PieceColor.BLACK]
        self.mode = "human"
        self.time_control: TimeControl = DEFAULT_TIME_CONTROL
        self.bot_color = PieceColor.BLACK
        self.bot_difficulty = BotDifficulty.MEDIUM
        self.bot: StockfishBot | None = None
        self.board = Board()
        self.turn_index = 0
        self.halfmove_clock = 0
        self.fullmove_number = 1
        self.clocks: dict[PieceColor, float] = {
            PieceColor.WHITE: float(self.time_control.initial_seconds),
            PieceColor.BLACK: float(self.time_control.initial_seconds),
        }
        self.timed_out_color: PieceColor | None = None
        self.selected_piece: Piece | None = None
        self.selected_position: Position | None = None
        self.pending_promotion_position: Position | None = None
        self.pending_promotion_color: PieceColor | None = None
        self.last_capture_event: CaptureEvent | None = None
        self.captured_pieces: dict[PieceColor, list[Piece]] = {
            PieceColor.WHITE: [],
            PieceColor.BLACK: [],
        }

    def initialize(
        self,
        mode: str = "human",
        difficulty: BotDifficulty = BotDifficulty.MEDIUM,
        bot: StockfishBot | None = None,
        time_control: TimeControl | None = None,
    ) -> None:
        """Reset the game state for the requested mode, difficulty, and time control."""
        self.mode = mode
        self.bot_difficulty = difficulty
        self.time_control = time_control or DEFAULT_TIME_CONTROL

        if bot is not None:
            if self.bot is not None and self.bot is not bot:
                self.bot.close()
            self.bot = bot
        elif mode == "bot":
            if self.bot is None:
                self.bot = StockfishBot(difficulty=difficulty)
            else:
                self.bot.set_difficulty(difficulty)
                self.bot.new_game()

        self.board = Board()
        self.turn_index = 0
        self.halfmove_clock = 0
        self.fullmove_number = 1
        self.clocks = {
            PieceColor.WHITE: float(self.time_control.initial_seconds),
            PieceColor.BLACK: float(self.time_control.initial_seconds),
        }
        self.timed_out_color = None
        self.selected_piece = None
        self.selected_position = None
        self.pending_promotion_position = None
        self.pending_promotion_color = None
        self.last_capture_event = None
        self.captured_pieces = {
            PieceColor.WHITE: [],
            PieceColor.BLACK: [],
        }

    def _record_move_clocks(
        self,
        moved_piece: Piece | None,
        captured_piece: Piece | None,
        moving_color: PieceColor,
    ) -> None:
        if (
            captured_piece is not None
            or (moved_piece is not None and moved_piece.get_type() == PieceType.PAWN)
        ):
            self.halfmove_clock = 0
        else:
            self.halfmove_clock += 1

        if moving_color == PieceColor.BLACK:
            self.fullmove_number += 1

    def _apply_increment_and_advance_turn(self, moving_color: PieceColor) -> None:
        if self.time_control.is_timed and self.timed_out_color is None:
            self.clocks[moving_color] += self.time_control.increment_seconds
        self.change_current_colors_turn()

    def tick_clock(self, elapsed_seconds: float) -> bool:
        """Advance the active player's clock; return True if a timeout occurred."""
        if (
            not self.time_control.is_timed
            or elapsed_seconds <= 0
            or self.timed_out_color is not None
        ):
            return False

        if self.get_status() in (
            GameStatus.CHECKMATE,
            GameStatus.STALEMATE,
            GameStatus.TIMEOUT,
        ):
            return False

        active_color = self.get_current_colors_turn()
        self.clocks[active_color] = max(0.0, self.clocks[active_color] - elapsed_seconds)
        if self.clocks[active_color] <= 0.0:
            self.timed_out_color = active_color
            self.selected_piece = None
            self.selected_position = None
            self.pending_promotion_position = None
            self.pending_promotion_color = None
            return True
        return False

    def get_remaining_time(self, color: PieceColor) -> float | None:
        """Return remaining seconds for color, or None when playing Untimed."""
        if not self.time_control.is_timed:
            return None
        return self.clocks[color]

    def select_piece(self, position_clicked: Position) -> None:
        """Handle selecting a piece or moving the selected piece to position_clicked."""
        if self.timed_out_color is not None or self.pending_promotion_position is not None:
            return

        current_color = self.get_current_colors_turn()
        if self.mode == "bot" and current_color == self.bot_color:
            return

        piece_clicked = self.board.get_piece(position_clicked)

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
        start_pos = self.selected_position
        direct_target = self.board.get_piece(position_clicked)
        captured_piece = self.board.move_piece(start_pos, position_clicked)
        if captured_piece is not None:
            self.captured_pieces[current_color].append(captured_piece)
            captured_at = (
                position_clicked
                if direct_target is not None
                else Position(position_clicked.x, start_pos.y)
            )
            self.last_capture_event = CaptureEvent(
                attacker_color=current_color,
                attacker_type=moved_piece.get_type(),
                attacker_from=start_pos,
                attacker_to=position_clicked,
                captured_color=captured_piece.get_color(),
                captured_type=captured_piece.get_type(),
                captured_at=captured_at,
            )

        self._record_move_clocks(moved_piece, captured_piece, current_color)
        self.selected_piece = None
        self.selected_position = None

        promotion_row = 7 if current_color == PieceColor.WHITE else 0
        if moved_piece.get_type() == PieceType.PAWN and position_clicked.y == promotion_row:
            self.pending_promotion_position = position_clicked
            self.pending_promotion_color = current_color
            return

        self._apply_increment_and_advance_turn(current_color)

    def promote_pawn(self, piece_type: PieceType) -> bool:
        """Complete a pending pawn promotion and advance to the next player's turn."""
        if (
            self.timed_out_color is not None
            or self.pending_promotion_position is None
            or self.pending_promotion_color is None
        ):
            return False

        moving_color = self.pending_promotion_color
        self.board.promote_pawn(
            self.pending_promotion_position,
            piece_type,
            moving_color,
        )
        self.pending_promotion_position = None
        self.pending_promotion_color = None
        self._apply_increment_and_advance_turn(moving_color)
        return True

    def is_bot_turn(self) -> bool:
        """Return True when the active game is in bot mode and it is the bot's move."""
        return (
            self.mode == "bot"
            and self.timed_out_color is None
            and self.pending_promotion_position is None
            and self.get_current_colors_turn() == self.bot_color
            and self.get_status() in (GameStatus.PLAYING, GameStatus.CHECK)
        )

    def compute_bot_move(self):
        """Compute Stockfish's next move on a board snapshot (safe for worker threads)."""
        if not self.is_bot_turn():
            return None
        if self.bot is None:
            self.bot = StockfishBot(difficulty=self.bot_difficulty)

        movetime_override = None
        if self.time_control.is_timed:
            remaining_ms = int(self.clocks[self.bot_color] * 1000)
            budget_ms = max(25, remaining_ms // 6)
            movetime_override = min(self.bot_difficulty.movetime_ms, budget_ms)

        return self.bot.choose_move(
            self.board.copy(),
            self.bot_color,
            self.halfmove_clock,
            self.fullmove_number,
            movetime_override_ms=movetime_override,
        )

    def apply_bot_move(self, move) -> bool:
        """Apply a computed bot move (start_pos, end_pos, promo_type) to the game."""
        if not self.is_bot_turn() or move is None:
            return False

        start_pos, end_pos, promo_type = move
        moving_piece = self.board.get_piece(start_pos)
        direct_target = self.board.get_piece(end_pos)
        captured_piece = self.board.move_piece(start_pos, end_pos)
        if captured_piece is not None:
            self.captured_pieces[self.bot_color].append(captured_piece)
            if moving_piece is not None:
                captured_at = (
                    end_pos
                    if direct_target is not None
                    else Position(end_pos.x, start_pos.y)
                )
                self.last_capture_event = CaptureEvent(
                    attacker_color=self.bot_color,
                    attacker_type=moving_piece.get_type(),
                    attacker_from=start_pos,
                    attacker_to=end_pos,
                    captured_color=captured_piece.get_color(),
                    captured_type=captured_piece.get_type(),
                    captured_at=captured_at,
                )

        self._record_move_clocks(moving_piece, captured_piece, self.bot_color)

        promotion_row = 0 if self.bot_color == PieceColor.BLACK else 7
        if (
            moving_piece is not None
            and moving_piece.get_type() == PieceType.PAWN
            and end_pos.y == promotion_row
        ):
            self.board.promote_pawn(
                end_pos, promo_type or PieceType.QUEEN, self.bot_color
            )

        self.selected_piece = None
        self.selected_position = None
        self._apply_increment_and_advance_turn(self.bot_color)
        return True

    def play_bot_turn(self) -> bool:
        """Ask Stockfish for a move and apply it to the board."""
        move = self.compute_bot_move()
        return self.apply_bot_move(move)

    def consume_last_capture(self) -> CaptureEvent | None:
        """Return and clear the most recent CaptureEvent."""
        event = self.last_capture_event
        self.last_capture_event = None
        return event

    def close(self) -> None:
        """Cleanly shut down any running bot engine subprocess."""
        if self.bot is not None:
            self.bot.close()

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
        """Evaluate the current game status (playing, check, checkmate, stalemate, timeout)."""
        if self.timed_out_color is not None:
            return GameStatus.TIMEOUT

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
