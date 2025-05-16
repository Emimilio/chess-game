
from .players import Player, Bot
from .board import Board
from .pieces import PieceColor

class Game:

    def __init__(self):
        self.player1 = None
        self.player2 = None
        self.board = Board()
    
    def initialize(self, mode):
        """
        Mode is either human vs human or human vs bot
        mode: str = 'human' or 'bot'
        """
        self.board = Board()
        
        player1 = Player(PieceColor.WHITE)

        if mode == 'bot':
            player2 = Bot(PieceColor.BLACK)
        else:
            player2 = Player(PieceColor.BLACK)