from __future__ import annotations

import math
from dataclasses import dataclass, field

from PySide6.QtCore import QEasingCurve, QPointF, QRectF, Qt, QVariantAnimation
from PySide6.QtGui import QColor, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QWidget

from ...domain import CaptureEvent, PieceType


def _clamp01(value: float) -> float:
    return max(0.0, min(1.0, value))


def _lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def _ease_out_cubic(t: float) -> float:
    t = _clamp01(t)
    return 1.0 - (1.0 - t) ** 3


def _ease_in_out_quad(t: float) -> float:
    t = _clamp01(t)
    return 2 * t * t if t < 0.5 else 1 - ((-2 * t + 2) ** 2) / 2


@dataclass
class _Particle:
    angle: float
    speed: float
    size: float
    color: QColor
    shape: str = "circle"  # circle | diamond | rect | feather
    gravity: float = 0.0
    spin: float = 0.0


@dataclass
class _CaptureEffect:
    event: CaptureEvent
    from_center: QPointF
    to_center: QPointF
    victim_center: QPointF
    square_size: int
    attacker_pixmap: QPixmap
    victim_pixmap: QPixmap
    on_finished: object
    progress: float = 0.0
    particles: list[_Particle] = field(default_factory=list)
    animation: QVariantAnimation | None = None


def _build_victim_particles(victim_type: PieceType) -> list[_Particle]:
    particles: list[_Particle] = []
    if victim_type == PieceType.PAWN:
        colors = [QColor("#ffffff"), QColor("#f5e6c8"), QColor("#ffd166")]
        for idx in range(10):
            angle = (2 * math.pi * idx) / 10.0 + 0.2
            particles.append(
                _Particle(
                    angle=angle,
                    speed=0.75 + (idx % 3) * 0.22,
                    size=0.14,
                    color=colors[idx % len(colors)],
                    shape="feather",
                    gravity=0.35,
                    spin=(1 if idx % 2 == 0 else -1) * 180.0,
                )
            )
    elif victim_type == PieceType.KNIGHT:
        colors = [QColor("#dce6f2"), QColor("#9bb4cc"), QColor("#ffffff")]
        for idx in range(12):
            angle = (2 * math.pi * idx) / 12.0
            particles.append(
                _Particle(
                    angle=angle,
                    speed=0.9 + (idx % 2) * 0.35,
                    size=0.11,
                    color=colors[idx % len(colors)],
                    shape="diamond",
                )
            )
    elif victim_type == PieceType.BISHOP:
        colors = [QColor("#c77dff"), QColor("#ffd166"), QColor("#e0aaff")]
        for idx in range(12):
            angle = (2 * math.pi * idx) / 12.0
            particles.append(
                _Particle(
                    angle=angle,
                    speed=0.8 + (idx % 3) * 0.2,
                    size=0.12,
                    color=colors[idx % len(colors)],
                    shape="diamond",
                    spin=240.0,
                )
            )
    elif victim_type == PieceType.ROOK:
        colors = [QColor("#adb5bd"), QColor("#6c757d"), QColor("#dee2e6")]
        for idx in range(10):
            angle = -math.pi * 0.85 + (math.pi * 0.7 * idx) / 9.0
            particles.append(
                _Particle(
                    angle=angle,
                    speed=0.65 + (idx % 3) * 0.2,
                    size=0.13,
                    color=colors[idx % len(colors)],
                    shape="rect",
                    gravity=1.4,
                    spin=(1 if idx % 2 == 0 else -1) * 140.0,
                )
            )
    elif victim_type == PieceType.QUEEN:
        colors = [QColor("#ffd166"), QColor("#ef476f"), QColor("#ffffff")]
        for idx in range(14):
            angle = (2 * math.pi * idx) / 14.0
            particles.append(
                _Particle(
                    angle=angle,
                    speed=0.95 + (idx % 2) * 0.3,
                    size=0.13,
                    color=colors[idx % len(colors)],
                    shape="diamond",
                    spin=200.0,
                )
            )
    else:
        for idx in range(8):
            angle = (2 * math.pi * idx) / 8.0
            particles.append(
                _Particle(
                    angle=angle,
                    speed=0.8,
                    size=0.13,
                    color=QColor("#ffd166"),
                    shape="diamond",
                )
            )
    return particles


