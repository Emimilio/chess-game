import unittest

from src.domain import (
    TIME_CONTROLS_BY_KEY,
    BotDifficulty,
    Controller,
    GameStatus,
    King,
    Knight,
    Pawn,
    PieceColor,
    PieceType,
    Position,
    Rook,
    StockfishBot,
    TimeCategory,
    TimeControl,
    board_to_fen,
    find_stockfish_binary,
    format_clock,
    parse_uci_move,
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
        cap_event = self.controller.consume_last_capture()
        self.assertIsNotNone(cap_event)
        self.assertEqual(cap_event.attacker_type, PieceType.PAWN)
        self.assertEqual(cap_event.captured_type, PieceType.PAWN)
        self.assertEqual(cap_event.attacker_to, Position(3, 5))
        self.assertEqual(cap_event.captured_at, Position(3, 4))
        self.assertIsNone(self.controller.consume_last_capture())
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

    def test_fen_and_uci_conversion(self):
        fen_start = board_to_fen(self.controller.game.board, PieceColor.WHITE)
        self.assertEqual(
            fen_start,
            "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
        )

        self._move(4, 1, 4, 3)  # e2-e4
        fen_after_e4 = board_to_fen(
            self.controller.game.board,
            self.controller.get_current_turn(),
            self.controller.game.halfmove_clock,
            self.controller.game.fullmove_number,
        )
        self.assertEqual(
            fen_after_e4,
            "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1",
        )

        start, end, promo = parse_uci_move("e7e8q")
        self.assertEqual(start, Position(4, 6))
        self.assertEqual(end, Position(4, 7))
        self.assertEqual(promo, PieceType.QUEEN)

    def test_stockfish_bot_plays_legal_move(self):
        if find_stockfish_binary() is None:
            self.skipTest("Stockfish binary not installed")

        bot = StockfishBot(difficulty=BotDifficulty.EASY)
        try:
            self.controller.initialize_game("bot", difficulty=BotDifficulty.EASY, bot=bot)
            self._move(4, 1, 4, 3)  # White plays e2-e4
            self.assertTrue(self.controller.is_bot_turn())

            # Human input must be ignored while it is Stockfish's turn
            self.controller.handle_square_click(Position(4, 6))
            self.assertIsNone(self.controller.get_selected_position())

            self.assertTrue(self.controller.play_bot_turn())
            self.assertEqual(self.controller.get_current_turn(), PieceColor.WHITE)
            self.assertFalse(self.controller.is_bot_turn())
        finally:
            self.controller.close()

    def test_time_control_presets_increment_and_timeout(self):
        self.assertEqual(format_clock(None), "∞")
        self.assertEqual(format_clock(180), "03:00")
        self.assertEqual(format_clock(9.4), "0:09.4")
        self.assertEqual(format_clock(1800), "30:00")

        # Blitz 3 | 2 increment adds 2 seconds after White moves
        blitz = TIME_CONTROLS_BY_KEY["blitz_3_2"]
        self.controller.initialize_game("human", time_control=blitz)
        self.controller.tick_clock(5.0)
        self.assertAlmostEqual(
            self.controller.get_remaining_time(PieceColor.WHITE), 175.0, places=2
        )
        self._move(4, 1, 4, 3)  # White plays e2-e4
        self.assertAlmostEqual(
            self.controller.get_remaining_time(PieceColor.WHITE), 177.0, places=2
        )

        # Timeout freezes game and blocks further moves
        short_bullet = TimeControl("test_bullet", TimeCategory.BULLET, "5s", 5, 0)
        self.controller.initialize_game("human", time_control=short_bullet)
        self.assertFalse(self.controller.tick_clock(2.0))
        self.assertTrue(self.controller.tick_clock(3.5))
        self.assertEqual(self.controller.get_game_status(), GameStatus.TIMEOUT)
        self.assertEqual(self.controller.get_timed_out_color(), PieceColor.WHITE)
        self.controller.handle_square_click(Position(4, 1))
        self.assertIsNone(self.controller.get_selected_position())

        # Untimed mode has no clock countdown
        untimed = TIME_CONTROLS_BY_KEY["untimed"]
        self.controller.initialize_game("human", time_control=untimed)
        self.assertIsNone(self.controller.get_remaining_time(PieceColor.WHITE))
        self.assertFalse(self.controller.tick_clock(1000.0))
        self.assertEqual(self.controller.get_game_status(), GameStatus.PLAYING)


if __name__ == "__main__":
    unittest.main()
