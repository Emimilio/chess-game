import unittest

from src.domain import (
    Controller,
    GameStatus,
    King,
    Knight,
    Pawn,
    PieceColor,
    PieceType,
    Position,
    Rook,
)


class TestDomainRules(unittest.TestCase):
    def setUp(self):
        self.controller = Controller()
        self.controller.initialize_game("human")

    def _move(self, x1: int, y1: int, x2: int, y2: int) -> None:
        self.controller.handle_square_click(Position(x1, y1))
        self.controller.handle_square_click(Position(x2, y2))

    def test_blocked_two_square_pawn_jump_disallowed(self):
        board = self.controller.game.board
        board.board[Position(4, 2).i][Position(4, 2).j] = Knight(PieceColor.BLACK)
        moves = self.controller.handle_square_click(Position(4, 1))
        self.assertNotIn(Position(4, 3), moves)
        self.assertNotIn(Position(4, 2), moves)

    def test_en_passant_capture_expiry_and_pin_safety(self):
        self._move(4, 1, 4, 3)  # e2-e4
        self._move(0, 6, 0, 5)  # a7-a6
        self._move(4, 3, 4, 4)  # e4-e5
        self._move(3, 6, 3, 4)  # d7-d5

        moves = self.controller.handle_square_click(Position(4, 4))
        self.assertIn(Position(3, 5), moves)

        self.controller.handle_square_click(Position(3, 5))
        board = self.controller.get_board_state()
        self.assertIsNone(board[Position(3, 4).i][Position(3, 4).j])
        self.assertEqual(board[Position(3, 5).i][Position(3, 5).j].get_type(), PieceType.PAWN)
        self.assertEqual(len(self.controller.get_captured_pieces()[PieceColor.WHITE]), 1)

        # Verify en passant expires if not played immediately
        self.controller.initialize_game("human")
        self._move(4, 1, 4, 3)
        self._move(0, 6, 0, 5)
        self._move(4, 3, 4, 4)
        self._move(3, 6, 3, 4)
        self._move(0, 1, 0, 2)  # White plays elsewhere
        self._move(0, 5, 0, 4)
        moves = self.controller.handle_square_click(Position(4, 4))
        self.assertNotIn(Position(3, 5), moves)

        # Verify en passant is blocked when it exposes the king to a rank rook
        self.controller.initialize_game("human")
        g = self.controller.game
        g.board.board = [[None] * 8 for _ in range(8)]
        g.board.board[Position(7, 4).i][Position(7, 4).j] = King(PieceColor.WHITE)
        g.board.board[Position(4, 4).i][Position(4, 4).j] = Pawn(PieceColor.WHITE)
        g.board.board[Position(0, 4).i][Position(0, 4).j] = Rook(PieceColor.BLACK)
        g.board.board[Position(3, 6).i][Position(3, 6).j] = Pawn(PieceColor.BLACK)
        g.board.board[Position(4, 7).i][Position(4, 7).j] = King(PieceColor.BLACK)
        g.turn_index = 1  # Black
        self._move(3, 6, 3, 4)
        moves = self.controller.handle_square_click(Position(4, 4))
        self.assertNotIn(Position(3, 5), moves)

    def test_kingside_and_queenside_castling(self):
        board = self.controller.get_board_state()
        for x in (5, 6):
            board[Position(x, 0).i][Position(x, 0).j] = None
        for x in (1, 2, 3):
            board[Position(x, 7).i][Position(x, 7).j] = None

        moves = self.controller.handle_square_click(Position(4, 0))
        self.assertIn(Position(6, 0), moves)
        self.controller.handle_square_click(Position(6, 0))
        self.assertEqual(board[Position(6, 0).i][Position(6, 0).j].get_type(), PieceType.KING)
        self.assertEqual(board[Position(5, 0).i][Position(5, 0).j].get_type(), PieceType.ROOK)
        self.assertIsNone(board[Position(7, 0).i][Position(7, 0).j])

        moves = self.controller.handle_square_click(Position(4, 7))
        self.assertIn(Position(2, 7), moves)
        self.controller.handle_square_click(Position(2, 7))
        self.assertEqual(board[Position(2, 7).i][Position(2, 7).j].get_type(), PieceType.KING)
        self.assertEqual(board[Position(3, 7).i][Position(3, 7).j].get_type(), PieceType.ROOK)
        self.assertIsNone(board[Position(0, 7).i][Position(0, 7).j])

    def test_cannot_castle_through_check(self):
        g = self.controller.game
        g.board.board = [[None] * 8 for _ in range(8)]
        g.board.board[Position(4, 0).i][Position(4, 0).j] = King(PieceColor.WHITE)
        g.board.board[Position(7, 0).i][Position(7, 0).j] = Rook(PieceColor.WHITE)
        g.board.board[Position(4, 7).i][Position(4, 7).j] = King(PieceColor.BLACK)
        g.board.board[Position(5, 5).i][Position(5, 5).j] = Rook(PieceColor.BLACK)

        moves = self.controller.handle_square_click(Position(4, 0))
        self.assertNotIn(Position(6, 0), moves)

    def test_pawn_promotion_and_checkmate_status(self):
        g = self.controller.game
        g.board.board = [[None] * 8 for _ in range(8)]
        g.board.board[Position(4, 0).i][Position(4, 0).j] = King(PieceColor.WHITE)
        g.board.board[Position(7, 7).i][Position(7, 7).j] = King(PieceColor.BLACK)
        g.board.board[Position(0, 6).i][Position(0, 6).j] = Pawn(PieceColor.WHITE)

        self._move(0, 6, 0, 7)
        self.assertTrue(self.controller.has_pending_promotion())
        self.assertEqual(self.controller.get_pending_promotion_color(), PieceColor.WHITE)
        self.assertEqual(self.controller.get_current_turn(), PieceColor.WHITE)

        self.assertTrue(self.controller.promote_pawn(PieceType.QUEEN))
        self.assertFalse(self.controller.has_pending_promotion())
        self.assertEqual(self.controller.get_current_turn(), PieceColor.BLACK)
        self.assertEqual(
            g.board.board[Position(0, 7).i][Position(0, 7).j].get_type(),
            PieceType.QUEEN,
        )
        self.assertEqual(self.controller.get_game_status(), GameStatus.CHECK)


if __name__ == "__main__":
    unittest.main()
