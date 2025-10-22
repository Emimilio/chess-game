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
        self.colors = [PieceColor.WHITE, PieceColor.BLACK]
        self.turn_index = 0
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

    def select_piece(self, position_clicked: Position):

        piece_clicked = self.board.get_piece(position_clicked)

        if self.selected_piece is None and piece_clicked is None:
            return

        elif self.selected_piece is None and piece_clicked is not None:
            if piece_clicked.get_color() == self.get_current_colors_turn():
                self.selected_piece = piece_clicked
                self.selected_position = position_clicked

        elif self.selected_piece is not None:
            if piece_clicked is not None:
                if piece_clicked.get_color() == self.get_current_colors_turn():
                    self.selected_piece = piece_clicked
                    self.selected_position = position_clicked
                    return

            valid_moves = self.selected_piece.get_valid_moves(self.selected_position, self.board)

            if position_clicked in valid_moves:
                self.board.move_piece(self.selected_position, position_clicked)
                self.selected_piece = None
                self.selected_position = None
                self.change_current_colors_turn()

    def get_valid_moves(self):
        valid_moves = []
        if self.selected_piece is not None:
            valid_moves = self.selected_piece.get_valid_moves(self.selected_position, self.board)

        return valid_moves

    def get_current_colors_turn(self):
        return self.colors[self.turn_index]

    def change_current_colors_turn(self):
        self.turn_index = (self.turn_index % len(self.colors)) - 1

