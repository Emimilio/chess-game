# Chess Game

A desktop chess application built with Python and **PySide6**, featuring a responsive full-screen-ready board UI, drag-and-drop and click-to-move controls, captured-piece tracking, and standard chess rules.

## Features

- **Responsive, Consistent UI**: Unified dark-slate theme across the mode-selection menu and game window, with window size and full-screen state preserved when switching screens.
- **Gapless Square Board**: Custom `SquareBoardContainer` keeps the 8×8 board strictly square with zero gaps and smoothly scaled piece sprites at any window size or in full-screen.
- **Dual Move Controls**: Move pieces via **drag-and-drop** (with floating piece preview and valid-target hover highlights) or **click-to-select / click-to-move**.
- **Captured Pieces & Material Lead**: Live trays above and below the board display every piece captured by Black and White along with net material advantage (`+N`).
- **Chess Rules**:
  - Legal move generation and pin/check validation
  - **Castling** (kingside and queenside, verifying unmoved king/rook, clear path, and not castling out of, through, or into check)
  - **En passant** (immediate-turn capture and horizontal pin safety)
  - **Pawn promotion** (modal picker to upgrade a pawn reaching the back rank to a Queen, Rook, Bishop, or Knight)
  - **Check**, **Checkmate**, and **Stalemate** status indicators, plus **New Game** and **Main Menu** controls

> **Note**: `Human vs Human` local play is fully playable; `Human vs Bot` currently launches a local board without an automated bot opponent implemented yet.

## Requirements

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)

## Setup & Running with `uv`

1. Create the `.venv` virtual environment and install dependencies from `pyproject.toml` / `uv.lock`:

```bash
uv sync
```

2. Launch the game:

```bash
uv run python main.py
```

3. Run the unit and GUI test suite:

```bash
QT_QPA_PLATFORM=offscreen uv run python -m unittest discover -s tests -v
```

## Project Structure

```text
chess-game/
├── main.py                       # Application entry point
├── pyproject.toml                # Project metadata and PySide6 dependency
├── uv.lock                       # Locked dependency graph for uv
├── assets/
│   └── pieces/                   # Chess piece PNG sprites
├── src/
│   ├── domain/                   # Pure chess rules & state
│   │   ├── board.py              # Board matrix, move execution, check/castling/en passant
│   │   ├── controller.py         # Facade between GUI and Game
│   │   ├── exceptions.py         # Domain exception types
│   │   ├── game.py               # Turns, captures, promotion, GameStatus
│   │   ├── position.py           # Coordinate & grid conversions
│   │   └── pieces/               # Piece base class & movement rules
│   └── gui/                      # PySide6 presentation layer
│       ├── theme.py              # Palette, styles, window defaults, PieceAssetStore
│       ├── chess_app.py          # Window orchestration
│       ├── home_page.py          # Mode selection window
│       ├── board_gui.py          # Board screen & drag-and-drop handling
│       └── widgets/              # CapturedPiecesBar, PromotionDialog, SquareBoardContainer
└── tests/
    ├── test_domain.py            # Chess rules tests
    └── test_gui.py               # Offscreen PySide6 layout & interaction tests
```
