"""可编辑的 cubic-bezier 曲线控件。"""

from __future__ import annotations

from dataclasses import dataclass

import pygame

from .config import (
    AUX_LINE_COLOR,
    BLACK,
    GRAY_LABEL,
    PINK,
    POINT_BORDER,
    TEAL,
    WHITE,
)
from .easing import EasingCurve

SAMPLE_COUNT = 300


@dataclass(frozen=True)
class CurveStyle:
    line_width: int
    line_color: tuple[int, int, int]
    aux_line_width: int
    aux_line_color: tuple[int, int, int]
    point_radius: int
    point_color: tuple[int, int, int]
    control_point_radius: int
    control_point_colors: tuple[tuple[int, int, int], tuple[int, int, int]]
    border_color: tuple[int, int, int] | None = None
    border_width: int = 0


MAIN_CURVE_STYLE = CurveStyle(
    line_width=5,
    line_color=BLACK,
    aux_line_width=3,
    aux_line_color=AUX_LINE_COLOR,
    point_radius=10,
    point_color=WHITE,
    control_point_radius=10,
    control_point_colors=(PINK, TEAL),
    border_color=POINT_BORDER,
    border_width=2,
)

PRESET_CURVE_STYLE = CurveStyle(
    line_width=2,
    line_color=BLACK,
    aux_line_width=1,
    aux_line_color=GRAY_LABEL,
    point_radius=2,
    point_color=BLACK,
    control_point_radius=2,
    control_point_colors=(GRAY_LABEL, GRAY_LABEL),
)


class CurveWidget:
    """在矩形内绘制一条缓动曲线，并支持拖动两个控制点。"""

    def __init__(
        self,
        rect: pygame.Rect,
        easing: EasingCurve,
        style: CurveStyle,
        *,
        editable: bool = False,
    ) -> None:
        self.rect = pygame.Rect(rect)
        self.easing = easing
        self.style = style
        self.editable = editable
        self._drag_index: int | None = None
        self._path_cache: list[tuple[float, float]] | None = None

    @property
    def dragging(self) -> bool:
        return self._drag_index is not None

    @property
    def start(self) -> tuple[int, int]:
        return self.rect.left, self.rect.bottom

    @property
    def end(self) -> tuple[int, int]:
        return self.rect.right, self.rect.top

    def _screen_point(self, x: float, y: float) -> tuple[float, float]:
        return (
            self.rect.left + x * self.rect.width,
            self.rect.bottom - y * self.rect.height,
        )

    def _normalized_point(self, pos: tuple[int, int]) -> tuple[float, float]:
        return (
            (pos[0] - self.rect.left) / self.rect.width,
            (self.rect.bottom - pos[1]) / self.rect.height,
        )

    @property
    def control_points(self) -> tuple[tuple[float, float], tuple[float, float]]:
        x1, y1, x2, y2 = self.easing.points
        return self._screen_point(x1, y1), self._screen_point(x2, y2)

    def set_easing(self, easing: EasingCurve) -> None:
        self.easing = easing
        self._path_cache = None

    def start_drag(self, pos: tuple[int, int]) -> bool:
        if not self.editable:
            return False
        radius = self.style.control_point_radius + 2
        for index, point in enumerate(self.control_points, start=1):
            if (pos[0] - point[0]) ** 2 + (pos[1] - point[1]) ** 2 <= radius ** 2:
                self._drag_index = index
                return True
        return False

    def drag_to(self, pos: tuple[int, int]) -> None:
        if self._drag_index is None:
            return
        x, y = self._normalized_point(pos)
        x = min(max(x, 0.0), 1.0)

        points = list(self.easing.points)
        offset = 0 if self._drag_index == 1 else 2
        points[offset] = x
        points[offset + 1] = y
        self.set_easing(EasingCurve(tuple(points)))

    def end_drag(self) -> None:
        self._drag_index = None

    def _curve_path(self) -> list[tuple[float, float]]:
        if self._path_cache is None:
            self._path_cache = [
                self._screen_point(i / SAMPLE_COUNT, self.easing.solve(i / SAMPLE_COUNT))
                for i in range(SAMPLE_COUNT + 1)
            ]
        return self._path_cache

    def _draw_point(
        self,
        surface: pygame.Surface,
        pos: tuple[float, float],
        radius: int,
        color: tuple[int, int, int],
    ) -> None:
        center = (int(pos[0]), int(pos[1]))
        pygame.draw.circle(surface, color, center, radius)
        if self.style.border_color and self.style.border_width:
            pygame.draw.circle(
                surface,
                self.style.border_color,
                center,
                radius,
                self.style.border_width,
            )

    def draw(self, surface: pygame.Surface) -> None:
        style = self.style
        start = self.start
        end = self.end
        control1, control2 = self.control_points

        pygame.draw.line(surface, style.aux_line_color, start, control1, style.aux_line_width)
        pygame.draw.line(surface, style.aux_line_color, control2, end, style.aux_line_width)

        points = [(int(x), int(y)) for x, y in self._curve_path()]
        pygame.draw.lines(surface, style.line_color, False, points, style.line_width)

        self._draw_point(surface, start, style.point_radius, style.point_color)
        self._draw_point(surface, end, style.point_radius, style.point_color)
        self._draw_point(surface, control1, style.control_point_radius, style.control_point_colors[0])
        self._draw_point(surface, control2, style.control_point_radius, style.control_point_colors[1])
