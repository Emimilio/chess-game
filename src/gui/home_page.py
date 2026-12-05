from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QButtonGroup,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QRadioButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from ..domain import BotDifficulty, PieceColor, PieceType
from .theme import (
    ACCENT_PRIMARY,
    BG_SURFACE,
    BG_SURFACE_ALT,
    BORDER_SUBTLE,
    PRIMARY_BUTTON_STYLE,
    RADIO_BUTTON_STYLE,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    PieceAssetStore,
    apply_window_defaults,
    card_stylesheet,
    make_font,
)


class HomePage(QWidget):
    """Initial mode-selection window."""

    game_started = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("AppWindow")
        apply_window_defaults(self)

        self.game_mode = "human"
        self.bot_difficulty = BotDifficulty.MEDIUM
        self._assets = PieceAssetStore()
        self._create_widgets()

    def _create_widgets(self) -> None:
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(32, 32, 32, 32)
        outer_layout.addStretch(1)

        center_row = QHBoxLayout()
        center_row.addStretch(1)

        container = QFrame()
        container.setObjectName("HomeContainer")
        container.setMinimumWidth(380)
        container.setMaximumWidth(480)
        container.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        container.setStyleSheet(card_stylesheet("HomeContainer"))

        main_layout = QVBoxLayout(container)
        main_layout.setContentsMargins(36, 36, 36, 36)
        main_layout.setSpacing(22)

        main_layout.addLayout(self._build_emblem())
        main_layout.addLayout(self._build_title_block())
        main_layout.addWidget(self._build_mode_card())
        main_layout.addWidget(self._build_start_button())

        center_row.addWidget(container)
        center_row.addStretch(1)

        outer_layout.addLayout(center_row)
        outer_layout.addStretch(1)

    def _build_emblem(self) -> QHBoxLayout:
        logo_layout = QHBoxLayout()
        logo_layout.setAlignment(Qt.AlignCenter)

        king_pixmap = self._assets.get_pixmap(PieceColor.WHITE, PieceType.KING, 56)
        if not king_pixmap.isNull():
            emblem = QFrame()
            emblem.setFixedSize(88, 88)
            emblem.setStyleSheet(
                f"""
                QFrame {{
                    background-color: {BG_SURFACE_ALT};
                    border: 1px solid {BORDER_SUBTLE};
                    border-radius: 44px;
                }}
                """
            )
            emblem_layout = QVBoxLayout(emblem)
            emblem_layout.setContentsMargins(0, 0, 0, 0)
            emblem_layout.setAlignment(Qt.AlignCenter)

            logo_label = QLabel()
            logo_label.setPixmap(king_pixmap)
            logo_label.setAlignment(Qt.AlignCenter)
            logo_label.setStyleSheet("background-color: transparent; border: none;")
            emblem_layout.addWidget(logo_label)
            logo_layout.addWidget(emblem)
        else:
            logo_label = QLabel("♞ ♟ ♚ ♛ ♝ ♜")
            logo_label.setAlignment(Qt.AlignCenter)
            logo_label.setFont(make_font(28))
            logo_label.setStyleSheet(f"color: {TEXT_PRIMARY}; background-color: transparent;")
            logo_layout.addWidget(logo_label)

        return logo_layout

    def _build_title_block(self) -> QVBoxLayout:
        title_block = QVBoxLayout()
        title_block.setSpacing(6)

        title_label = QLabel("Chess Game")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFont(make_font(24, bold=True))
        title_label.setStyleSheet(f"color: {TEXT_PRIMARY}; background-color: transparent;")
        title_block.addWidget(title_label)

        subtitle_label = QLabel("Select a mode to start playing")
        subtitle_label.setAlignment(Qt.AlignCenter)
        subtitle_label.setFont(make_font(12))
        subtitle_label.setStyleSheet(f"color: {TEXT_SECONDARY}; background-color: transparent;")
        title_block.addWidget(subtitle_label)

        return title_block

    def _build_mode_card(self) -> QFrame:
        mode_frame = QFrame()
        mode_frame.setObjectName("ModeFrame")
        mode_frame.setStyleSheet(
            f"""
            QFrame#ModeFrame {{
                background-color: {BG_SURFACE_ALT};
                border: 1px solid {BORDER_SUBTLE};
                border-radius: 10px;
            }}
            """
        )

        mode_layout = QVBoxLayout(mode_frame)
        mode_layout.setContentsMargins(20, 16, 20, 16)
        mode_layout.setSpacing(10)

        mode_title = QLabel("Game Mode")
        mode_title.setFont(make_font(13, bold=True))
        mode_title.setStyleSheet(f"color: {TEXT_SECONDARY}; background-color: transparent;")
        mode_layout.addWidget(mode_title)

        self.button_group = QButtonGroup(self)

        self.human_radio = self._make_mode_radio("Human vs Human", "human", checked=True)
        self.bot_radio = self._make_mode_radio(
            "Human vs Bot (Stockfish)", "bot", checked=False
        )

        self.button_group.addButton(self.human_radio)
        self.button_group.addButton(self.bot_radio)

        mode_layout.addWidget(self.human_radio)
        mode_layout.addWidget(self.bot_radio)

        # Stockfish difficulty row (enabled when Bot mode is selected)
        self.difficulty_row = QWidget()
        self.difficulty_row.setStyleSheet("background-color: transparent;")
        diff_layout = QHBoxLayout(self.difficulty_row)
        diff_layout.setContentsMargins(28, 2, 0, 0)
        diff_layout.setSpacing(10)

        diff_label = QLabel("Difficulty:")
        diff_label.setFont(make_font(11, bold=True))
        diff_label.setStyleSheet(f"color: {TEXT_SECONDARY}; background-color: transparent;")
        diff_layout.addWidget(diff_label)

        self.difficulty_combo = QComboBox()
        self.difficulty_combo.setFont(make_font(11))
        self.difficulty_combo.setCursor(Qt.PointingHandCursor)
        for diff in BotDifficulty:
            self.difficulty_combo.addItem(diff.label, diff)
        self.difficulty_combo.setCurrentIndex(1)  # Medium
        self.difficulty_combo.setStyleSheet(
            f"""
            QComboBox {{
                background-color: {BG_SURFACE};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER_SUBTLE};
                border-radius: 6px;
                padding: 4px 10px;
                min-width: 130px;
            }}
            QComboBox:disabled {{
                color: #6f859b;
            }}
            QComboBox QAbstractItemView {{
                background-color: {BG_SURFACE};
                color: {TEXT_PRIMARY};
                selection-background-color: {ACCENT_PRIMARY};
            }}
            """
        )
        self.difficulty_combo.currentIndexChanged.connect(self._on_difficulty_change)
        diff_layout.addWidget(self.difficulty_combo)
        diff_layout.addStretch(1)

        self.difficulty_row.setEnabled(False)
        mode_layout.addWidget(self.difficulty_row)

        return mode_frame

    def _make_mode_radio(self, label: str, mode: str, checked: bool) -> QRadioButton:
        radio = QRadioButton(label)
        radio.setChecked(checked)
        radio.setFont(make_font(13))
        radio.setCursor(Qt.PointingHandCursor)
        radio.setStyleSheet(RADIO_BUTTON_STYLE)
        radio.toggled.connect(lambda is_on: self._on_mode_change(mode) if is_on else None)
        return radio

    def _build_start_button(self) -> QPushButton:
        start_button = QPushButton("Start Game")
        start_button.setFont(make_font(14, bold=True))
        start_button.setFixedHeight(48)
        start_button.setCursor(Qt.PointingHandCursor)
        start_button.setStyleSheet(PRIMARY_BUTTON_STYLE)
        start_button.clicked.connect(self.start_game)
        return start_button

    def _on_mode_change(self, mode: str) -> None:
        self.game_mode = mode
        if hasattr(self, "difficulty_row"):
            self.difficulty_row.setEnabled(mode == "bot")

    def _on_difficulty_change(self, index: int) -> None:
        selected = self.difficulty_combo.itemData(index)
        if isinstance(selected, BotDifficulty):
            self.bot_difficulty = selected

    def start_game(self) -> None:
        self.game_started.emit(self.game_mode)
