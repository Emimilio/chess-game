
from .players import Player, Bot
from .pieces import PieceColor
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

    def get_valid_moves(self, i: int, j: int) -> list:
        """
        Get the valid moves for a piece at position (x, y)
        :param i: index of the column from 0 to 7
        :param j: index of the row from 0 to 7
        """
        position = Position(i, j)
        piece = self.game.board.get_piece(i, j)
        valid_moves = []

        if piece:
           valid_moves = piece.get_valid_moves(position)

        return valid_moves
    
    def select_piece(self, i: int, j: int) -> bool:
        pass

    def get_board_state(self) -> list:
        """
        Get the current state of the board
        :return: list of pieces on the board
        """
        return self.game.board.get_board()
        
