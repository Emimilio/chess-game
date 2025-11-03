from .pieces import Pawn, Knight, Bishop, Rook, Queen, King, PieceColor, Piece, piece
from .exceptions import ChessError
from .position import Position


class Board:
    def __init__(self):
        white = PieceColor.WHITE
        black = PieceColor.BLACK
        self.board = [
            [Rook(black), Knight(black), Bishop(black), Queen(black), King(black), Bishop(black), Knight(black), Rook(black)],
            [Pawn(black), Pawn(black), Pawn(black), Pawn(black), Pawn(black), Pawn(black), Pawn(black), Pawn(black)],
            [None, None, None, None, None, None, None, None],
            [None, None, None, None, None, None, None, None],
            [None, None, None, None, None, None, None, None],
            [None, None, None, None, None, None, None, None],
            [Pawn(white), Pawn(white), Pawn(white), Pawn(white), Pawn(white), Pawn(white), Pawn(white), Pawn(white)],
            [Rook(white), Knight(white), Bishop(white), Queen(white), King(white), Bishop(white), Knight(white), Rook(white)]
        ]

    def get_board(self) -> list:
        """
        Get the current state of the board
        :return: list of pieces on the board
        """
        return self.board

    def move_piece(self, start_position: Position, end_position: Position):
        piece = self.board[start_position.i][start_position.j]
        self.board[start_position.i][start_position.j] = None
        self.board[end_position.i][end_position.j] = piece

    def get_piece(self, position: Position) -> Piece:
        """
        Get the valid moves for a piece at position (x, y)
        :param position:
        """
        if not position.is_in_board():
            raise ChessError(f"Invalid position: {position.x}, {position.y}")

        return self.board[position.i][position.j]

    def get_piece_position(self, piece_type: PieceColor, piece_color: PieceColor ) -> Position:

        for i, row in enumerate(self.board):
            for j, piece in enumerate(row):

                if piece is None:
                    continue

                if piece.get_color() == piece_color and piece.get_type() == piece_type:
                    return Position.convert_gui_pos_to_chess_position(i, j)

    def is_king_in_check(self, piece_color: PieceColor) -> bool:
        oponnent_color = PieceColor.get_oposit_color(piece_color)

        for i, row in enumerate(self.board):
            for j, piece in enumerate(row):

                if piece is None:
                    continue

                if piece.get_color() == oponnent_color:

                    poisition = Position.convert_gui_pos_to_chess_position(i, j)
                    can_eat_king = piece.can_eat_king(poisition, self)

                    if can_eat_king:
                        return True

        return False

    def get_all_players_valid_moves(self, player_color: PieceColor) -> list:
        valid_moves = []

        for i, row in enumerate(self.board):
            for j, piece in enumerate(row):
                if piece is None:
                    continue

                if piece.get_color() != player_color:
                    continue

                position = Position.convert_gui_pos_to_chess_position(i, j)
                piece_moves = piece.get_valid_moves(position, self)
                valid_moves.extend(piece_moves)

        return valid_moves

    def copy(self):
        new_board = Board()

        board_copy = []
        for row in self.board:
            board_copy.append([])
            for piece in row:
                board_copy[-1].append(piece.copy() if piece is not None else None)

        new_board.board = board_copy
        return new_board



