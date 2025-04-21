

from src.gui import BoardGui, HomePage
from src.domain import Player

def start_chess_game(mode):
    
    home_page.hide()
    game_board = BoardGui()
    game_board.initialize_game(mode)

    

if __name__ == "__main__":
    home_page = HomePage()
    home_page.set_callback(start_chess_game)

    player1 = Player(1)
    player2 = Player(2)
    game_board = BoardGui()
    players = [player1, player2]

    print(game_board)
    game_board.initialize_gui(players)
    print(game_board) 
