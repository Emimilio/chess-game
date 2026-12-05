from abc import ABC, abstractmethod
from ..position import Position
from .piece_color import PieceColor
from .piece_type import PieceType


class Piece(ABC):
    """Base class for all chess pieces."""

    def __init__(self, color: PieceColor, piece_type: PieceType):
        self._color = color
        self._type = piece_type
        self.has_moved = False
        self.sliding_moves: list[Position] = []
        self.fixed_moves: list[Position] = []

    @abstractmethod
    def get_default_moves(self, position: Position, board) -> list[Position]:
        """Return pseudo-legal target squares ignoring check."""

    def get_valid_moves(self, position: Position, board) -> list[Position]:
        """Return all legal moves from position without leaving own king in check."""
        candidate_moves = self.get_default_moves(position, board)
        return self.remove_invalid_moves(position, candidate_moves, board)

    def can_eat_king(self, position: Position, board) -> bool:
        """Return True if this piece attacks the opponent's king square."""
        candidate_moves = self.get_default_moves(position, board)
        opponent_color = PieceColor.opposite(self._color)
        opponent_king_pos = board.get_piece_position(PieceType.KING, opponent_color)
        return opponent_king_pos in candidate_moves

    def remove_invalid_moves(
        self, position: Position, moves: list[Position], board
    ) -> list[Position]:
        """Filter out moves that would leave this piece's king in check."""
        legal_moves = []
        for move in moves:
            board_copy = board.copy()
            board_copy.move_piece(position, move)
            if not board_copy.is_king_in_check(self._color):
                legal_moves.append(move)
        return legal_moves

    def get_type(self) -> PieceType:
        return self._type

    def get_color(self) -> PieceColor:
        return self._color

    def get_valid_fixed_moves(self, position: Position, board) -> list[Position]:
        """Return reachable squares along single-step movement vectors."""
        targets = []
        for vector in self.fixed_moves:
            target = position + vector
            if target.is_in_board():
                occupant = board.get_piece(target)
                if occupant is None or occupant.get_color() != self._color:
                    targets.append(target)
        return targets

    def get_valid_sliding_moves(self, position: Position, board) -> list[Position]:
        """Return reachable squares along sliding movement rays."""
        targets = []
        for vector in self.sliding_moves:
            target = position + vector
            while target.is_in_board():
                occupant = board.get_piece(target)
                if occupant is None:
                    targets.append(target)
                else:
                    if occupant.get_color() != self._color:
                        targets.append(target)
                    break
                target += vector
        return targets

    def copy(self) -> "Piece":
        """Create an independent copy of this piece preserving movement state."""
        cloned = type(self)(self._color)
        cloned.has_moved = self.has_moved
        return cloned
