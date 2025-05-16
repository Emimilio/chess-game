from __future__ import annotations

BOARD_SIZE = 8

class Position:

    def __init__(self, i: int, j: int):
        """
        get the index of the piece on the board
        and convert it to the x and y coordinates
        """
        self.i = i
        self.j = j
        self.x = i
        self.y = BOARD_SIZE - j - 1

    def __add__(self, other: Position) -> Position:
        return Position(self.i + other.i, self.j + other.j)
    
    def __radd__(self, other: Position) -> Position:
        return Position(self.i + other.i, self.j + other.j)
    
    def __sub__(self, other: Position) -> Position:
        return Position(self.i - other.i, self.j - other.j)
    
    def __rsub__(self, other: Position) -> Position:
        return Position(self.i - other.i, self.j - other.j)
    
    def is_in_board(self) -> bool:
        """
        Check if the position is in the chess board
        :return: True if the position is in the chess board, False otherwise
        """
        return self.i > 0 and self.j > 0 and self.i < BOARD_SIZE and self.j < BOARD_SIZE
    
