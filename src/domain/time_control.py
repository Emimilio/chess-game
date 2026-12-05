from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class TimeCategory(Enum):
    BULLET = "Bullet"
    BLITZ = "Blitz"
    RAPID = "Rapid"
    CLASSICAL = "Classical"
    UNTIMED = "Untimed"


@dataclass(frozen=True)
class TimeControl:
    """Represents a standard chess game time control preset."""

    key: str
    category: TimeCategory
    label: str
    initial_seconds: int
    increment_seconds: int = 0

    @property
    def is_timed(self) -> bool:
        return self.initial_seconds > 0

    @property
    def display_name(self) -> str:
        if not self.is_timed:
            return "Untimed"
        return f"{self.category.value} • {self.label}"


TIME_CONTROLS: list[TimeControl] = [
    TimeControl("bullet_1_0", TimeCategory.BULLET, "1 min", 60, 0),
    TimeControl("bullet_1_1", TimeCategory.BULLET, "1 | 1", 60, 1),
    TimeControl("bullet_2_1", TimeCategory.BULLET, "2 | 1", 120, 1),
    TimeControl("blitz_3_0", TimeCategory.BLITZ, "3 min", 180, 0),
    TimeControl("blitz_3_2", TimeCategory.BLITZ, "3 | 2", 180, 2),
    TimeControl("blitz_5_0", TimeCategory.BLITZ, "5 min", 300, 0),
    TimeControl("rapid_10_0", TimeCategory.RAPID, "10 min", 600, 0),
    TimeControl("rapid_15_10", TimeCategory.RAPID, "15 | 10", 900, 10),
    TimeControl("classical_30_0", TimeCategory.CLASSICAL, "30 min", 1800, 0),
    TimeControl("classical_30_20", TimeCategory.CLASSICAL, "30 | 20", 1800, 20),
    TimeControl("untimed", TimeCategory.UNTIMED, "No Clock", 0, 0),
]

TIME_CONTROLS_BY_KEY: dict[str, TimeControl] = {tc.key: tc for tc in TIME_CONTROLS}
DEFAULT_TIME_CONTROL: TimeControl = TIME_CONTROLS_BY_KEY["rapid_10_0"]


def get_time_controls_for_category(category: TimeCategory) -> list[TimeControl]:
    """Return all presets belonging to the given TimeCategory."""
    return [tc for tc in TIME_CONTROLS if tc.category == category]


def format_clock(seconds: float | None) -> str:
    """Format remaining clock seconds in standard chess display format."""
    if seconds is None:
        return "∞"
    clamped = max(0.0, seconds)
    if clamped < 10.0:
        return f"0:0{clamped:.1f}"
    total_secs = int(clamped)
    minutes, secs = divmod(total_secs, 60)
    hours, minutes = divmod(minutes, 60)
    if hours > 0:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"
