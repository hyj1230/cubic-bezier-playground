import unittest

from third_party.INS_Transition import (
    CubicBezier,
    ease,
    ease_in,
    ease_in_out,
    ease_out,
    linear,
)
from playground.easing import EasingCurve, LINEAR, PRESET_ORDER, PRESETS


SOLVERS = {
    "ease": ease,
    "ease-in": ease_in,
    "ease-out": ease_out,
    "ease-in-out": ease_in_out,
    "linear": linear,
}
SAMPLE_X = (0.0, 0.1, 0.25, 0.5, 0.75, 0.9, 1.0)


class EasingCurveTest(unittest.TestCase):
    def test_presets_come_from_ins_transition(self):
        self.assertEqual(PRESET_ORDER, tuple(SOLVERS))
        for name, solver in SOLVERS.items():
            curve = PRESETS[name]
            self.assertEqual(
                curve.points,
                (
                    round(solver.GetX1(), 12),
                    round(solver.GetY1(), 12),
                    round(solver.GetX2(), 12),
                    round(solver.GetY2(), 12),
                ),
            )
            for x in SAMPLE_X:
                self.assertAlmostEqual(curve.solve(x), solver.Solve(x), places=12)

    def test_custom_curve_uses_ins_transition_solver(self):
        points = (0.2, 0.8, 0.7, 0.1)
        curve = EasingCurve(points)
        solver = CubicBezier(*points)
        for x in SAMPLE_X:
            self.assertAlmostEqual(curve.solve(x), solver.Solve(x), places=12)

    def test_linear_preset_is_identity(self):
        for x in SAMPLE_X:
            self.assertAlmostEqual(LINEAR.solve(x), x, places=6)

    def test_curve_requires_four_points(self):
        with self.assertRaises(ValueError):
            EasingCurve((0.1, 0.2, 0.3))

    def test_with_points_returns_new_curve(self):
        curve = PRESETS["ease"]
        changed = curve.with_points((0.2, 0.3, 0.4, 0.5))
        self.assertIsNot(changed, curve)
        self.assertEqual(curve.points, PRESETS["ease"].points)
        self.assertEqual(changed.points, (0.2, 0.3, 0.4, 0.5))


if __name__ == "__main__":
    unittest.main()
