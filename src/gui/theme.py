import pathlib
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QIcon, QPixmap

from ..domain import PieceColor, PieceType

ASSETS_DIR = pathlib.Path(__file__).resolve().parent.parent.parent / "assets" / "pieces"

WINDOW_TITLE = "Chess Game"
DEFAULT_WINDOW_WIDTH = 760
DEFAULT_WINDOW_HEIGHT = 780
MIN_WINDOW_WIDTH = 560
MIN_WINDOW_HEIGHT = 600

# Unified color palette
BG_PRIMARY = "#243447"
BG_SURFACE = "#304459"
BG_SURFACE_ALT = "#2a3b4e"
BORDER_SUBTLE = "#415a75"

TEXT_PRIMARY = "#ecf0f1"
TEXT_SECONDARY = "#b0c4d8"
TEXT_MUTED = "#8fa6bc"

ACCENT_PRIMARY = "#27ae60"
ACCENT_PRIMARY_HOVER = "#2ecc71"
ACCENT_PRIMARY_PRESSED = "#1e8449"

BTN_SECONDARY = "#3b536b"
BTN_SECONDARY_HOVER = "#486581"
BTN_SECONDARY_PRESSED = "#2e4154"

DANGER_BG = "#c0392b"
WARNING_BG = "#d35400"

# Chessboard square palette
SQUARE_LIGHT = "#F0D9B5"
SQUARE_LIGHT_HOVER = "#F6E5C8"
SQUARE_DARK = "#B58863"
SQUARE_DARK_HOVER = "#C39772"

SQUARE_SELECTED_LIGHT = "#D5D962"
SQUARE_SELECTED_DARK = "#B2B747"

SQUARE_VALID_LIGHT = "#A8D582"
SQUARE_VALID_LIGHT_HOVER = "#95C96B"
SQUARE_VALID_DARK = "#7CA85C"
SQUARE_VALID_DARK_HOVER = "#6C994C"

SQUARE_CHECK = "#E0635A"
SQUARE_CHECK_HOVER = "#EA7870"

FONT_FAMILY = "Helvetica Neue, Segoe UI, Arial, sans-serif"

PIECE_ASSET_FILENAMES = {
    (PieceColor.WHITE, PieceType.PAWN): "duck_white_pawn.png",
    (PieceColor.WHITE, PieceType.KNIGHT): "duck_white_knight.png",
    (PieceColor.WHITE, PieceType.BISHOP): "duck_white_bishop.png",
    (PieceColor.WHITE, PieceType.ROOK): "duck_white_rook.png",
    (PieceColor.WHITE, PieceType.QUEEN): "duck_white_queen.png",
    (PieceColor.WHITE, PieceType.KING): "duck_white_king.png",
    (PieceColor.BLACK, PieceType.PAWN): "duck_black_pawn.png",
    (PieceColor.BLACK, PieceType.KNIGHT): "duck_black_knight.png",
    (PieceColor.BLACK, PieceType.BISHOP): "duck_black_bishop.png",
    (PieceColor.BLACK, PieceType.ROOK): "duck_black_rook.png",
    (PieceColor.BLACK, PieceType.QUEEN): "duck_black_queen.png",
    (PieceColor.BLACK, PieceType.KING): "duck_black_king.png",
}


class PieceAssetStore:
    """Loads chess piece sprites once and caches smoothly scaled pixmaps and icons."""

    def __init__(self, assets_dir: pathlib.Path = ASSETS_DIR):
        self._raw_pixmaps: dict[tuple[PieceColor, PieceType], QPixmap] = {}
        self._scaled_pixmaps: dict[tuple[PieceColor, PieceType, int], QPixmap] = {}
        self._scaled_icons: dict[tuple[PieceColor, PieceType, int], QIcon] = {}

        for key, filename in PIECE_ASSET_FILENAMES.items():
            path = assets_dir / filename
            self._raw_pixmaps[key] = QPixmap(str(path)) if path.exists() else QPixmap()

    def get_pixmap(self, color: PieceColor, piece_type: PieceType, size_px: int) -> QPixmap:
        cache_key = (color, piece_type, size_px)
        if cache_key not in self._scaled_pixmaps:
            raw = self._raw_pixmaps.get((color, piece_type))
            if raw is not None and not raw.isNull():
                self._scaled_pixmaps[cache_key] = raw.scaled(
                    size_px, size_px, Qt.KeepAspectRatio, Qt.SmoothTransformation
                )
            else:
                self._scaled_pixmaps[cache_key] = QPixmap()
        return self._scaled_pixmaps[cache_key]

    def get_icon(self, color: PieceColor, piece_type: PieceType, size_px: int) -> QIcon:
        cache_key = (color, piece_type, size_px)
        if cache_key not in self._scaled_icons:
            pixmap = self.get_pixmap(color, piece_type, size_px)
            self._scaled_icons[cache_key] = (
                QIcon(pixmap) if not pixmap.isNull() else QIcon()
            )
        return self._scaled_icons[cache_key]

    def clear_scaled_cache(self) -> None:
        self._scaled_pixmaps.clear()
        self._scaled_icons.clear()


