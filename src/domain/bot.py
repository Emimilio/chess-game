from __future__ import annotations

import os
import shutil
import subprocess
from enum import Enum

from .exceptions import ChessError
from .pieces import PieceColor, PieceType
from .position import Position

PIECE_TO_FEN = {
    PieceType.PAWN: "p",
    PieceType.KNIGHT: "n",
    PieceType.BISHOP: "b",
    PieceType.ROOK: "r",
    PieceType.QUEEN: "q",
    PieceType.KING: "k",
}

PROMO_CHAR_TO_TYPE = {
    "q": PieceType.QUEEN,
    "r": PieceType.ROOK,
    "b": PieceType.BISHOP,
    "n": PieceType.KNIGHT,
}


class BotDifficulty(Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"
    MAX = "max"

    @property
    def label(self) -> str:
        return {
            BotDifficulty.EASY: "Easy",
            BotDifficulty.MEDIUM: "Medium",
            BotDifficulty.HARD: "Hard",
            BotDifficulty.MAX: "Grandmaster",
        }[self]

    @property
    def skill_level(self) -> int:
        return {
            BotDifficulty.EASY: 1,
            BotDifficulty.MEDIUM: 8,
            BotDifficulty.HARD: 15,
            BotDifficulty.MAX: 20,
        }[self]

    @property
    def movetime_ms(self) -> int:
        return {
            BotDifficulty.EASY: 80,
            BotDifficulty.MEDIUM: 180,
            BotDifficulty.HARD: 350,
            BotDifficulty.MAX: 600,
        }[self]


def find_stockfish_binary(custom_path: str | None = None) -> str | None:
    """Locate a Stockfish executable from explicit config, PATH, or standard paths."""
    candidates = [
        custom_path,
        os.environ.get("STOCKFISH_PATH"),
        shutil.which("stockfish"),
        "/opt/homebrew/bin/stockfish",
        "/usr/local/bin/stockfish",
        "/usr/games/stockfish",
        "/usr/bin/stockfish",
    ]
    for path in candidates:
        if path and os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    return None


def board_to_fen(
    board,
    active_color: PieceColor,
    halfmove_clock: int = 0,
    fullmove_number: int = 1,
) -> str:
    """Serialize a Board instance and turn metadata into standard FEN notation."""
    grid = board.get_board()
    fen_rows = []
    for row in grid:
        empty_count = 0
        row_str = []
        for piece in row:
            if piece is None:
                empty_count += 1
            else:
                if empty_count:
                    row_str.append(str(empty_count))
                    empty_count = 0
                symbol = PIECE_TO_FEN[piece.get_type()]
                if piece.get_color() == PieceColor.WHITE:
                    symbol = symbol.upper()
                row_str.append(symbol)
        if empty_count:
            row_str.append(str(empty_count))
        fen_rows.append("".join(row_str))

    turn_char = "w" if active_color == PieceColor.WHITE else "b"

    castling_rights = []
    white_king = board.get_piece(Position(4, 0))
    if (
        white_king is not None
        and white_king.get_type() == PieceType.KING
        and white_king.get_color() == PieceColor.WHITE
        and not white_king.has_moved
    ):
        for rook_x, flag in ((7, "K"), (0, "Q")):
            rook = board.get_piece(Position(rook_x, 0))
            if (
                rook is not None
                and rook.get_type() == PieceType.ROOK
                and rook.get_color() == PieceColor.WHITE
                and not rook.has_moved
            ):
                castling_rights.append(flag)

    black_king = board.get_piece(Position(4, 7))
    if (
        black_king is not None
        and black_king.get_type() == PieceType.KING
        and black_king.get_color() == PieceColor.BLACK
        and not black_king.has_moved
    ):
        for rook_x, flag in ((7, "k"), (0, "q")):
            rook = board.get_piece(Position(rook_x, 7))
            if (
                rook is not None
                and rook.get_type() == PieceType.ROOK
                and rook.get_color() == PieceColor.BLACK
                and not rook.has_moved
            ):
                castling_rights.append(flag)

    castling_str = "".join(castling_rights) if castling_rights else "-"

    ep = board.en_passant_target
    if ep is not None:
        ep_str = f"{chr(ord('a') + ep.x)}{ep.y + 1}"
    else:
        ep_str = "-"

    return f"{'/'.join(fen_rows)} {turn_char} {castling_str} {ep_str} {halfmove_clock} {fullmove_number}"


def parse_uci_move(uci_move: str) -> tuple[Position, Position, PieceType | None]:
    """Parse a UCI move string (e.g. 'e2e4', 'e7e8q') into positions and promotion."""
    if len(uci_move) < 4:
        raise ChessError(f"Invalid UCI move: {uci_move}")

    start = Position(ord(uci_move[0]) - ord("a"), int(uci_move[1]) - 1)
    end = Position(ord(uci_move[2]) - ord("a"), int(uci_move[3]) - 1)
    promo = PROMO_CHAR_TO_TYPE.get(uci_move[4].lower()) if len(uci_move) >= 5 else None
    return start, end, promo


class StockfishBot:
    """UCI client driving a local Stockfish binary to select moves."""

    def __init__(
        self,
        difficulty: BotDifficulty = BotDifficulty.MEDIUM,
        binary_path: str | None = None,
    ):
        self.difficulty = difficulty
        self.binary_path = binary_path
        self._process: subprocess.Popen[str] | None = None

    def _ensure_started(self) -> subprocess.Popen[str]:
        if self._process is not None and self._process.poll() is None:
            return self._process

        resolved = find_stockfish_binary(self.binary_path)
        if resolved is None:
            raise ChessError(
                "Stockfish executable not found. Install it (e.g. 'brew install stockfish') "
                "or set STOCKFISH_PATH."
            )

        self._process = subprocess.Popen(
            [resolved],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            bufsize=1,
        )
        self._send("uci")
        self._read_until("uciok")
        self._apply_difficulty()
        return self._process

    def _apply_difficulty(self) -> None:
        self._send(f"setoption name Skill Level value {self.difficulty.skill_level}")
        self._send("isready")
        self._read_until("readyok")

    def set_difficulty(self, difficulty: BotDifficulty) -> None:
        self.difficulty = difficulty
        if self._process is not None and self._process.poll() is None:
            self._apply_difficulty()

    def _send(self, command: str) -> None:
        if self._process is None or self._process.stdin is None:
            raise ChessError("Stockfish process is not running.")
        self._process.stdin.write(command + "\n")
        self._process.stdin.flush()

    def _read_until(self, prefix: str) -> str:
        if self._process is None or self._process.stdout is None:
            raise ChessError("Stockfish process is not running.")
        while True:
            line = self._process.stdout.readline()
            if not line:
                raise ChessError("Stockfish exited unexpectedly.")
            stripped = line.strip()
            if stripped.startswith(prefix):
                return stripped

    def new_game(self) -> None:
        """Notify Stockfish that a new game is starting."""
        if self._process is not None and self._process.poll() is None:
            self._send("ucinewgame")
            self._send("isready")
            self._read_until("readyok")

    def choose_move(
        self,
        board,
        active_color: PieceColor,
        halfmove_clock: int = 0,
        fullmove_number: int = 1,
        movetime_override_ms: int | None = None,
    ) -> tuple[Position, Position, PieceType | None] | None:
        """Ask Stockfish for the best move from the given board state."""
        self._ensure_started()
        fen = board_to_fen(board, active_color, halfmove_clock, fullmove_number)
        self._send(f"position fen {fen}")
        movetime = (
            movetime_override_ms
            if movetime_override_ms is not None
            else self.difficulty.movetime_ms
        )
        self._send(f"go movetime {max(20, movetime)}")
        best_line = self._read_until("bestmove")
        parts = best_line.split()
        if len(parts) < 2 or parts[1] == "(none)":
            return None
        return parse_uci_move(parts[1])

    def close(self) -> None:
        """Terminate the Stockfish subprocess and close pipe streams cleanly."""
        if self._process is not None:
            proc = self._process
            self._process = None
            try:
                if proc.poll() is None and proc.stdin is not None:
                    proc.stdin.write("quit\n")
                    proc.stdin.flush()
                    proc.wait(timeout=2)
            except Exception:
                proc.kill()
                proc.wait(timeout=1)
            finally:
                for stream in (proc.stdin, proc.stdout):
                    if stream is not None and not stream.closed:
                        try:
                            stream.close()
                        except Exception:
                            pass

    def __del__(self):
        self.close()
