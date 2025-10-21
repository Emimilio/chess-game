from __future__ import annotations

BOARD_SIZE = 8

class Position:

    def __init__(self, x: int, y: int):
        """
        get the index of the piece on the board
        and convert it to the x and y coordinates
        """
        self.i = BOARD_SIZE - y - 1
        self.j = x
        self.x = x
        self.y = y

    def __add__(self, other: Position) -> Position:
        return Position(self.x + other.x, self.y + other.y)
    
    def __radd__(self, other: Position) -> Position:
        return Position(self.x + other.x, self.y + other.y)
    
    def __sub__(self, other: Position) -> Position:
        return Position(self.x - other.x, self.y - other.y)
    
    def __rsub__(self, other: Position) -> Position:
        return Position(self.x - other.x, self.y - other.y)

    def __eq__(self, other: Position) -> bool:
        return self.x == other.x and self.y == other.y
    
    def is_in_board(self) -> bool:
        """
        Check if the position is in the chess board
        :return: True if the position is in the chess board, False otherwise
        """
        return 0 <= self.x < BOARD_SIZE and 0 <= self.y < BOARD_SIZE

    @staticmethod
    def invert_positions(positions: list[Position]) -> list[Position]:
        """
        Invert the vertical position of the positions in the list
        :param positions:
        :return: list of inverted positions
        """
        new_positions = []
        for position in positions:
            new_positions.append(Position(position.x, -position.y))

        return new_positions

    @staticmethod
    def convert_gui_pos_to_chess_position(i: int, j: int) -> Position:
        x = j
        y = BOARD_SIZE - i - 1
        return Position(x, y)