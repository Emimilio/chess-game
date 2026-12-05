import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QPoint, QSize, Qt, QTimer
from PySide6.QtGui import QMouseEvent

from src.domain import Pawn, PieceColor, PieceType, Position, King
from src.gui import ChessApp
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


if __name__ == "__main__":
    unittest.main()
