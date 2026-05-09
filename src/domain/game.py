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

    def select_piece(self, position_clicked: Position):

        self.check_win()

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

                color = self.get_current_colors_turn()
                print(f"king of color: {color} is in check: {self.board.is_king_in_check(color)}")

    def get_valid_moves(self):
        valid_moves = []
        if self.selected_piece is not None:
            valid_moves = self.selected_piece.get_valid_moves(self.selected_position, self.board)

        return valid_moves

    def get_current_colors_turn(self):
        return self.colors[self.turn_index]

    def change_current_colors_turn(self):
        self.turn_index = (self.turn_index % len(self.colors)) - 1

    def check_win(self):

        current_players_color = self.get_current_colors_turn()
        all_players_valid_moves = self.board.get_all_players_valid_moves(current_players_color)
        is_current_players_king_in_check = self.board.is_king_in_check(current_players_color)

        if is_current_players_king_in_check and len(all_players_valid_moves) == 0:
            print(f"GAME WON BY {PieceColor.get_oposit_color(current_players_color)}")
            return True

        if not is_current_players_king_in_check and len(all_players_valid_moves) == 0:
            print(f"GAME ENDED WITH STALE MATE (DRAW)")
            return False

        print("GAME NOT WON")
        return False

