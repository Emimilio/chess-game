
import sys
from PySide6.QtWidgets import QApplication
from src.gui import BoardGui
from src.gui import HomePage

class ChessApp:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.home_page = None
        self.game_board = None

    def start_chess_game(self, mode):
        """Start the chess game with the selected mode"""
        print(f"Starting chess game in {mode} mode")

        # Hide the home page
        if self.home_page:
            self.home_page.hide()

        # Create new window for the chess game
        self.game_board = BoardGui()
        self.game_board.initialize_game(mode)
        self.game_board.show_board()

    def run(self):
        """Run the application"""
        # Create and show home page
        self.home_page = HomePage()

        # Connect the signal as well (alternative to callback)
        self.home_page.game_started.connect(self.start_chess_game)
        self.home_page.show()

        return self.app.exec()