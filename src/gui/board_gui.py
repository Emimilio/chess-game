
from ..domain import Pawn, Knight, Bishop, Rook, Queen, King, ChessError, PieceColor, Controller, PieceType
import tkinter as tk
import pathlib
from PIL import ImageTk as itk

current_path = pathlib.Path(__file__).parent.resolve()

PHOTO_PATH = str(current_path.parent.parent / 'Chess_pieces') + '/'

class BoardGui:
    def __init__(self):
        self.controller = Controller()

        self.root = tk.Tk()
        self.blank = itk.PhotoImage(file=PHOTO_PATH + 'blank.png')

        b_pawn = itk.PhotoImage(file=PHOTO_PATH + 'Chess_pdt60.png')
        w_pawn = itk.PhotoImage(file=PHOTO_PATH + 'Chess_plt60.png')
        b_knight = itk.PhotoImage(file=PHOTO_PATH + 'Chess_ndt60.png')
        w_knight = itk.PhotoImage(file=PHOTO_PATH + 'Chess_nlt60.png')
        b_bish = itk.PhotoImage(file=PHOTO_PATH + 'Chess_BB.png')
        w_bish = itk.PhotoImage(file=PHOTO_PATH + 'Chess_BW.png')
        b_rook = itk.PhotoImage(file=PHOTO_PATH + 'Chess_rdt60.png')
        w_rook = itk.PhotoImage(file=PHOTO_PATH + 'Chess_rlt60.png')
        b_queen = itk.PhotoImage(file=PHOTO_PATH + 'Chess_qdt60.png')
        w_queen = itk.PhotoImage(file=PHOTO_PATH + 'Chess_qlt60.png')
        b_king = itk.PhotoImage(file=PHOTO_PATH + 'Chess_kdt60.png')
        w_king = itk.PhotoImage(file=PHOTO_PATH + 'Chess_klt60.png')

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
        self.root.title('grid()')
        self.root.geometry('570x570')
        self.root.config(bg='black')

        frame = tk.Frame(self.root)
        frame.grid(padx=20, pady=20)

        board = self.controller.get_board_state()

        for i, line in enumerate(board):
            for j, piece in enumerate(line):
                if (i+j)%2 == 0:
                    tile_color = 'white'
                else:
                    tile_color = 'brown'
                     
                if piece is None:
                    self._add_button(frame, tile_color, i, j, self.blank)
                else:
                    image = self.pieces_imgs.get(PieceColor.WHITE).get(piece)
                    self._add_button(frame, tile_color, i, j, image)
                        
        self.root.mainloop()

    def _add_button(self, frame: tk.Frame, color: str, i: int, j: int, image: tk.PhotoImage) -> None:

        button = tk.Button(frame, bg=color, text=f'{j, 7-i}', image=image, command=self._on_click(i, j))
        button.config(command=lambda bt=button: self._on_click(button)) 
        button.grid(row=i, column=j)
        self.buttons[(j, 7-i)] = button
    
    def _on_click(self, i, j):
        print(f"button clicked at position: {i}, {j}")
        
    
        
