import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QPoint, QSize, Qt, QTimer
from PySide6.QtGui import QMouseEvent
from PySide6.QtWidgets import QFrame

from src.domain import (
    TIME_CONTROLS_BY_KEY,
    Bishop,
    BotDifficulty,
    GameStatus,
    King,
    Knight,
    Pawn,
    PieceColor,
    PieceType,
    Position,
    Queen,
    Rook,
    TimeCategory,
    TimeControl,
    find_stockfish_binary,
)
from src.gui import ChessApp
from src.gui.theme import PieceAssetStore
from src.gui.widgets import PromotionDialog


class TestGuiIntegration(unittest.TestCase):
    def setUp(self):
        self.chess_app = ChessApp()
        self.chess_app.home_page = None
        self.chess_app.game_board = None

    def _square_center(self, board, row: int, col: int) -> QPoint:
        btn = board.buttons[(col, row)]
        return btn.mapToGlobal(btn.rect().center())

    def _mouse_event(self, btn, event_type, global_pt: QPoint, button, buttons):
        local = btn.mapFromGlobal(global_pt)
        return QMouseEvent(event_type, local, global_pt, button, buttons, Qt.NoModifier)

    def test_window_consistency_and_fullscreen_square_grid(self):
        self.chess_app.run_headless_home = False
        from src.gui import HomePage

        home = HomePage()
        self.chess_app.home_page = home
        home.game_started.connect(self.chess_app.start_chess_game)
        home.show()
        self.chess_app.app.processEvents()

        self.assertEqual(home.size(), QSize(760, 780))
        self.assertEqual(home.minimumSize(), QSize(560, 600))

        home.start_game()
        self.chess_app.app.processEvents()
        board = self.chess_app.game_board
        self.assertTrue(board.isVisible())
        self.assertFalse(home.isVisible())
        self.assertEqual(board.windowTitle(), home.windowTitle())
        self.assertEqual(board.minimumSize(), home.minimumSize())

        for w, h in [(560, 600), (760, 780), (1440, 900), (1920, 1080)]:
            board.resize(w, h)
            self.chess_app.app.processEvents()
            gw = board.board_container.grid_widget
            self.assertEqual(gw.width(), gw.height())
            self.assertEqual(gw.width() % 8, 0)
            sq = gw.width() // 8
            for i in range(8):
                for j in range(8):
                    btn = board.buttons[(j, i)]
                    self.assertEqual(btn.width(), sq)
                    self.assertEqual(btn.height(), sq)
                    if j > 0:
                        self.assertEqual(btn.x(), board.buttons[(j - 1, i)].x() + sq)
                    if i > 0:
                        self.assertEqual(btn.y(), board.buttons[(j, i - 1)].y() + sq)

        board.back_to_menu.emit()
        self.chess_app.app.processEvents()
        self.assertTrue(home.isVisible())
        self.assertFalse(board.isVisible())

    def test_click_drag_capture_and_promotion(self):
        from src.gui import BoardGui

        board = BoardGui()
        board.initialize_game("human")
        board.show()
        self.chess_app.app.processEvents()

        # Click-to-move e2 -> e4
        e2 = board.buttons[(4, 6)]
        e4 = board.buttons[(4, 4)]
        e2_pt = self._square_center(board, 6, 4)
        e4_pt = self._square_center(board, 4, 4)
        e2.mousePressEvent(self._mouse_event(e2, QMouseEvent.Type.MouseButtonPress, e2_pt, Qt.LeftButton, Qt.LeftButton))
        e2.mouseReleaseEvent(self._mouse_event(e2, QMouseEvent.Type.MouseButtonRelease, e2_pt, Qt.LeftButton, Qt.NoButton))
        e4.mousePressEvent(self._mouse_event(e4, QMouseEvent.Type.MouseButtonPress, e4_pt, Qt.LeftButton, Qt.LeftButton))
        e4.mouseReleaseEvent(self._mouse_event(e4, QMouseEvent.Type.MouseButtonRelease, e4_pt, Qt.LeftButton, Qt.NoButton))
        self.assertEqual(board.turn_label.text(), "Black's Turn")

        # Drag-and-drop d7 -> d5
        d7 = board.buttons[(3, 1)]
        d7_pt = self._square_center(board, 1, 3)
        d5_pt = self._square_center(board, 3, 3)
        d7.mousePressEvent(self._mouse_event(d7, QMouseEvent.Type.MouseButtonPress, d7_pt, Qt.LeftButton, Qt.LeftButton))
        d7.mouseMoveEvent(self._mouse_event(d7, QMouseEvent.Type.MouseMove, QPoint(d7_pt.x(), d7_pt.y() + 25), Qt.NoButton, Qt.LeftButton))
        self.assertTrue(board._is_dragging)
        self.assertTrue(board._drag_preview.isVisible())
        d7.mouseMoveEvent(self._mouse_event(d7, QMouseEvent.Type.MouseMove, d5_pt, Qt.NoButton, Qt.LeftButton))
        d7.mouseReleaseEvent(self._mouse_event(d7, QMouseEvent.Type.MouseButtonRelease, d5_pt, Qt.LeftButton, Qt.NoButton))
        self.assertFalse(board._is_dragging)
        self.assertEqual(board.turn_label.text(), "White's Turn")

        # Drag capture e4 x d5
        e4.mousePressEvent(self._mouse_event(e4, QMouseEvent.Type.MouseButtonPress, e4_pt, Qt.LeftButton, Qt.LeftButton))
        e4.mouseMoveEvent(self._mouse_event(e4, QMouseEvent.Type.MouseMove, d5_pt, Qt.NoButton, Qt.LeftButton))
        e4.mouseReleaseEvent(self._mouse_event(e4, QMouseEvent.Type.MouseButtonRelease, d5_pt, Qt.LeftButton, Qt.NoButton))
        self.assertEqual(len(board.white_captured_bar._piece_labels), 1)
        self.assertEqual(board.white_captured_bar.advantage_label.text(), "+1")

        # Promotion via PromotionDialog
        g = board.controller.game
        g.board.board = [[None] * 8 for _ in range(8)]
        g.board.board[Position(4, 0).i][Position(4, 0).j] = King(PieceColor.WHITE)
        g.board.board[Position(7, 7).i][Position(7, 7).j] = King(PieceColor.BLACK)
        g.board.board[Position(0, 6).i][Position(0, 6).j] = Pawn(PieceColor.WHITE)
        g.turn_index = 0

        def choose_knight(color):
            dlg = PromotionDialog(color, board._assets.get_icon, parent=board)
            QTimer.singleShot(10, lambda: dlg.choice_buttons[PieceType.KNIGHT].click())
            dlg.exec()
            return dlg.selected_piece_type

        board._prompt_promotion_choice = choose_knight
        board._on_click(Position(0, 6).i, Position(0, 6).j)
        board._on_click(Position(0, 7).i, Position(0, 7).j)
        promoted = board.controller.get_board_state()[Position(0, 7).i][Position(0, 7).j]
        self.assertEqual(promoted.get_type(), PieceType.KNIGHT)

    def test_stockfish_bot_mode_ui_integration(self):
        if find_stockfish_binary() is None:
            self.skipTest("Stockfish binary not installed")

        from src.gui import HomePage

        home = HomePage()
        self.chess_app.home_page = home
        home.game_started.connect(self.chess_app.start_chess_game)

        self.assertFalse(home.difficulty_row.isEnabled())
        home.bot_radio.setChecked(True)
        home.difficulty_combo.setCurrentIndex(0)  # Easy
        self.assertTrue(home.difficulty_row.isEnabled())
        self.assertEqual(home.bot_difficulty, BotDifficulty.EASY)

        home.start_game()
        self.chess_app.app.processEvents()
        board = self.chess_app.game_board
        try:
            self.assertEqual(board.game_mode, "bot")
            self.assertEqual(board.bot_difficulty, BotDifficulty.EASY)

            # White plays e2 -> e4
            board._on_click(Position(4, 1).i, Position(4, 1).j)
            board._on_click(Position(4, 3).i, Position(4, 3).j)

            # Pump event loop until Stockfish worker replies
            for _ in range(80):
                self.chess_app.app.processEvents()
                if not board._bot_thinking and board.controller.get_current_turn() == PieceColor.WHITE:
                    break
                QThread_msleep = 25
                from PySide6.QtTest import QTest
                QTest.qWait(QThread_msleep)

            self.assertFalse(board._bot_thinking)
            self.assertEqual(board.controller.get_current_turn(), PieceColor.WHITE)
            self.assertEqual(board.turn_label.text(), "White's Turn")
        finally:
            board.cleanup()

    def test_home_time_control_selection_and_board_clocks(self):
        from src.gui import HomePage

        home = HomePage()
        self.chess_app.home_page = home
        home.game_started.connect(self.chess_app.start_chess_game)
        home.show()
        self.chess_app.app.processEvents()

        # Verify HomeContainer fits comfortably inside minimum window height
        container = home.findChild(QFrame, "HomeContainer")
        self.assertLessEqual(container.sizeHint().height(), 560)

        # Switch to Blitz -> 3 | 2
        home.category_buttons[TimeCategory.BLITZ].click()
        self.chess_app.app.processEvents()
        preset_labels = [btn.text() for btn in home.preset_buttons]
        self.assertEqual(preset_labels, ["3 min", "3 | 2", "5 min"])
        home.preset_buttons[1].click()
        self.assertEqual(home.time_control, TIME_CONTROLS_BY_KEY["blitz_3_2"])

        home.start_game()
        self.chess_app.app.processEvents()
        board = self.chess_app.game_board
        try:
            self.assertEqual(board.white_captured_bar.clock_label.text(), "03:00")
            self.assertEqual(board.black_captured_bar.clock_label.text(), "03:00")
            self.assertIn("Blitz", board.status_label.text())

            # Test untimed clock formatting
            board.initialize_game("human", time_control=TIME_CONTROLS_BY_KEY["untimed"])
            self.assertEqual(board.white_captured_bar.clock_label.text(), "∞")
            self.assertEqual(board.black_captured_bar.clock_label.text(), "∞")

            # Test timeout UI state
            tiny_tc = TimeControl("tiny", TimeCategory.BULLET, "1s", 1, 0)
            board.initialize_game("human", time_control=tiny_tc)
            board.controller.tick_clock(1.5)
            board.draw_board([])
            self.assertEqual(board.controller.get_game_status(), GameStatus.TIMEOUT)
            self.assertEqual(board.white_captured_bar.clock_label.text(), "0:00.0")
            self.assertEqual(board.status_label.text(), "Time Out — Black Wins!")
        finally:
            board.cleanup()

    def test_all_duck_piece_assets_loaded_and_transparent(self):
        store = PieceAssetStore()
        for color in (PieceColor.WHITE, PieceColor.BLACK):
            for piece_type in PieceType:
                pm = store.get_pixmap(color, piece_type, 64)
                self.assertFalse(pm.isNull(), f"Missing sprite for {color} {piece_type}")
                img = pm.toImage()
                self.assertEqual(img.pixelColor(0, 0).alpha(), 0)

    def test_capture_animations_for_all_piece_types(self):
        from PySide6.QtTest import QTest
        from src.gui import BoardGui

        board = BoardGui()
        board.initialize_game("human")
        board.show()
        self.chess_app.app.processEvents()

        piece_classes = {
            PieceType.PAWN: Pawn,
            PieceType.KNIGHT: Knight,
            PieceType.BISHOP: Bishop,
            PieceType.ROOK: Rook,
            PieceType.QUEEN: Queen,
            PieceType.KING: King,
        }
        # Exercise every attacker and victim animation type
        cases = [
            (PieceType.PAWN, (3, 3), PieceType.PAWN, (4, 4)),
            (PieceType.KNIGHT, (2, 2), PieceType.KNIGHT, (4, 3)),
            (PieceType.BISHOP, (1, 1), PieceType.BISHOP, (3, 3)),
            (PieceType.ROOK, (0, 2), PieceType.ROOK, (5, 2)),
            (PieceType.QUEEN, (2, 2), PieceType.QUEEN, (5, 5)),
            (PieceType.KING, (4, 3), PieceType.PAWN, (4, 4)),
        ]
        try:
            for atype, (ax, ay), vtype, (vx, vy) in cases:
                g = board.controller.game
                g.board.board = [[None] * 8 for _ in range(8)]
                g.board.board[Position(0, 0).i][Position(0, 0).j] = King(PieceColor.WHITE)
                g.board.board[Position(7, 7).i][Position(7, 7).j] = King(PieceColor.BLACK)
                g.board.board[Position(ax, ay).i][Position(ax, ay).j] = piece_classes[atype](PieceColor.WHITE)
                g.board.board[Position(vx, vy).i][Position(vx, vy).j] = piece_classes[vtype](PieceColor.BLACK)
                g.turn_index = 0
                g.selected_piece = None
                g.selected_position = None
                board.draw_board([])

                board._on_click(Position(ax, ay).i, Position(ax, ay).j)
                board._on_click(Position(vx, vy).i, Position(vx, vy).j)
                self.assertGreaterEqual(board.animation_overlay.active_count, 1)

                # Step through animation repaint and verify clean completion
                board.animation_overlay.repaint()
                QTest.qWait(540)
                self.chess_app.app.processEvents()
                self.assertEqual(board.animation_overlay.active_count, 0)
                dest_btn = board.buttons[(Position(vx, vy).j, Position(vx, vy).i)]
                self.assertFalse(dest_btn.icon().isNull())
        finally:
            board.cleanup()


if __name__ == "__main__":
    unittest.main()
