import time

from PySide6.QtCore import QPoint, QSize, Qt, QThread, QTimer, Signal
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from ..domain import (
    DEFAULT_TIME_CONTROL,
    BotDifficulty,
    CaptureEvent,
    Controller,
    GameStatus,
    PieceColor,
    PieceType,
    Position,
    StockfishBot,
    TimeControl,
)
from .theme import (
    ACCENT_PRIMARY,
    BG_SURFACE_ALT,
    BORDER_SUBTLE,
    DANGER_BG,
    SECONDARY_BUTTON_STYLE,
    SQUARE_CHECK,
    SQUARE_CHECK_HOVER,
    SQUARE_DARK,
    SQUARE_DARK_HOVER,
    SQUARE_LIGHT,
    SQUARE_LIGHT_HOVER,
    SQUARE_SELECTED_DARK,
    SQUARE_SELECTED_LIGHT,
    SQUARE_VALID_DARK,
    SQUARE_VALID_DARK_HOVER,
    SQUARE_VALID_LIGHT,
    SQUARE_VALID_LIGHT_HOVER,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    WARNING_BG,
    PieceAssetStore,
    apply_window_defaults,
    card_stylesheet,
    make_font,
)
from .widgets import (
    PIECE_VALUES,
    CaptureAnimationOverlay,
    CapturedPiecesBar,
    ChessSquareButton,
    PromotionDialog,
    SquareBoardContainer,
)


class _BotMoveWorker(QThread):
    """Runs Stockfish move calculation off the Qt UI thread."""

    move_ready = Signal(int, object)
    failed = Signal(int, str)

    def __init__(self, generation: int, controller: Controller, parent=None):
        super().__init__(parent)
        self.generation = generation
        self.controller = controller

    def run(self) -> None:
        try:
            move = self.controller.compute_bot_move()
            self.move_ready.emit(self.generation, move)
        except Exception as exc:
            self.failed.emit(self.generation, str(exc))


