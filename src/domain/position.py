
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
    
