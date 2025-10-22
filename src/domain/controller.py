
from .game import Game
from .position import Position

class Controller:
    def __init__(self):
        self.game = Game()

    def initialize_game(self, mode: str):
        """
        Mode is eather humain vs humain or humain vs bot
        mode: str = 'humain' or 'bot'
        """
        self.game.initialize(mode)

    def get_valid_moves(self) -> list:
        """
        Get the valid moves for a piece at position (x, y)
        :param position:
        """
        return self.game.get_valid_moves()

    def handle_square_click(self, position: Position):
        self.game.select_piece(position)

        return self.game.get_valid_moves()

    def select_piece(self, position: Position):
        self.game.select_piece(position)

    def get_board_state(self) -> list:
        """
        Get the current state of the board
        :return: list of pieces on the board
        """
        return self.game.board.get_board()
        
