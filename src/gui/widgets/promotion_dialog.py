from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QToolButton,
    QVBoxLayout,
)

from ...domain import PieceColor, PieceType
from ..theme import (
    ACCENT_PRIMARY_HOVER,
    BG_PRIMARY,
    BG_SURFACE,
    BORDER_SUBTLE,
    FONT_FAMILY,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    card_stylesheet,
    make_font,
)


class PromotionDialog(QDialog):
    """Themed modal dialog for choosing which piece a promoted pawn becomes."""

    CHOICES = [
        (PieceType.QUEEN, "Queen"),
        (PieceType.ROOK, "Rook"),
        (PieceType.BISHOP, "Bishop"),
        (PieceType.KNIGHT, "Knight"),
    ]

    def __init__(self, piece_color: PieceColor, icon_lookup, parent=None):
        super().__init__(parent)
        self.selected_piece_type = PieceType.QUEEN
        self.choice_buttons: dict[PieceType, QToolButton] = {}

        self.setWindowTitle("Promote Pawn")
        self.setModal(True)
        self.setFixedSize(420, 210)
        self.setStyleSheet(
            f"""
            QDialog {{
                background-color: {BG_PRIMARY};
                font-family: {FONT_FAMILY};
                color: {TEXT_PRIMARY};
            }}
            """
        )

        outer = QVBoxLayout(self)
        outer.setContentsMargins(18, 18, 18, 18)

        card = QFrame()
        card.setObjectName("PromoCard")
        card.setStyleSheet(card_stylesheet("PromoCard"))
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(18, 16, 18, 16)
        card_layout.setSpacing(12)

        title = QLabel("Pawn Promotion")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(make_font(15, bold=True))
        title.setStyleSheet(
            f"color: {TEXT_PRIMARY}; background-color: transparent; border: none;"
        )
        card_layout.addWidget(title)

        subtitle = QLabel("Choose a piece to upgrade your pawn:")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setFont(make_font(11))
        subtitle.setStyleSheet(
            f"color: {TEXT_SECONDARY}; background-color: transparent; border: none;"
        )
        card_layout.addWidget(subtitle)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        for piece_type, label_text in self.CHOICES:
            btn = QToolButton()
            btn.setText(label_text)
            btn.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
            btn.setIcon(icon_lookup(piece_color, piece_type, 46))
            btn.setIconSize(QSize(46, 46))
            btn.setFixedSize(82, 86)
            btn.setFont(make_font(11, bold=True))
            btn.setCursor(Qt.PointingHandCursor)
            btn.setStyleSheet(
                f"""
                QToolButton {{
                    background-color: #5b7288;
                    color: {TEXT_PRIMARY};
                    border: 1px solid {BORDER_SUBTLE};
                    border-radius: 10px;
                    padding: 6px;
                }}
                QToolButton:hover {{
                    background-color: #6b849c;
                    border: 2px solid {ACCENT_PRIMARY_HOVER};
                }}
                QToolButton:pressed {{
                    background-color: {BG_SURFACE};
                }}
                """
            )
            btn.clicked.connect(
                lambda _checked=False, pt=piece_type: self._select(pt)
            )
            btn_row.addWidget(btn)
            self.choice_buttons[piece_type] = btn

        card_layout.addLayout(btn_row)
        outer.addWidget(card)

    def _select(self, piece_type: PieceType) -> None:
        self.selected_piece_type = piece_type
        self.accept()
