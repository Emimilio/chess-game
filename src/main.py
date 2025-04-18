

from gui import BoardGui
from domain import Player, Bot

if __name__ == "__main__":
    player1 = Player(1)
    player2 = Player(2)
    game_board = BoardGui()
    players = [player1, player2]

    print(game_board)
    game_board.Game_GUI(players)
    print(game_board) 
