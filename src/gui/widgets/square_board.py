from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QWidget,
)

from ..theme import BORDER_SUBTLE, TEXT_MUTED, make_font


class ChessSquareButton(QPushButton):
    """Square button forwarding mouse events for drag-and-drop and click-to-move."""

    def __init__(self, row: int, col: int, interaction_handler, parent=None):
        super().__init__(parent)
        self.row = row
        self.col = col
        self._handler = interaction_handler

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._handler._on_square_press(
                self.row, self.col, event.globalPosition().toPoint()
            )
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._handler._on_square_press(
                self.row, self.col, event.globalPosition().toPoint()
            )
            event.accept()
            return
        super().mouseDoubleClickEvent(event)

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.LeftButton:
            self._handler._on_square_drag_move(event.globalPosition().toPoint())
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._handler._on_square_release(
                self.row, self.col, event.globalPosition().toPoint()
            )
            event.accept()
            return
        super().mouseReleaseEvent(event)


class SquareBoardContainer(QWidget):
    """Centers a strictly square 8x8 chessboard with zero spacing at any window size."""

    def __init__(self, on_square_resized=None, parent=None):
        super().__init__(parent)
        self._on_square_resized = on_square_resized
        self._current_square_size = 64

        self.setMinimumSize(8 * 42 + 44, 8 * 42 + 44)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        self.board_frame = QFrame(self)
        self.board_frame.setObjectName("BoardFrame")
        self.board_frame.setStyleSheet(
            f"""
            QFrame#BoardFrame {{
                background-color: #1b2836;
                border: 1px solid {BORDER_SUBTLE};
                border-radius: 10px;
            }}
            """
        )

        self.grid_widget = QWidget(self.board_frame)
        self.grid_widget.setStyleSheet("background-color: transparent;")
        self.grid_layout = QGridLayout(self.grid_widget)
        self.grid_layout.setContentsMargins(0, 0, 0, 0)
        self.grid_layout.setSpacing(0)

        for idx in range(8):
            self.grid_layout.setRowStretch(idx, 1)
            self.grid_layout.setColumnStretch(idx, 1)

        coord_font = make_font(10, bold=True)
        coord_style = f"color: {TEXT_MUTED}; background-color: transparent; border: none;"

        self.rank_labels = [self._make_coord_label(str(8 - r), coord_font, coord_style) for r in range(8)]
        self.file_labels = [
            self._make_coord_label(chr(ord("a") + c), coord_font, coord_style)
            for c in range(8)
        ]

    def _make_coord_label(self, text: str, font, style: str) -> QLabel:
        lbl = QLabel(text, self.board_frame)
        lbl.setAlignment(Qt.AlignCenter)
        lbl.setFont(font)
        lbl.setStyleSheet(style)
        return lbl

    @property
    def square_size(self) -> int:
        return self._current_square_size

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._relayout_board()

    def _relayout_board(self) -> None:
        outer_pad = 4
        coord_left = 24
        coord_bottom = 24
        coord_top = 12
        coord_right = 14

        avail_w = max(8 * 32, self.width() - 2 * outer_pad - coord_left - coord_right)
        avail_h = max(8 * 32, self.height() - 2 * outer_pad - coord_top - coord_bottom)

        square_size = max(32, min(avail_w, avail_h) // 8)
        grid_side = square_size * 8

        frame_w = grid_side + coord_left + coord_right
        frame_h = grid_side + coord_top + coord_bottom
        frame_x = max(0, (self.width() - frame_w) // 2)
        frame_y = max(0, (self.height() - frame_h) // 2)

        self.board_frame.setGeometry(frame_x, frame_y, frame_w, frame_h)
        self.grid_widget.setGeometry(coord_left, coord_top, grid_side, grid_side)

        for r, lbl in enumerate(self.rank_labels):
            lbl.setGeometry(4, coord_top + r * square_size, coord_left - 6, square_size)

        for c, lbl in enumerate(self.file_labels):
            lbl.setGeometry(
                coord_left + c * square_size,
                coord_top + grid_side + 2,
                square_size,
                coord_bottom - 4,
            )

        if square_size != self._current_square_size:
            self._current_square_size = square_size
            if self._on_square_resized:
                self._on_square_resized(square_size)
