from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel

from ...domain import PieceColor, PieceType
from ..theme import ACCENT_PRIMARY_HOVER, TEXT_SECONDARY, card_stylesheet, make_font

PIECE_VALUES = {
    PieceType.QUEEN: 9,
    PieceType.ROOK: 5,
    PieceType.BISHOP: 3,
    PieceType.KNIGHT: 3,
    PieceType.PAWN: 1,
    PieceType.KING: 0,
}

PIECE_SORT_ORDER = {
    PieceType.QUEEN: 0,
    PieceType.ROOK: 1,
    PieceType.BISHOP: 2,
    PieceType.KNIGHT: 3,
    PieceType.PAWN: 4,
    PieceType.KING: 5,
}


class CapturedPiecesBar(QFrame):
    """Compact card displaying pieces captured by one player and material lead."""

    def __init__(self, player_color: PieceColor, parent=None):
        super().__init__(parent)
        self.player_color = player_color
        self.setObjectName("CapturedBar")
        self.setFixedHeight(40)
        self.setStyleSheet(card_stylesheet("CapturedBar"))

        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 5, 14, 5)
        layout.setSpacing(10)

        swatch = QLabel()
        swatch.setFixedSize(12, 12)
        if player_color == PieceColor.WHITE:
            swatch.setStyleSheet(
                "background-color: #f8f9fa; border: 1px solid #95a5a6; border-radius: 6px;"
            )
            title_text = "White captured"
        else:
            swatch.setStyleSheet(
                "background-color: #1c2630; border: 1px solid #95a5a6; border-radius: 6px;"
            )
            title_text = "Black captured"
        layout.addWidget(swatch)

        title = QLabel(title_text)
        title.setFont(make_font(11, bold=True))
        title.setStyleSheet(
            f"color: {TEXT_SECONDARY}; background-color: transparent; border: none;"
        )
        title.setFixedWidth(102)
        layout.addWidget(title)

        self.tray_frame = QFrame()
        self.tray_frame.setStyleSheet(
            """
            QFrame {
                background-color: #5b7288;
                border: none;
                border-radius: 6px;
            }
            """
        )
        self.tray_layout = QHBoxLayout(self.tray_frame)
        self.tray_layout.setContentsMargins(8, 2, 8, 2)
        self.tray_layout.setSpacing(2)

        self.empty_label = QLabel("None")
        self.empty_label.setFont(make_font(10))
        self.empty_label.setStyleSheet(
            "color: #d6e0ea; background-color: transparent; border: none;"
        )
        self.tray_layout.addWidget(self.empty_label)
        self.tray_layout.addStretch(1)

        layout.addWidget(self.tray_frame, stretch=1)

        self.advantage_label = QLabel("")
        self.advantage_label.setFont(make_font(11, bold=True))
        self.advantage_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.advantage_label.setMinimumWidth(34)
        self.advantage_label.setStyleSheet(
            f"color: {ACCENT_PRIMARY_HOVER}; background-color: transparent; border: none;"
        )
        layout.addWidget(self.advantage_label)

        self._piece_labels: list[QLabel] = []

    def update_captures(self, pieces: list, advantage: int, icon_lookup) -> None:
        """Refresh the captured piece sprites and material lead badge."""
        for lbl in self._piece_labels:
            self.tray_layout.removeWidget(lbl)
            lbl.deleteLater()
        self._piece_labels.clear()

        if not pieces:
            self.empty_label.show()
        else:
            self.empty_label.hide()
            sorted_pieces = sorted(
                pieces, key=lambda p: PIECE_SORT_ORDER.get(p.get_type(), 99)
            )
            for idx, piece in enumerate(sorted_pieces):
                pixmap = icon_lookup(piece.get_color(), piece.get_type(), 22)
                lbl = QLabel()
                lbl.setFixedSize(22, 22)
                lbl.setAlignment(Qt.AlignCenter)
                lbl.setStyleSheet("background-color: transparent; border: none;")
                if not pixmap.isNull():
                    lbl.setPixmap(pixmap)
                self.tray_layout.insertWidget(idx + 1, lbl)
                self._piece_labels.append(lbl)

        self.advantage_label.setText(f"+{advantage}" if advantage > 0 else "")