def make_font(size: int, bold: bool = False) -> QFont:
    """Create a consistent application font."""
    font = QFont()
    font.setFamilies(["Helvetica Neue", "Segoe UI", "Arial"])
    font.setPointSize(size)
    font.setBold(bold)
    return font


def load_app_icon() -> QIcon:
    """Load the window/application chess icon."""
    icon_path = ASSETS_DIR / "duck_white_king.png"
    if icon_path.exists():
        pixmap = QPixmap(str(icon_path))
        if not pixmap.isNull():
            return QIcon(pixmap.scaled(64, 64, Qt.KeepAspectRatio, Qt.SmoothTransformation))
    return QIcon()


def apply_window_defaults(widget) -> None:
    """Apply consistent title, icon, sizing, and base styling to a top-level window."""
    widget.setWindowTitle(WINDOW_TITLE)
    icon = load_app_icon()
    if not icon.isNull():
        widget.setWindowIcon(icon)
    widget.setMinimumSize(MIN_WINDOW_WIDTH, MIN_WINDOW_HEIGHT)
    widget.resize(DEFAULT_WINDOW_WIDTH, DEFAULT_WINDOW_HEIGHT)
    widget.setStyleSheet(
        f"""
        QWidget#AppWindow {{
            background-color: {BG_PRIMARY};
            font-family: {FONT_FAMILY};
            color: {TEXT_PRIMARY};
        }}
        """
    )


def card_stylesheet(object_name: str = "CardFrame") -> str:
    return f"""
        QFrame#{object_name} {{
            background-color: {BG_SURFACE};
            border: 1px solid {BORDER_SUBTLE};
            border-radius: 12px;
        }}
    """


PRIMARY_BUTTON_STYLE = f"""
    QPushButton {{
        background-color: {ACCENT_PRIMARY};
        color: #ffffff;
        border: none;
        border-radius: 10px;
        padding: 10px 24px;
    }}
    QPushButton:hover {{
        background-color: {ACCENT_PRIMARY_HOVER};
    }}
    QPushButton:pressed {{
        background-color: {ACCENT_PRIMARY_PRESSED};
    }}
"""

SECONDARY_BUTTON_STYLE = f"""
    QPushButton {{
        background-color: {BTN_SECONDARY};
        color: {TEXT_PRIMARY};
        border: 1px solid {BORDER_SUBTLE};
        border-radius: 8px;
        padding: 8px 16px;
    }}
    QPushButton:hover {{
        background-color: {BTN_SECONDARY_HOVER};
    }}
    QPushButton:pressed {{
        background-color: {BTN_SECONDARY_PRESSED};
    }}
"""

RADIO_BUTTON_STYLE = f"""
    QRadioButton {{
        color: {TEXT_PRIMARY};
        background-color: transparent;
        spacing: 12px;
        padding: 6px 4px;
    }}
    QRadioButton::indicator {{
        width: 16px;
        height: 16px;
    }}
    QRadioButton::indicator:unchecked {{
        border: 2px solid {TEXT_MUTED};
        border-radius: 9px;
        background-color: transparent;
    }}
    QRadioButton::indicator:unchecked:hover {{
        border: 2px solid {TEXT_PRIMARY};
    }}
    QRadioButton::indicator:checked {{
        border: 2px solid {ACCENT_PRIMARY_HOVER};
        border-radius: 9px;
        background-color: {ACCENT_PRIMARY};
    }}
"""
