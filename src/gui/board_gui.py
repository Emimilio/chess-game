
from ..domain import Pawn, Knight, Bishop, Rook, Queen, King, ChessError, PieceColor, Controller, PieceType
import tkinter as tk
import pathlib
from PIL import ImageTk as itk

current_path = pathlib.Path(__file__).parent.resolve()

PHOTO_PATH = str(current_path.parent.parent / 'Chess_pieces') + '/'

class BoardGui(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.controller = Controller()

        self.blank = itk.PhotoImage(file=PHOTO_PATH + 'blank.png')
    
        b_pawn = itk.PhotoImage(file=PHOTO_PATH + 'Chess_pdt60.png', master=parent)
        w_pawn = itk.PhotoImage(file=PHOTO_PATH + 'Chess_plt60.png', master=parent)
        b_knight = itk.PhotoImage(file=PHOTO_PATH + 'Chess_ndt60.png', master=parent)
        w_knight = itk.PhotoImage(file=PHOTO_PATH + 'Chess_nlt60.png', master=parent)
        b_bish = itk.PhotoImage(file=PHOTO_PATH + 'Chess_BB.png', master=parent)
        w_bish = itk.PhotoImage(file=PHOTO_PATH + 'Chess_BW.png', master=parent)
        b_rook = itk.PhotoImage(file=PHOTO_PATH + 'Chess_rdt60.png', master=parent)
        w_rook = itk.PhotoImage(file=PHOTO_PATH + 'Chess_rlt60.png', master=parent)
        b_queen = itk.PhotoImage(file=PHOTO_PATH + 'Chess_qdt60.png', master=parent)
        w_queen = itk.PhotoImage(file=PHOTO_PATH + 'Chess_qlt60.png', master=parent)
        b_king = itk.PhotoImage(file=PHOTO_PATH + 'Chess_kdt60.png', master=parent)
        w_king = itk.PhotoImage(file=PHOTO_PATH + 'Chess_klt60.png', master=parent)

        self.pieces_imgs = {
            PieceColor.WHITE: {
                PieceType.PAWN: w_pawn,
                PieceType.KNIGHT: w_knight,
                PieceType.BISHOP: w_bish,
                PieceType.ROOK: w_rook,
                PieceType.QUEEN: w_queen,
                PieceType.KING: w_king
            },
            PieceColor.BLACK: {
                PieceType.PAWN: b_pawn,
                PieceType.KNIGHT: b_knight,
                PieceType.BISHOP: b_bish,
                PieceType.ROOK: b_rook,
                PieceType.QUEEN: b_queen,
                PieceType.KING: b_king
            }
        }

        self.buttons = {}
        self.posi = []
        self.turn = True
        self.piece = None
        self.var = 0
        self.origin = []

    # def __str__(self):
    #     print('')
    #     plato = ''
    #     indice = 8
    #     for line in self.plateau:
    #         indice -= 1
    #         sortie = f"{indice} |"
    #         for case in line:
    #             if case is None:
    #                 sortie += '   '
    #             else:
    #                 sortie += case.__str__()
    #             sortie += '|'

    #         plato += f" {sortie}\n   ---------------------------------\n"
    #     plato += '     a   b   c   d   e   f   g   h\n'
    #     return plato

    def initialize_game(self, mode):
        """
        Mode is eather humain vs humain or humain vs bot
        mode: str = humain or bot
        """
        self.controller.initialize_game(mode)
        self.initialize_gui()
    
    def initialize_gui(self):
        #self.title('grid()')
        #self.geometry('570x570')
        self.config(bg='black')

        board = self.controller.get_board_state()

        for i, line in enumerate(board):
            for j, piece in enumerate(line):
                if (i+j)%2 == 0:
                    tile_color = 'white'
                else:
                    tile_color = 'brown'
                     
                if piece is None:
                    self._add_button(tile_color, i, j, self.blank)
                else:
                    image = self.pieces_imgs.get(PieceColor.WHITE).get(piece)
                    self._add_button(tile_color, i, j, image)
                        
        self.mainloop()

    def _add_button(self, color: str, i: int, j: int, image: tk.PhotoImage) -> None:

        button = tk.Button(self.parent, bg=color, text=f'{j, 7-i}', image=image, command=self._on_click(i, j))
        button.config(command=lambda bt=button: self._on_click(i, j)) 
        button.grid(row=i, column=j)
        self.buttons[(j, 7-i)] = button
    
    def _on_click(self, i, j):
        print(f"button clicked at position: {i}, {j}")
        valid_positions = self.controller.get_valid_moves(i, j)

        self._display_valid_moves(valid_positions)

    def _display_valid_moves(self, valid_positions: list) -> None:
        """
        Display the valid moves of the selected piece
        by changeing the color of the buttons
        
        :param valid_moves: list of valid positions (list contains Position objects)
        """ 
        for position in valid_positions:
            button = self.buttons.get((position.i, position.j))
            print("changing color of button")
            button.config(bg='green')


    
        
