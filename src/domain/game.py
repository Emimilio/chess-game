from .players import Player, Bot
from .board import Board
from .pieces import PieceColor
from .position import Position
from .pieces.piece import Piece

class Game:

    def __init__(self):
        self.player1 = None
        self.player2 = None
        self.board = Board()
        self.collors_turn = PieceColor.WHITE
        self.selected_piece: Piece = None
    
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

    def select_piece(self, position: Position):

        if self.selected_piece is not None:
            valid_moves = self.board.get_valid_moves(self.selected_piece)
        self.selected_piece = self.board.get_piece(position)