class CaptureAnimationOverlay(QWidget):
    """Transparent overlay rendering distinct attacker and victim animations per piece type."""

    DURATION_MS = 480

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.setAttribute(Qt.WA_NoSystemBackground, True)
        self.setStyleSheet("background-color: transparent;")
        self._effects: list[_CaptureEffect] = []

    @property
    def active_count(self) -> int:
        return len(self._effects)

    def clear(self) -> None:
        """Cancel and remove all running animations immediately."""
        for eff in list(self._effects):
            if eff.animation is not None:
                eff.animation.stop()
                eff.animation.deleteLater()
            cb = eff.on_finished
            eff.on_finished = None
            if cb:
                cb()
        self._effects.clear()
        self.update()

    def play_capture(
        self,
        event: CaptureEvent,
        from_center: QPointF,
        to_center: QPointF,
        victim_center: QPointF,
        square_size: int,
        attacker_pixmap: QPixmap,
        victim_pixmap: QPixmap,
        on_finished=None,
    ) -> None:
        """Start a synchronized attacker + victim capture animation."""
        effect = _CaptureEffect(
            event=event,
            from_center=from_center,
            to_center=to_center,
            victim_center=victim_center,
            square_size=square_size,
            attacker_pixmap=attacker_pixmap,
            victim_pixmap=victim_pixmap,
            on_finished=on_finished,
            particles=_build_victim_particles(event.captured_type),
        )

        anim = QVariantAnimation(self)
        anim.setDuration(self.DURATION_MS)
        anim.setStartValue(0.0)
        anim.setEndValue(1.0)
        anim.setEasingCurve(QEasingCurve.Linear)
        anim.valueChanged.connect(lambda val, eff=effect: self._on_tick(eff, float(val)))
        anim.finished.connect(lambda eff=effect: self._on_complete(eff))

        effect.animation = anim
        self._effects.append(effect)
        self.raise_()
        self.show()
        anim.start()

    def _on_tick(self, effect: _CaptureEffect, value: float) -> None:
        effect.progress = _clamp01(value)
        self.update()

    def _on_complete(self, effect: _CaptureEffect) -> None:
        if effect in self._effects:
            self._effects.remove(effect)
        if effect.animation is not None:
            effect.animation.deleteLater()
            effect.animation = None
        if effect.on_finished:
            cb = effect.on_finished
            effect.on_finished = None
            cb()
        self.update()

    def paintEvent(self, _event) -> None:
        if not self._effects:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        painter.setRenderHint(QPainter.SmoothPixmapTransform, True)

        for effect in self._effects:
            self._draw_victim_effect(painter, effect)
            self._draw_attacker_effect(painter, effect)

        painter.end()

    @staticmethod
    def _draw_pixmap_transformed(
        painter: QPainter,
        pixmap: QPixmap,
        center: QPointF,
        scale_x: float = 1.0,
        scale_y: float = 1.0,
        angle_deg: float = 0.0,
        opacity: float = 1.0,
    ) -> None:
        if pixmap.isNull() or opacity <= 0.01:
            return
        painter.save()
        painter.setOpacity(_clamp01(opacity))
        painter.translate(center)
        if angle_deg:
            painter.rotate(angle_deg)
        painter.scale(scale_x, scale_y)
        w = pixmap.width()
        h = pixmap.height()
        painter.drawPixmap(QRectF(-w / 2.0, -h / 2.0, w, h), pixmap, QRectF(pixmap.rect()))
        painter.restore()

    def _draw_particles(
        self,
        painter: QPainter,
        effect: _CaptureEffect,
        origin: QPointF,
        burst_t: float,
    ) -> None:
        if burst_t <= 0.0 or burst_t >= 1.0:
            return
        sq = effect.square_size
        ease = _ease_out_cubic(burst_t)
        alpha = 1.0 - burst_t**1.4

        for p in effect.particles:
            dist = sq * p.speed * ease
            px = origin.x() + math.cos(p.angle) * dist
            py = origin.y() + math.sin(p.angle) * dist + (sq * p.gravity * (burst_t**2))
            sz = sq * p.size * (1.0 - 0.35 * burst_t)

            painter.save()
            color = QColor(p.color)
            color.setAlphaF(_clamp01(alpha))
            painter.setPen(Qt.NoPen)
            painter.setBrush(color)
            painter.translate(px, py)
            if p.spin:
                painter.rotate(p.spin * burst_t)

            if p.shape == "rect":
                painter.drawRoundedRect(QRectF(-sz / 2, -sz * 0.35, sz, sz * 0.7), 2, 2)
            elif p.shape == "feather":
                painter.drawEllipse(QRectF(-sz * 0.65, -sz * 0.3, sz * 1.3, sz * 0.6))
            elif p.shape == "diamond":
                painter.rotate(45.0)
                painter.drawRect(QRectF(-sz * 0.45, -sz * 0.45, sz * 0.9, sz * 0.9))
            else:
                painter.drawEllipse(QRectF(-sz / 2, -sz / 2, sz, sz))
            painter.restore()

    def _draw_victim_effect(self, painter: QPainter, effect: _CaptureEffect) -> None:
        t = effect.progress
        sq = effect.square_size
        origin = effect.victim_center
        vtype = effect.event.captured_type

        # Wait until attacker approaches (~t=0.22), then play eaten animation
        if t < 0.22:
            self._draw_pixmap_transformed(painter, effect.victim_pixmap, origin)
            return

        vt = _clamp01((t - 0.22) / 0.72)
        dx = effect.to_center.x() - effect.from_center.x()
        dy = effect.to_center.y() - effect.from_center.y()
        norm = max(1.0, math.hypot(dx, dy))
        dir_x, dir_y = dx / norm, dy / norm

        if vtype == PieceType.PAWN:
            # Pop upward, spin fast, shrink into feather puff
            pos = QPointF(origin.x(), origin.y() - sq * 0.38 * math.sin(vt * math.pi * 0.85))
            scale = max(0.05, 1.0 - vt * 0.92)
            self._draw_pixmap_transformed(
                painter,
                effect.victim_pixmap,
                pos,
                scale_x=scale,
                scale_y=scale,
                angle_deg=540.0 * vt,
                opacity=1.0 - vt**1.3,
            )
            self._draw_particles(painter, effect, origin, vt)

        elif vtype == PieceType.KNIGHT:
            # Knocked backward along strike vector while tumbling
            pos = QPointF(
                origin.x() + dir_x * sq * 0.52 * _ease_out_cubic(vt),
                origin.y() + dir_y * sq * 0.52 * _ease_out_cubic(vt) - sq * 0.28 * math.sin(vt * math.pi),
            )
            scale = max(0.1, 1.0 - vt * 0.8)
            self._draw_pixmap_transformed(
                painter,
                effect.victim_pixmap,
                pos,
                scale_x=scale,
                scale_y=scale,
                angle_deg=-420.0 * vt,
                opacity=1.0 - vt**1.2,
            )
            self._draw_particles(painter, effect, origin, vt)

        elif vtype == PieceType.BISHOP:
            # Mystic spiral vanish inside purple/gold ring
            sx = max(0.05, (1.0 - vt) * (1.0 + 0.2 * math.sin(vt * 12)))
            sy = max(0.05, (1.0 - vt) * 1.25)
            ring_r = sq * (0.45 - 0.38 * vt)
            if ring_r > 2:
                painter.save()
                pen = QPen(QColor(199, 125, 255, int(220 * (1.0 - vt))), 3.0)
                painter.setPen(pen)
                painter.setBrush(Qt.NoBrush)
                painter.drawEllipse(origin, ring_r, ring_r)
                painter.restore()
            self._draw_pixmap_transformed(
                painter,
                effect.victim_pixmap,
                origin,
                scale_x=sx,
                scale_y=sy,
                angle_deg=360.0 * vt,
                opacity=1.0 - vt,
            )
            self._draw_particles(painter, effect, origin, vt)

        elif vtype == PieceType.ROOK:
            # Shakes and squashes flat into falling stone debris
            shake_x = math.sin(vt * 40.0) * sq * 0.08 * (1.0 - vt)
            sx = 1.0 + 0.32 * _ease_out_cubic(vt)
            sy = max(0.08, 1.0 - 0.88 * _ease_out_cubic(vt))
            pos = QPointF(origin.x() + shake_x, origin.y() + sq * 0.28 * _ease_out_cubic(vt))
            self._draw_pixmap_transformed(
                painter,
                effect.victim_pixmap,
                pos,
                scale_x=sx,
                scale_y=sy,
                opacity=1.0 - vt**1.6,
            )
            self._draw_particles(painter, effect, origin, vt)

        elif vtype == PieceType.QUEEN:
            # Royal shatter flash + spinning shrink + jewel burst
            flash_r = sq * (0.25 + 0.55 * _ease_out_cubic(vt))
            painter.save()
            painter.setPen(QPen(QColor(255, 209, 102, int(230 * (1.0 - vt))), 3.5))
            painter.setBrush(Qt.NoBrush)
            painter.drawEllipse(origin, flash_r, flash_r)
            painter.restore()
            scale = max(0.08, 1.15 - vt * 1.05)
            self._draw_pixmap_transformed(
                painter,
                effect.victim_pixmap,
                QPointF(origin.x(), origin.y() - sq * 0.16 * math.sin(vt * math.pi)),
                scale_x=scale,
                scale_y=scale,
                angle_deg=450.0 * vt,
                opacity=1.0 - vt**1.2,
            )
            self._draw_particles(painter, effect, origin, vt)

        else:
            # King knockout topple
            shake = math.sin(vt * 32.0) * sq * 0.06 * (1.0 - vt)
            self._draw_pixmap_transformed(
                painter,
                effect.victim_pixmap,
                QPointF(origin.x() + shake, origin.y()),
                scale_x=max(0.1, 1.0 - vt * 0.85),
                scale_y=max(0.1, 1.0 - vt * 0.85),
                angle_deg=90.0 * _ease_out_cubic(vt),
                opacity=1.0 - vt,
            )
            self._draw_particles(painter, effect, origin, vt)

    def _draw_attacker_effect(self, painter: QPainter, effect: _CaptureEffect) -> None:
        t = effect.progress
        sq = effect.square_size
        p0 = effect.from_center
        p1 = effect.to_center
        atype = effect.event.attacker_type

        if atype == PieceType.PAWN:
            # Diving tackle hop + squash & bounce
            if t < 0.50:
                mt = _ease_in_out_quad(t / 0.50)
                pos = QPointF(
                    _lerp(p0.x(), p1.x(), mt),
                    _lerp(p0.y(), p1.y(), mt) - sq * 0.45 * math.sin(mt * math.pi),
                )
                tilt = (16.0 if p1.x() >= p0.x() else -16.0) * math.sin(mt * math.pi)
                self._draw_pixmap_transformed(painter, effect.attacker_pixmap, pos, angle_deg=tilt)
            elif t < 0.72:
                st = (t - 0.50) / 0.22
                squash = math.sin(st * math.pi)
                self._draw_pixmap_transformed(
                    painter,
                    effect.attacker_pixmap,
                    p1,
                    scale_x=1.0 + 0.30 * squash,
                    scale_y=1.0 - 0.26 * squash,
                )
            else:
                rt = (t - 0.72) / 0.28
                bounce = math.sin(rt * math.pi) * 0.08
                self._draw_pixmap_transformed(
                    painter,
                    effect.attacker_pixmap,
                    p1,
                    scale_x=1.0 - bounce,
                    scale_y=1.0 + bounce,
                )

        elif atype == PieceType.KNIGHT:
            # Heroic L-charge with afterimages & 360-degree flip + slash ring
            if t < 0.56:
                mt = _ease_in_out_quad(t / 0.56)
                for ghost_lag in (0.14, 0.07):
                    gt = max(0.0, mt - ghost_lag)
                    gp = QPointF(
                        _lerp(p0.x(), p1.x(), gt),
                        _lerp(p0.y(), p1.y(), gt) - sq * 0.55 * math.sin(gt * math.pi),
                    )
                    self._draw_pixmap_transformed(
                        painter,
                        effect.attacker_pixmap,
                        gp,
                        angle_deg=360.0 * gt,
                        opacity=0.22,
                    )
                pos = QPointF(
                    _lerp(p0.x(), p1.x(), mt),
                    _lerp(p0.y(), p1.y(), mt) - sq * 0.55 * math.sin(mt * math.pi),
                )
                self._draw_pixmap_transformed(
                    painter, effect.attacker_pixmap, pos, angle_deg=360.0 * mt
                )
            else:
                lt = (t - 0.56) / 0.44
                slash_r = sq * (0.25 + 0.55 * _ease_out_cubic(lt))
                painter.save()
                pen = QPen(QColor(220, 238, 255, int(230 * (1.0 - lt))), 4.0)
                painter.setPen(pen)
                painter.drawArc(
                    QRectF(p1.x() - slash_r, p1.y() - slash_r, slash_r * 2, slash_r * 2),
                    30 * 16,
                    140 * 16,
                )
                painter.restore()
                pop = 1.0 + 0.14 * math.sin(lt * math.pi)
                self._draw_pixmap_transformed(
                    painter, effect.attacker_pixmap, p1, scale_x=pop, scale_y=pop
                )

        elif atype == PieceType.BISHOP:
            # Sacred diagonal light-beam streak + rotating sigil star
            if t < 0.50:
                mt = _ease_out_cubic(t / 0.50)
                beam_alpha = int(200 * math.sin(mt * math.pi))
                painter.save()
                painter.setPen(QPen(QColor(255, 215, 100, beam_alpha), max(4.0, sq * 0.12)))
                painter.drawLine(p0, p1)
                painter.restore()
                pos = QPointF(_lerp(p0.x(), p1.x(), mt), _lerp(p0.y(), p1.y(), mt))
                self._draw_pixmap_transformed(
                    painter,
                    effect.attacker_pixmap,
                    pos,
                    scale_x=1.0 + 0.15 * math.sin(mt * math.pi),
                    scale_y=1.0 + 0.15 * math.sin(mt * math.pi),
                )
            else:
                lt = (t - 0.50) / 0.50
                flare_r = sq * (0.2 + 0.55 * _ease_out_cubic(lt))
                painter.save()
                painter.translate(p1)
                painter.rotate(lt * 90.0)
                painter.setPen(QPen(QColor(255, 224, 130, int(220 * (1.0 - lt))), 3.0))
                painter.drawLine(QPointF(-flare_r, 0), QPointF(flare_r, 0))
                painter.drawLine(QPointF(0, -flare_r), QPointF(0, flare_r))
                painter.restore()
                self._draw_pixmap_transformed(painter, effect.attacker_pixmap, p1)

        elif atype == PieceType.ROOK:
            # Heavy siege rush + slam shockwave rings
            if t < 0.40:
                mt = _ease_in_out_quad(t / 0.40)
                pos = QPointF(
                    _lerp(p0.x(), p1.x(), mt),
                    _lerp(p0.y(), p1.y(), mt) - sq * 0.28 * math.sin(mt * math.pi * 0.8),
                )
                scale = 1.0 + 0.22 * mt
                self._draw_pixmap_transformed(
                    painter, effect.attacker_pixmap, pos, scale_x=scale, scale_y=scale
                )
            else:
                lt = (t - 0.40) / 0.60
                # Expanding stone shockwave rings
                for offset in (0.0, 0.18):
                    rt = _clamp01((lt - offset) / (1.0 - offset))
                    if rt > 0.0:
                        r = sq * (0.22 + 0.72 * _ease_out_cubic(rt))
                        painter.save()
                        painter.setPen(
                            QPen(QColor(213, 221, 229, int(220 * (1.0 - rt))), 4.0 * (1.0 - rt * 0.5))
                        )
                        painter.setBrush(Qt.NoBrush)
                        painter.drawEllipse(p1, r, r)
                        painter.restore()

                slam_squash = math.exp(-lt * 6.0) * math.sin(lt * math.pi * 2.5)
                self._draw_pixmap_transformed(
                    painter,
                    effect.attacker_pixmap,
                    p1,
                    scale_x=1.0 + 0.26 * slam_squash,
                    scale_y=1.0 - 0.22 * slam_squash,
                )

        elif atype == PieceType.QUEEN:
            # Royal swoop + 8-ray crown nova
            if t < 0.48:
                mt = _ease_in_out_quad(t / 0.48)
                perp_x = -(p1.y() - p0.y())
                perp_y = p1.x() - p0.x()
                plen = max(1.0, math.hypot(perp_x, perp_y))
                arc = math.sin(mt * math.pi) * sq * 0.35
                pos = QPointF(
                    _lerp(p0.x(), p1.x(), mt) + (perp_x / plen) * arc,
                    _lerp(p0.y(), p1.y(), mt) + (perp_y / plen) * arc,
                )
                scale = 1.0 + 0.22 * math.sin(mt * math.pi)
                self._draw_pixmap_transformed(
                    painter, effect.attacker_pixmap, pos, scale_x=scale, scale_y=scale
                )
            else:
                lt = (t - 0.48) / 0.52
                nova_r = sq * (0.2 + 0.68 * _ease_out_cubic(lt))
                painter.save()
                painter.translate(p1)
                painter.rotate(lt * 45.0)
                for ray in range(8):
                    ang = (2 * math.pi * ray) / 8.0
                    c = QColor("#ffd166") if ray % 2 == 0 else QColor("#ef476f")
                    c.setAlpha(int(230 * (1.0 - lt)))
                    painter.setPen(QPen(c, 3.0))
                    painter.drawLine(
                        QPointF(math.cos(ang) * nova_r * 0.35, math.sin(ang) * nova_r * 0.35),
                        QPointF(math.cos(ang) * nova_r, math.sin(ang) * nova_r),
                    )
                painter.restore()
                pop = 1.0 + 0.24 * math.sin(lt * math.pi)
                self._draw_pixmap_transformed(
                    painter, effect.attacker_pixmap, p1, scale_x=pop, scale_y=pop
                )

        else:
            # KING — Gigachad Flex Body-Slam with golden aura rays & double shockwave
            if t < 0.45:
                mt = _ease_in_out_quad(t / 0.45)
                pos = QPointF(
                    _lerp(p0.x(), p1.x(), mt),
                    _lerp(p0.y(), p1.y(), mt) - sq * 0.58 * math.sin(mt * math.pi * 0.9),
                )
                scale = 1.0 + 0.42 * math.sin(mt * math.pi * 0.75)
                # Golden flex aura behind the abs
                painter.save()
                aura_r = sq * 0.55 * scale
                painter.setPen(QPen(QColor(255, 215, 0, int(190 * math.sin(mt * math.pi))), 4.0))
                painter.setBrush(Qt.NoBrush)
                painter.drawEllipse(pos, aura_r, aura_r)
                painter.restore()
                self._draw_pixmap_transformed(
                    painter, effect.attacker_pixmap, pos, scale_x=scale, scale_y=scale
                )
            else:
                lt = (t - 0.45) / 0.55
                for offset in (0.0, 0.16):
                    rt = _clamp01((lt - offset) / (1.0 - offset))
                    if rt > 0.0:
                        r = sq * (0.25 + 0.80 * _ease_out_cubic(rt))
                        painter.save()
                        painter.setPen(QPen(QColor(255, 215, 0, int(235 * (1.0 - rt))), 4.5))
                        painter.setBrush(Qt.NoBrush)
                        painter.drawEllipse(p1, r, r)
                        painter.restore()

                # Flex bounce squash on landing
                flex = math.exp(-lt * 5.0) * math.sin(lt * math.pi * 2.0)
                self._draw_pixmap_transformed(
                    painter,
                    effect.attacker_pixmap,
                    p1,
                    scale_x=1.0 + 0.30 * flex,
                    scale_y=1.0 - 0.22 * flex,
                )
