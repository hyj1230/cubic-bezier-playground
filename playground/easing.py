"""缓动曲线引擎。

核心求解直接使用 INS-Transition 的 ``CubicBezier`` / 预设缓动函数，
不再保留旧版 ``move.py`` 中手写的二分法 cubic_bezier。
"""

from __future__ import annotations

from third_party.INS_Transition import (
    CubicBezier,
    ease,
    ease_in,
    ease_in_out,
    ease_out,
    linear,
)

__all__ = ["CubicBezier", "EasingCurve", "PRESET_ORDER", "PRESETS", "LINEAR"]

# 预设名称与 INS-Transition 内置缓动函数一一对应
_PRESET_SOLVERS: dict[str, CubicBezier] = {
    "ease": ease,
    "ease-in": ease_in,
    "ease-out": ease_out,
    "ease-in-out": ease_in_out,
    "linear": linear,
}
PRESET_ORDER = tuple(_PRESET_SOLVERS)


def _solver_points(solver: CubicBezier) -> tuple[float, float, float, float]:
    """从 INS-Transition 的求解器读取标准化控制点。"""
    return (
        round(solver.GetX1(), 12),
        round(solver.GetY1(), 12),
        round(solver.GetX2(), 12),
        round(solver.GetY2(), 12),
    )


class EasingCurve:
    """一条 CSS cubic-bezier 缓动曲线的不可变描述。"""

    __slots__ = ("_points", "_solver")

    def __init__(self, points: tuple[float, float, float, float]) -> None:
        if len(points) != 4:
            raise ValueError("cubic-bezier 需要 4 个控制点参数")
        self._points = tuple(float(value) for value in points)
        self._solver = CubicBezier(*self._points)

    @classmethod
    def from_preset(cls, name: str) -> "EasingCurve":
        return cls(_solver_points(_PRESET_SOLVERS[name]))

    @property
    def points(self) -> tuple[float, float, float, float]:
        return self._points

    @property
    def solver(self) -> CubicBezier:
        return self._solver

    def solve(self, x: float) -> float:
        """把线性进度 x（0~1）映射为缓动后的进度。"""
        return self._solver.Solve(x)

    def with_points(self, points: tuple[float, float, float, float]) -> "EasingCurve":
        return EasingCurve(points)


PRESETS = {name: EasingCurve.from_preset(name) for name in PRESET_ORDER}
LINEAR = PRESETS["linear"]
