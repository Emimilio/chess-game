# Chess Game

A desktop chess application built with Python and **PySide6**, featuring a responsive full-screen-ready board UI, drag-and-drop and click-to-move controls, captured-piece tracking, standard chess rules, and **Stockfish** bot support.

## Features

- **Responsive, Consistent UI**: Unified dark-slate theme across the mode-selection menu and game window, with window size and full-screen state preserved when switching screens.
- **Gapless Square Board**: Custom `SquareBoardContainer` keeps the 8×8 board strictly square with zero gaps and smoothly scaled piece sprites at any window size or in full-screen.
- **Dual Move Controls**: Move pieces via **drag-and-drop** (with floating piece preview and valid-target hover highlights) or **click-to-select / click-to-move**.
- **Standard Time Controls & Live Clocks**: Choose from **Bullet** (`1 min`, `1 | 1`, `2 | 1`), **Blitz** (`3 min`, `3 | 2`, `5 min`), **Rapid** (`10 min`, `15 | 10`), **Classical** (`30 min`, `30 | 20`), or **Untimed** (`No Clock`), with live per-player countdown clocks, increment support, low-time warning highlights, and flag/timeout detection.
- **Stockfish Bot Opponent**: Play against **Stockfish** over UCI in **Human vs Bot (Stockfish)** mode with selectable difficulty (**Easy**, **Medium**, **Hard**, **Grandmaster**) and background worker execution so the UI stays responsive.
- **Captured Pieces & Material Lead**: Live trays above and below the board display every piece captured by Black and White along with net material advantage (`+N`).
- **Chess Rules**:
  - Legal move generation and pin/check validation
  - **Castling** (kingside and queenside, verifying unmoved king/rook, clear path, and not castling out of, through, or into check)
  - **En passant** (immediate-turn capture and horizontal pin safety)
  - **Pawn promotion** (modal picker to upgrade a pawn reaching the back rank to a Queen, Rook, Bishop, or Knight)
  - **Check**, **Checkmate**, and **Stalemate** status indicators, plus **New Game** and **Main Menu** controls

## Requirements

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)
- [Stockfish](https://stockfishchess.org/) binary (for Bot mode, e.g. `brew install stockfish` on macOS, or set `STOCKFISH_PATH`)

## Setup & Running with `uv`

1. Install Stockfish (if playing vs Bot):

```bash
brew install stockfish
```

2. Create the `.venv` virtual environment and install dependencies from `pyproject.toml` / `uv.lock`:

```bash
uv sync
```

3. Launch the game:

```bash
uv run python main.py
```

4. Run the unit and GUI test suite:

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
│   │   ├── bot.py                # FEN serialization, UCI parsing, StockfishBot engine client
│   │   ├── controller.py         # Facade between GUI and Game
│   │   ├── exceptions.py         # Domain exception types
│   │   ├── game.py               # Turns, captures, promotion, bot turns, GameStatus
│   │   ├── position.py           # Coordinate & grid conversions
│   │   ├── time_control.py       # Bullet/Blitz/Rapid/Classical/Untimed presets & clock formatting
│   │   └── pieces/               # Piece base class & movement rules
│   └── gui/                      # PySide6 presentation layer
│       ├── theme.py              # Palette, styles, window defaults, PieceAssetStore
│       ├── chess_app.py          # Window orchestration
│       ├── home_page.py          # Mode & difficulty selection window
│       ├── board_gui.py          # Board screen, drag-and-drop, async Stockfish worker
│       └── widgets/              # CapturedPiecesBar, PromotionDialog, SquareBoardContainer
└── tests/
    ├── test_domain.py            # Chess rules & Stockfish FEN/UCI tests
    └── test_gui.py               # Offscreen PySide6 layout, interaction, & bot tests
```
