from .piece import Piece, PieceColor, PieceType, Position


class Pawn(Piece):
    WHITE_START_ROW = 1
    BLACK_START_ROW = 6

    def __init__(self, color: PieceColor):
        super().__init__(color, PieceType.PAWN)
        self.fixed_moves = [Position(0, 1)]
        self.eating_moves = [Position(-1, 1), Position(1, 1)]

    def get_default_moves(self, position: Position, board) -> list[Position]:
        step_vectors = self.fixed_moves.copy()
        if self.is_first_move(position):
            step_vectors.append(Position(0, 2))

        if self._color == PieceColor.BLACK:
            step_vectors = Position.invert_positions(step_vectors)

        forward_moves = []
        for vector in step_vectors:
            target = position + vector
            if not target.is_in_board():
                break
            if board.get_piece(target) is None:
                forward_moves.append(target)
            else:
                # Pawns cannot jump over an occupied square on a two-step push
                break

        return forward_moves + self.get_valid_eating_moves(position, board)

    def get_valid_eating_moves(self, position: Position, board) -> list[Position]:
        capture_vectors = self.eating_moves.copy()
        if self._color == PieceColor.BLACK:
            capture_vectors = Position.invert_positions(capture_vectors)

        capture_moves = []
        for vector in capture_vectors:
            target = position + vector
            if not target.is_in_board():
                continue

            occupant = board.get_piece(target)
            if occupant is not None:
                if occupant.get_color() != self._color:
                    capture_moves.append(target)
            elif board.en_passant_target is not None and target == board.en_passant_target:
                adjacent_pos = Position(target.x, position.y)
                adjacent_piece = board.get_piece(adjacent_pos)
                if (
                    adjacent_piece is not None
                    and adjacent_piece.get_type() == PieceType.PAWN
                    and adjacent_piece.get_color() != self._color
                ):
                    capture_moves.append(target)

        return capture_moves

    def is_first_move(self, pawn_position: Position) -> bool:
        start_row = (
            self.BLACK_START_ROW
            if self._color == PieceColor.BLACK
            else self.WHITE_START_ROW
        )
        return pawn_position.y == start_row