class BoardGui(QWidget):
    """Main chess gameplay window with responsive board, clocks, captures, and Stockfish."""

    back_to_menu = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("AppWindow")
        apply_window_defaults(self)

        self.controller = Controller()
        self.game_mode = "human"
        self.bot_difficulty = BotDifficulty.MEDIUM
        self.time_control: TimeControl = DEFAULT_TIME_CONTROL
        self._custom_bot: StockfishBot | None = None
        self._assets = PieceAssetStore()
        self._last_valid_moves: list[Position] = []

        self._bot_thinking = False
        self._game_generation = 0
        self._bot_worker: _BotMoveWorker | None = None
        self._active_promo_dialog: PromotionDialog | None = None

        self._clock_timer = QTimer(self)
        self._clock_timer.setInterval(100)
        self._clock_timer.timeout.connect(self._on_clock_tick)
        self._last_clock_tick = time.monotonic()

        self._drag_origin: tuple[int, int] | None = None
        self._press_global_pos: QPoint | None = None
        self._is_dragging = False
        self._press_handled_selection = False
        self._drag_hover_square: tuple[int, int] | None = None
        self._animating_targets: set[tuple[int, int]] = set()

        self.buttons: dict[tuple[int, int], ChessSquareButton] = {}
        self._build_chrome()
        self.layout = self.board_container.grid_layout

        self.animation_overlay = CaptureAnimationOverlay(self)
        self.animation_overlay.setGeometry(0, 0, self.width(), self.height())

        self._drag_preview = QLabel(self)
        self._drag_preview.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self._drag_preview.setAlignment(Qt.AlignCenter)
        self._drag_preview.setStyleSheet("background-color: transparent; border: none;")
        self._drag_preview.hide()

    def _build_chrome(self) -> None:
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(20, 14, 20, 14)
        root_layout.setSpacing(10)

        root_layout.addWidget(self._build_header_card())

        self.black_captured_bar = CapturedPiecesBar(PieceColor.BLACK, parent=self)
        root_layout.addWidget(self.black_captured_bar)

        self.board_container = SquareBoardContainer(
            on_square_resized=self._on_board_resized,
            parent=self,
        )
        root_layout.addWidget(self.board_container, stretch=1)

        self.white_captured_bar = CapturedPiecesBar(PieceColor.WHITE, parent=self)
        root_layout.addWidget(self.white_captured_bar)

    def _build_header_card(self) -> QFrame:
        header_frame = QFrame()
        header_frame.setObjectName("HeaderCard")
        header_frame.setStyleSheet(card_stylesheet("HeaderCard"))

        header_layout = QHBoxLayout(header_frame)
        header_layout.setContentsMargins(16, 10, 16, 10)
        header_layout.setSpacing(12)

        turn_container = QHBoxLayout()
        turn_container.setSpacing(10)

        self.turn_swatch = QLabel()
        self.turn_swatch.setFixedSize(16, 16)
        turn_container.addWidget(self.turn_swatch)

        self.turn_label = QLabel("White's Turn")
        self.turn_label.setFont(make_font(13, bold=True))
        self.turn_label.setStyleSheet(
            f"color: {TEXT_PRIMARY}; background-color: transparent;"
        )
        turn_container.addWidget(self.turn_label)

        header_layout.addLayout(turn_container)
        header_layout.addStretch(1)

        self.status_label = QLabel("Rapid • 10 min")
        self.status_label.setFont(make_font(12, bold=True))
        self.status_label.setAlignment(Qt.AlignCenter)
        header_layout.addWidget(self.status_label)

        header_layout.addStretch(1)

        new_game_btn = QPushButton("New Game")
        new_game_btn.setFont(make_font(12, bold=True))
        new_game_btn.setCursor(Qt.PointingHandCursor)
        new_game_btn.setStyleSheet(SECONDARY_BUTTON_STYLE)
        new_game_btn.clicked.connect(self.restart_game)
        header_layout.addWidget(new_game_btn)

        menu_btn = QPushButton("Main Menu")
        menu_btn.setFont(make_font(12, bold=True))
        menu_btn.setCursor(Qt.PointingHandCursor)
        menu_btn.setStyleSheet(SECONDARY_BUTTON_STYLE)
        menu_btn.clicked.connect(self._on_back_to_menu)
        header_layout.addWidget(menu_btn)

        return header_frame

    def _on_back_to_menu(self) -> None:
        self._clock_timer.stop()
        self._game_generation += 1
        self._bot_thinking = False
        self.animation_overlay.clear()
        self._animating_targets.clear()
        self._wait_for_worker()
        self.back_to_menu.emit()

    def _wait_for_worker(self) -> None:
        if self._bot_worker is not None and self._bot_worker.isRunning():
            self._bot_worker.wait(2000)

    def cleanup(self) -> None:
        """Stop timers and release any active bot worker and Stockfish subprocess."""
        self._clock_timer.stop()
        self._game_generation += 1
        self._bot_thinking = False
        self.animation_overlay.clear()
        self._animating_targets.clear()
        self._wait_for_worker()
        self.controller.close()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if hasattr(self, "animation_overlay"):
            self.animation_overlay.setGeometry(0, 0, self.width(), self.height())

    def closeEvent(self, event) -> None:
        self.cleanup()
        super().closeEvent(event)

    def _on_board_resized(self, _square_size: int) -> None:
        if not self.buttons:
            return
        self._assets.clear_scaled_cache()
        self.draw_board(self._last_valid_moves)

    def _reset_drag_state(self) -> None:
        self._drag_origin = None
        self._press_global_pos = None
        self._is_dragging = False
        self._press_handled_selection = False
        self._drag_hover_square = None
        if hasattr(self, "_drag_preview"):
            self._drag_preview.hide()

    def initialize_game(
        self,
        mode: str,
        difficulty: BotDifficulty = BotDifficulty.MEDIUM,
        bot: StockfishBot | None = None,
        time_control: TimeControl | None = None,
    ) -> None:
        """Start a fresh game in the given mode, difficulty, and time control."""
        self._clock_timer.stop()
        self._game_generation += 1
        self._bot_thinking = False
        self.animation_overlay.clear()
        self._animating_targets.clear()
        self._wait_for_worker()
        self._reset_drag_state()

        self.game_mode = mode
        self.bot_difficulty = difficulty
        self.time_control = time_control or DEFAULT_TIME_CONTROL
        if bot is not None:
            self._custom_bot = bot

        self.controller.initialize_game(
            mode,
            difficulty=difficulty,
            bot=self._custom_bot,
            time_control=self.time_control,
        )
        self._last_valid_moves = []
        self.initialize_gui()

        if self.time_control.is_timed:
            self._last_clock_tick = time.monotonic()
            self._clock_timer.start()

    def restart_game(self) -> None:
        """Reset the current game in the active mode and time control."""
        self.initialize_game(
            self.game_mode,
            difficulty=self.bot_difficulty,
            time_control=self.time_control,
        )

    def initialize_gui(self) -> None:
        """Build the 8x8 square buttons once and render the current board state."""
        if not self.buttons:
            for i in range(8):
                for j in range(8):
                    self._add_button(i, j)

        self.draw_board([])

    @staticmethod
    def _square_stylesheet(bg_color: str, hover_color: str) -> str:
        return f"""
            QPushButton {{
                background-color: {bg_color};
                border: none;
                margin: 0px;
                padding: 0px;
            }}
            QPushButton:hover {{
                background-color: {hover_color};
            }}
        """

    def _add_button(self, i: int, j: int) -> None:
        button = ChessSquareButton(i, j, self)
        button.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
        button.setCursor(Qt.PointingHandCursor)

        is_light = (i + j) % 2 == 0
        bg = SQUARE_LIGHT if is_light else SQUARE_DARK
        hover = SQUARE_LIGHT_HOVER if is_light else SQUARE_DARK_HOVER
        button.setStyleSheet(self._square_stylesheet(bg, hover))
        button.clicked.connect(lambda _checked=False, row=i, col=j: self._on_click(row, col))

        self.layout.addWidget(button, i, j)
        self.buttons[(j, i)] = button

    def _square_at_global_pos(self, global_pos: QPoint) -> tuple[int, int] | None:
        gw = self.board_container.grid_widget
        local = gw.mapFromGlobal(global_pos)
        if not (0 <= local.x() < gw.width() and 0 <= local.y() < gw.height()):
            return None
        sq = self.board_container.square_size
        if sq <= 0:
            return None
        col = min(7, max(0, local.x() // sq))
        row = min(7, max(0, local.y() // sq))
        return (row, col)

    def _is_game_over(self) -> bool:
        return self.controller.get_game_status() in (
            GameStatus.CHECKMATE,
            GameStatus.STALEMATE,
            GameStatus.TIMEOUT,
        )

    def _on_square_press(self, row: int, col: int, global_pos: QPoint) -> None:
        if self._bot_thinking or self.controller.is_bot_turn() or self._is_game_over():
            return
        self._reset_drag_state()
        board = self.controller.get_board_state()
        piece = board[row][col]
        if piece is not None and piece.get_color() == self.controller.get_current_turn():
            self._drag_origin = (row, col)
            self._press_global_pos = global_pos
            self._press_handled_selection = True
            self._on_click(row, col)

    def _on_square_drag_move(self, global_pos: QPoint) -> None:
        if (
            self._bot_thinking
            or self._is_game_over()
            or self._drag_origin is None
            or self._press_global_pos is None
        ):
            return

        if not self._is_dragging:
            drag_threshold = max(6, min(10, QApplication.startDragDistance()))
            if (global_pos - self._press_global_pos).manhattanLength() < drag_threshold:
                return

            self._is_dragging = True
            origin_row, origin_col = self._drag_origin
            piece = self.controller.get_board_state()[origin_row][origin_col]
            if piece is None:
                self._reset_drag_state()
                return

            preview_px = max(24, int(self.board_container.square_size * 0.86))
            pixmap = self._assets.get_pixmap(piece.get_color(), piece.get_type(), preview_px)
            self._drag_preview.setFixedSize(preview_px, preview_px)
            self._drag_preview.setPixmap(pixmap)
            self._drag_preview.raise_()
            self._drag_preview.show()

            origin_btn = self.buttons.get((origin_col, origin_row))
            if origin_btn:
                origin_btn.setIcon(QIcon())

        local_center = self.mapFromGlobal(global_pos)
        self._drag_preview.move(
            local_center.x() - self._drag_preview.width() // 2,
            local_center.y() - self._drag_preview.height() // 2,
        )

        hovered = self._square_at_global_pos(global_pos)
        if hovered != self._drag_hover_square:
            self._drag_hover_square = hovered
            self._apply_square_styles()

    def _on_square_release(self, row: int, col: int, global_pos: QPoint) -> None:
        if self._bot_thinking or self.controller.is_bot_turn() or self._is_game_over():
            self._reset_drag_state()
            return

        target = self._square_at_global_pos(global_pos)
        was_dragging = self._is_dragging
        origin = self._drag_origin
        handled_on_press = self._press_handled_selection

        self._reset_drag_state()

        if was_dragging:
            if target is not None and target != origin:
                self._on_click(target[0], target[1])
            else:
                self.draw_board(self._last_valid_moves)
        elif target == (row, col) and not handled_on_press:
            self._on_click(row, col)

    def _apply_square_styles(self) -> None:
        checked_king_pos = self.controller.get_checked_king_position()
        selected_pos = self.controller.get_selected_position()
        valid_coords = {(pos.j, pos.i) for pos in self._last_valid_moves}

        for i in range(8):
            for j in range(8):
                button = self.buttons.get((j, i))
                if not button:
                    continue

                is_light = (i + j) % 2 == 0
                is_drag_hover = self._is_dragging and self._drag_hover_square == (i, j)

                if checked_king_pos is not None and (j, i) == (
                    checked_king_pos.j,
                    checked_king_pos.i,
                ):
                    bg, hover = SQUARE_CHECK, SQUARE_CHECK_HOVER
                elif selected_pos is not None and (j, i) == (selected_pos.j, selected_pos.i):
                    bg = SQUARE_SELECTED_LIGHT if is_light else SQUARE_SELECTED_DARK
                    hover = bg
                elif (j, i) in valid_coords:
                    if is_drag_hover:
                        bg = SQUARE_VALID_LIGHT_HOVER if is_light else SQUARE_VALID_DARK_HOVER
                    else:
                        bg = SQUARE_VALID_LIGHT if is_light else SQUARE_VALID_DARK
                    hover = SQUARE_VALID_LIGHT_HOVER if is_light else SQUARE_VALID_DARK_HOVER
                else:
                    bg = SQUARE_LIGHT if is_light else SQUARE_DARK
                    hover = SQUARE_LIGHT_HOVER if is_light else SQUARE_DARK_HOVER

                button.setStyleSheet(self._square_stylesheet(bg, hover))

    def draw_board(self, valid_moves: list[Position]) -> None:
        """Render the board squares, piece icons, clocks, turn/status header, and capture bars."""
        self._last_valid_moves = list(valid_moves) if valid_moves else []
        board = self.controller.get_board_state()

        icon_px = max(20, int(self.board_container.square_size * 0.78))
        icon_size = QSize(icon_px, icon_px)

        self._apply_square_styles()

        for i, line in enumerate(board):
            for j, piece in enumerate(line):
                button = self.buttons.get((j, i))
                if not button:
                    continue

                button.setIconSize(icon_size)
                is_hidden = (
                    piece is None
                    or (self._is_dragging and self._drag_origin == (i, j))
                    or (i, j) in self._animating_targets
                )
                if is_hidden:
                    button.setIcon(QIcon())
                else:
                    button.setIcon(
                        self._assets.get_icon(piece.get_color(), piece.get_type(), icon_px)
                    )

        self._update_status_bar()
        self._update_captured_bars()
        self._update_clocks_ui()

        if self._is_game_over():
            self._clock_timer.stop()

    def _update_captured_bars(self) -> None:
        captured = self.controller.get_captured_pieces()
        white_captured = captured.get(PieceColor.WHITE, [])
        black_captured = captured.get(PieceColor.BLACK, [])

        white_score = sum(PIECE_VALUES.get(p.get_type(), 0) for p in white_captured)
        black_score = sum(PIECE_VALUES.get(p.get_type(), 0) for p in black_captured)

        self.white_captured_bar.update_captures(
            white_captured, white_score - black_score, self._assets.get_pixmap
        )
        self.black_captured_bar.update_captures(
            black_captured, black_score - white_score, self._assets.get_pixmap
        )

    def _update_clocks_ui(self) -> None:
        current_turn = self.controller.get_current_turn()
        timed_out = self.controller.get_timed_out_color()
        game_over = self._is_game_over()

        self.white_captured_bar.update_clock(
            self.controller.get_remaining_time(PieceColor.WHITE),
            is_active=(not game_over and current_turn == PieceColor.WHITE),
            is_flagged=(timed_out == PieceColor.WHITE),
        )
        self.black_captured_bar.update_clock(
            self.controller.get_remaining_time(PieceColor.BLACK),
            is_active=(not game_over and current_turn == PieceColor.BLACK),
            is_flagged=(timed_out == PieceColor.BLACK),
        )

    def _on_clock_tick(self) -> None:
        now = time.monotonic()
        elapsed = now - self._last_clock_tick
        self._last_clock_tick = now

        timed_out = self.controller.tick_clock(elapsed)
        if timed_out:
            self._clock_timer.stop()
            self._game_generation += 1
            self._bot_thinking = False
            self.animation_overlay.clear()
            self._animating_targets.clear()
            self._reset_drag_state()
            if self._active_promo_dialog is not None:
                self._active_promo_dialog.reject()
            self.draw_board([])
        else:
            self._update_clocks_ui()

    def _update_status_bar(self) -> None:
        current_color = self.controller.get_current_turn()
        if current_color == PieceColor.WHITE:
            self.turn_label.setText("White's Turn")
            self.turn_swatch.setStyleSheet(
                "background-color: #f8f9fa; border: 2px solid #95a5a6; border-radius: 8px;"
            )
        else:
            turn_text = "Stockfish's Turn" if self.game_mode == "bot" else "Black's Turn"
            self.turn_label.setText(turn_text)
            self.turn_swatch.setStyleSheet(
                "background-color: #1c2630; border: 2px solid #95a5a6; border-radius: 8px;"
            )

        status = self.controller.get_game_status()
        if status == GameStatus.TIMEOUT:
            flagged = self.controller.get_timed_out_color()
            winner = "Black" if flagged == PieceColor.WHITE else "White"
            text = f"Time Out — {winner} Wins!"
            pill_bg, pill_fg = DANGER_BG, "#ffffff"
        elif status == GameStatus.CHECKMATE:
            winner = "Black" if current_color == PieceColor.WHITE else "White"
            text = f"Checkmate — {winner} Wins!"
            pill_bg, pill_fg = ACCENT_PRIMARY, "#ffffff"
        elif status == GameStatus.STALEMATE:
            text = "Stalemate — Draw"
            pill_bg, pill_fg = WARNING_BG, "#ffffff"
        elif self._bot_thinking:
            text = f"Stockfish ({self.bot_difficulty.label}) thinking..."
            pill_bg, pill_fg = BG_SURFACE_ALT, TEXT_PRIMARY
        elif status == GameStatus.CHECK:
            text = "Check!"
            pill_bg, pill_fg = DANGER_BG, "#ffffff"
        else:
            tc_text = self.time_control.display_name
            if self.game_mode == "bot":
                text = f"Stockfish ({self.bot_difficulty.label}) • {tc_text}"
            else:
                text = tc_text
            pill_bg, pill_fg = BG_SURFACE_ALT, TEXT_SECONDARY

        self.status_label.setText(text)
        self.status_label.setStyleSheet(
            f"""
            QLabel {{
                background-color: {pill_bg};
                color: {pill_fg};
                border: 1px solid {BORDER_SUBTLE};
                border-radius: 8px;
                padding: 5px 14px;
            }}
            """
        )

    def _prompt_promotion_choice(self, piece_color: PieceColor) -> PieceType:
        dialog = PromotionDialog(piece_color, self._assets.get_icon, parent=self)
        self._active_promo_dialog = dialog
        try:
            dialog.exec()
            return dialog.selected_piece_type
        finally:
            self._active_promo_dialog = None

    def _square_center_in_self(self, pos: Position):
        btn = self.buttons.get((pos.j, pos.i))
        if btn is None:
            return None
        return btn.mapTo(self, btn.rect().center()).toPointF()

    def _play_capture_animation(self, event: CaptureEvent) -> None:
        from_center = self._square_center_in_self(event.attacker_from)
        to_center = self._square_center_in_self(event.attacker_to)
        victim_center = self._square_center_in_self(event.captured_at)
        if from_center is None or to_center is None or victim_center is None:
            return

        sq = self.board_container.square_size
        icon_px = max(20, int(sq * 0.78))
        attacker_pm = self._assets.get_pixmap(
            event.attacker_color, event.attacker_type, icon_px
        )
        victim_pm = self._assets.get_pixmap(
            event.captured_color, event.captured_type, icon_px
        )

        target_coord = (event.attacker_to.i, event.attacker_to.j)
        self._animating_targets.add(target_coord)
        target_btn = self.buttons.get((event.attacker_to.j, event.attacker_to.i))
        if target_btn is not None:
            target_btn.setIcon(QIcon())

        def _finish() -> None:
            self._animating_targets.discard(target_coord)
            self._refresh_square_icon(target_coord[0], target_coord[1])

        self.animation_overlay.play_capture(
            event=event,
            from_center=from_center,
            to_center=to_center,
            victim_center=victim_center,
            square_size=sq,
            attacker_pixmap=attacker_pm,
            victim_pixmap=victim_pm,
            on_finished=_finish,
        )

    def _refresh_square_icon(self, row: int, col: int) -> None:
        button = self.buttons.get((col, row))
        if button is None:
            return
        piece = self.controller.get_board_state()[row][col]
        icon_px = max(20, int(self.board_container.square_size * 0.78))
        button.setIconSize(QSize(icon_px, icon_px))
        if piece is None or (row, col) in self._animating_targets:
            button.setIcon(QIcon())
        else:
            button.setIcon(self._assets.get_icon(piece.get_color(), piece.get_type(), icon_px))

    def _on_click(self, i: int, j: int) -> None:
        if self._bot_thinking or self.controller.is_bot_turn() or self._is_game_over():
            return

        position = Position.from_grid(i, j)
        valid_positions = self.controller.handle_square_click(position)
        capture_event = self.controller.consume_last_capture()
        self.draw_board(valid_positions)
        if capture_event is not None:
            self._play_capture_animation(capture_event)

        if self.controller.has_pending_promotion():
            promo_color = self.controller.get_pending_promotion_color()
            if promo_color is not None:
                chosen_type = self._prompt_promotion_choice(promo_color)
                if not self._is_game_over():
                    self.controller.promote_pawn(chosen_type)
                    self.draw_board([])

        if self.controller.is_bot_turn():
            self._schedule_bot_move()

    def _schedule_bot_move(self) -> None:
        if self._bot_thinking or not self.controller.is_bot_turn():
            return
        self._bot_thinking = True
        self._update_status_bar()
        generation = self._game_generation
        QTimer.singleShot(50, lambda: self._start_bot_worker(generation))

    def _start_bot_worker(self, generation: int) -> None:
        if generation != self._game_generation or not self.controller.is_bot_turn():
            self._bot_thinking = False
            self._update_status_bar()
            return

        self._wait_for_worker()
        worker = _BotMoveWorker(generation, self.controller, parent=self)
        worker.move_ready.connect(self._on_bot_move_ready)
        worker.failed.connect(self._on_bot_move_failed)
        self._bot_worker = worker
        worker.start()

    def _on_bot_move_ready(self, generation: int, move) -> None:
        if generation != self._game_generation:
            return
        self._bot_thinking = False
        self.controller.apply_bot_move(move)
        capture_event = self.controller.consume_last_capture()
        self.draw_board([])
        if capture_event is not None:
            self._play_capture_animation(capture_event)

    def _on_bot_move_failed(self, generation: int, message: str) -> None:
        if generation != self._game_generation:
            return
        self._bot_thinking = False
        self._update_status_bar()
        QMessageBox.warning(self, "Stockfish Error", message)

    def show_board(self) -> None:
        """Show the chess board window."""
        self.show()
