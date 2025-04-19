

class ChessError(Exception):

    def __str__(self):
        return F"ChessError: {self.args[0]}"
        

