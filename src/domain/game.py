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
        self.current_color = PieceColor.WHITE
        self.selected_piece: Piece = None
        self.selected_position: Position = None
    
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

        if self.selected_piece is None:
            self.selected_position = position
            self.selected_piece = self.board.get_piece(position)

        else:
            piece = self.board.get_piece(position)
            valid_moves = self.board.get_valid_moves(self.selected_position)

            if position in valid_moves:
                self.board.move_piece(self.selected_position, position)

            else:
                if piece is not None:
                    if piece.get_color() == self.current_color:
                        self.selected_piece = piece
                        self.selected_position = position

