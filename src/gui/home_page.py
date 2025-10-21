import sys
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QRadioButton, QPushButton, QButtonGroup, QFrame)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap, QFont
import pathlib

current_path = pathlib.Path(__file__).parent.resolve()
PHOTO_PATH = str(current_path.parent.parent / 'Chess_pieces') + '/'

class HomePage(QWidget):
    # Signal to emit when game should start
    game_started = Signal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Chess Game')
        self.setFixedSize(600, 500)
        self.setStyleSheet("background-color: #2c3e50;")
        
        self.game_mode = "human"  # Default mode
        self.callback = None
        
        self._create_widgets()
        
    def _create_widgets(self):
        # Main layout
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(40, 40, 40, 40)
        main_layout.setSpacing(30)
        
        # Title
        title_label = QLabel("Chess Game")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFont(QFont("Arial", 24, QFont.Bold))
        title_label.setStyleSheet("color: white; margin-bottom: 20px;")
        main_layout.addWidget(title_label)
        
        # Logo section
        logo_layout = QHBoxLayout()
        logo_layout.setAlignment(Qt.AlignCenter)
        
        try:
            # Try to load chess logo
            pixmap = QPixmap(PHOTO_PATH + 'chess_logo.png')
            if not pixmap.isNull():
                pixmap = pixmap.scaled(150, 150, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                logo_label = QLabel()
                logo_label.setPixmap(pixmap)
                logo_label.setAlignment(Qt.AlignCenter)
                logo_layout.addWidget(logo_label)
            else:
                raise FileNotFoundError
        except:
            # Logo not found, display chess symbols
            logo_label = QLabel("♞ ♟ ♚ ♛ ♝ ♜")
            logo_label.setAlignment(Qt.AlignCenter)
            logo_label.setFont(QFont("Arial", 30))
            logo_label.setStyleSheet("color: white;")
            logo_layout.addWidget(logo_label)
        
        main_layout.addLayout(logo_layout)
        
        # Game mode selection frame
        mode_frame = QFrame()
        mode_frame.setStyleSheet("""
            QFrame {
                background-color: #34495e;
                border-radius: 10px;
                padding: 20px;
            }
        """)
        
        mode_layout = QVBoxLayout(mode_frame)
        mode_layout.setSpacing(15)
        
        # Mode selection title
        mode_title = QLabel("Select Game Mode:")
        mode_title.setFont(QFont("Arial", 14, QFont.Bold))
        mode_title.setStyleSheet("color: white; margin-bottom: 10px;")
        mode_layout.addWidget(mode_title)
        
        # Radio buttons for game mode
        self.button_group = QButtonGroup()
        
        self.human_radio = QRadioButton("Human vs Human")
        self.human_radio.setChecked(True)  # Default selection
        self.human_radio.setFont(QFont("Arial", 12))
        self.human_radio.setStyleSheet("""
            QRadioButton {
                color: white;
                spacing: 10px;
            }
            QRadioButton::indicator {
                width: 15px;
                height: 15px;
            }
            QRadioButton::indicator:unchecked {
                border: 2px solid #bdc3c7;
                border-radius: 7px;
                background-color: transparent;
            }
            QRadioButton::indicator:checked {
                border: 2px solid #27ae60;
                border-radius: 7px;
                background-color: #27ae60;
            }
        """)
        self.human_radio.toggled.connect(lambda checked: self._on_mode_change("human") if checked else None)
        
        self.bot_radio = QRadioButton("Human vs Bot")
        self.bot_radio.setFont(QFont("Arial", 12))
        self.bot_radio.setStyleSheet(self.human_radio.styleSheet())
        self.bot_radio.toggled.connect(lambda checked: self._on_mode_change("bot") if checked else None)
        
        self.button_group.addButton(self.human_radio)
        self.button_group.addButton(self.bot_radio)
        
        mode_layout.addWidget(self.human_radio)
        mode_layout.addWidget(self.bot_radio)
        
        main_layout.addWidget(mode_frame)
        
        # Start button
        start_button = QPushButton("Start Game")
        start_button.setFont(QFont("Arial", 14, QFont.Bold))
        start_button.setFixedHeight(50)
        start_button.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                border-radius: 25px;
                padding: 10px 20px;
            }
            QPushButton:hover {
                background-color: #2ecc71;
            }
            QPushButton:pressed {
                background-color: #1e8449;
            }
        """)
        start_button.clicked.connect(self.start_game)
        
        # Center the start button
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        button_layout.addWidget(start_button)
        button_layout.addStretch()
        
        main_layout.addLayout(button_layout)
        main_layout.addStretch()  # Push everything up
        
        self.setLayout(main_layout)
        
    def _on_mode_change(self, mode):
        """Handle game mode selection change"""
        self.game_mode = mode
        print(f"Game mode changed to: {mode}")
        
    def start_game(self):
        """Handle start game button click"""
        print(f"Starting game in {self.game_mode} mode")
        
        self.game_started.emit(self.game_mode)

