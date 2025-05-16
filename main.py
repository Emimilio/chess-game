
import tkinter as tk
from src.gui import BoardGui, HomePage
from src.domain import Player

def start_chess_game(mode):
    
    home_page.hide()
    game_board = BoardGui(top)
    game_board.initialize_game(mode)

    

if __name__ == "__main__":
    root = tk.Tk()
    home_page = HomePage(root)
    home_page.set_callback(start_chess_game)

    top = tk.Toplevel(root)
    game_board = BoardGui(top)

    game_board.initialize_game(mode='human')
