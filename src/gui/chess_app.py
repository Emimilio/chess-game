import sys
from PySide6.QtWidgets import QApplication, QWidget

from ..domain import DEFAULT_TIME_CONTROL, BotDifficulty
from .board_gui import BoardGui
from .home_page import HomePage
from .theme import load_app_icon, make_font


class ChessApp:
    """Top-level Qt application coordinating window navigation and shared state."""

    def __init__(self):
        self.app = QApplication.instance() or QApplication(sys.argv)
        self.app.setStyle("Fusion")
        self.app.setFont(make_font(12))
        icon = load_app_icon()
        if not icon.isNull():
            self.app.setWindowIcon(icon)

        self.home_page: HomePage | None = None
        self.game_board: BoardGui | None = None
        self.app.aboutToQuit.connect(self._cleanup)

    def _cleanup(self) -> None:
        if self.game_board is not None:
            self.game_board.cleanup()

    def _switch_window(self, source: QWidget | None, target: QWidget) -> None:
        """Show target window with the same geometry and state as source."""
        if source is not None:
            if source.isFullScreen():
                target.showFullScreen()
            elif source.isMaximized():
                target.showMaximized()
            else:
                target.setGeometry(source.geometry())
                target.show()
            source.hide()
        else:
            target.show()

    def start_chess_game(self, mode: str) -> None:
        """Start the chess game with the selected mode, difficulty, and time control."""
        if self.game_board is None:
            self.game_board = BoardGui()
            self.game_board.back_to_menu.connect(self.return_to_home)

        difficulty = (
            self.home_page.bot_difficulty
            if self.home_page is not None
            else BotDifficulty.MEDIUM
        )
        time_control = (
            self.home_page.time_control
            if self.home_page is not None
            else DEFAULT_TIME_CONTROL
        )
        self.game_board.initialize_game(
            mode, difficulty=difficulty, time_control=time_control
        )
        self._switch_window(self.home_page, self.game_board)

    def return_to_home(self) -> None:
        """Return from the chess board to the home page."""
        if self.home_page is None:
            self.home_page = HomePage()
            self.home_page.game_started.connect(self.start_chess_game)

        self._switch_window(self.game_board, self.home_page)

    def run(self) -> int:
        """Launch the application event loop."""
        self.home_page = HomePage()
        self.home_page.game_started.connect(self.start_chess_game)
        self.home_page.show()

        return self.app.exec()
