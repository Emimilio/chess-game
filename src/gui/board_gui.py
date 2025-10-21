from ..domain import PieceColor, Controller, PieceType, Position
from PySide6.QtWidgets import QWidget, QPushButton, QGridLayout
from PySide6.QtGui import QPixmap, QIcon
import pathlib

current_path = pathlib.Path(__file__).parent.resolve()
PHOTO_PATH = str(current_path.parent.parent / 'Chess_pieces') + '/'

class BoardGui(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.controller = Controller()
        
        # Create grid layout
        self.layout = QGridLayout()
        self.setLayout(self.layout)
        
        # Load piece images
        self._load_piece_images()
        
        self.buttons = {}
        self.posi = []
        self.turn = True
        self.piece = None
        self.var = 0
        self.origin = []

    def _load_piece_images(self):
        """Load all chess piece images"""
        try:
            # Load blank image
            self.blank = QPixmap(PHOTO_PATH + 'blank.png')
            
            # Load piece images
            b_pawn = QPixmap(PHOTO_PATH + 'Chess_pdt60.png')
            w_pawn = QPixmap(PHOTO_PATH + 'Chess_plt60.png')
            b_knight = QPixmap(PHOTO_PATH + 'Chess_ndt60.png')
            w_knight = QPixmap(PHOTO_PATH + 'Chess_nlt60.png')
            b_bish = QPixmap(PHOTO_PATH + 'Chess_BB.png')
            w_bish = QPixmap(PHOTO_PATH + 'Chess_BW.png')
            b_rook = QPixmap(PHOTO_PATH + 'Chess_rdt60.png')
            w_rook = QPixmap(PHOTO_PATH + 'Chess_rlt60.png')
            b_queen = QPixmap(PHOTO_PATH + 'Chess_qdt60.png')
            w_queen = QPixmap(PHOTO_PATH + 'Chess_qlt60.png')
            b_king = QPixmap(PHOTO_PATH + 'Chess_kdt60.png')
            w_king = QPixmap(PHOTO_PATH + 'Chess_klt60.png')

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
        except Exception as e:
            print(f"Error loading images: {e}")

    def initialize_game(self, mode):
        """
        Mode is either human vs human or human vs bot
        mode: str = human or bot
        """
        self.controller.initialize_game(mode)
        self.initialize_gui()
    
    def initialize_gui(self):
        """Initialize the chess board GUI"""
        self.setWindowTitle('Chess Game')
        self.setStyleSheet("background-color: black;")
        
        board = self.controller.get_board_state()

        for i, line in enumerate(board):
            for j, piece in enumerate(line):
                if (i+j) % 2 == 0:
                    tile_color = '#F0D9B5'  # Light squares
                else:
                    tile_color = '#B58863'  # Dark squares
                     
                if piece is None:
                    self._add_button(tile_color, i, j, self.blank)
                else:
                    image = self.pieces_imgs.get(piece.get_color()).get(piece.get_type())
                    self._add_button(tile_color, i, j, image)

    def _add_button(self, color: str, i: int, j: int, image: QPixmap) -> None:
        """Add a button to the chess board"""
        button = QPushButton()
        button.setFixedSize(60, 60)  # Set button size
        
        # Set button style
        button.setStyleSheet(f"""
            QPushButton {{
                background-color: {color};
                border: 1px solid #000;
            }}
            QPushButton:hover {{
                border: 2px solid #333;
            }}
        """)
        
        # Set icon if image is provided
        if image and not image.isNull():
            button.setIcon(QIcon(image))
            button.setIconSize(image.size())
        
        # Connect button click to callback
        button.clicked.connect(lambda: self._on_click(i, j))
        
        # Add button to layout and store reference
        self.layout.addWidget(button, i, j)
        self.buttons[(j, i)] = button

    def draw_board(self) -> None:
        """Draw the chess board with current piece positions"""
        board = self.controller.get_board_state()
        
        for i, line in enumerate(board):
            for j, piece in enumerate(line):
                button = self.buttons.get((j, i))
                if button:
                    # Determine tile color
                    if (i+j) % 2 == 0:
                        tile_color = '#F0D9B5'  # Light squares
                    else:
                        tile_color = '#B58863'  # Dark squares
                    
                    # Reset button style to default
                    button.setStyleSheet(f"""
                        QPushButton {{
                            background-color: {tile_color};
                            border: 1px solid #000;
                        }}
                        QPushButton:hover {{
                            border: 2px solid #333;
                        }}
                    """)
                    
                    # Set the appropriate piece image
                    if piece is None:
                        # Empty square - set blank image or no icon
                        if self.blank and not self.blank.isNull():
                            button.setIcon(QIcon(self.blank))
                            button.setIconSize(self.blank.size())
                        else:
                            button.setIcon(QIcon())  # Clear icon
                    else:
                        # Square has a piece - set piece image
                        image = self.pieces_imgs.get(piece.get_color()).get(piece.get_type())
                        if image and not image.isNull():
                            button.setIcon(QIcon(image))
                            button.setIconSize(image.size())
                        else:
                            button.setIcon(QIcon())  # Clear icon if image not found

    def _on_click(self, i, j):
        """Handle button click"""
        print(f"Button clicked at position: {j}, {i}")
        position = Position.convert_gui_pos_to_chess_position(i, j)
        valid_positions = self.controller.get_valid_moves(position)
        self.controller.select_piece(position)

        self.draw_board()
        self._display_valid_moves(valid_positions)

    def _display_valid_moves(self, valid_positions: list) -> None:
        """
        Display the valid moves of the selected piece
        by changing the color of the buttons
        
        :param valid_positions: list of valid positions (list contains Position objects)
        """ 
        # First, reset all buttons to their original colors
        self._reset_button_colors()
        
        for position in valid_positions:
            button = self.buttons.get((position.j, position.i))
            if button:
                # Highlight valid move squares
                button.setStyleSheet("""
                    QPushButton {
                        background-color: lightgreen;
                        border: 3px solid #00AA00;
                    }
                    QPushButton:hover {
                        border: 3px solid #008800;
                    }
                """)

    def _reset_button_colors(self):
        """Reset all buttons to their original chess board colors"""
        board = self.controller.get_board_state()
        for i, line in enumerate(board):
            for j, piece in enumerate(line):
                if (i+j) % 2 == 0:
                    tile_color = '#F0D9B5'  # Light squares
                else:
                    tile_color = '#B58863'  # Dark squares
                    
                button = self.buttons.get((j, i))
                if button:
                    button.setStyleSheet(f"""
                        QPushButton {{
                            background-color: {tile_color};
                            border: 1px solid #000;
                        }}
                        QPushButton:hover {{
                            border: 2px solid #333;
                        }}
                    """)

    def show_board(self):
        """Show the chess board window"""
        self.show()




