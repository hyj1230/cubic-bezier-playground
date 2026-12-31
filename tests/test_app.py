import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

try:
    import pygame
except ImportError:
    pygame = None


class _FakeClock:
    def get_fps(self) -> float:
        return 59.6


@unittest.skipIf(pygame is None, "未安装 pygame，跳过界面冒烟测试")
class AppSmokeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from playground import config
        from playground.app import PlaygroundApp

        cls.config = config
        cls.app = PlaygroundApp()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_caption_shows_live_fps(self):
        app = self.app
        original_clock = app.clock
        app.clock = _FakeClock()
        app._fps_timer = 0.0
        try:
            app._update_caption(self.config.FPS_DISPLAY_INTERVAL + 0.01)
            self.assertEqual(
                pygame.display.get_caption()[0],
                f"{self.config.CAPTION} (60 FPS)",
            )
        finally:
            app.clock = original_clock

    def test_click_preset_changes_main_curve(self):
        app = self.app
        card = next(card for card in app.cards if card.name == "ease-out")
        app.handle_event(
            pygame.event.Event(
                pygame.MOUSEBUTTONDOWN,
                button=1,
                pos=card.rect.center,
            )
        )
        self.assertEqual(app.main_curve.easing.points, card.curve.easing.points)
        app.update(0.0)
        app.draw()

    def test_drag_control_point(self):
        app = self.app
        before = app.main_curve.easing.points
        point = app.main_curve.control_points[0]
        pos = (round(point[0]), round(point[1]))
        app.handle_event(
            pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos)
        )
        self.assertTrue(app.main_curve.dragging)
        app.handle_event(
            pygame.event.Event(pygame.MOUSEMOTION, pos=(pos[0] + 10, pos[1] + 5))
        )
        app.handle_event(
            pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=(pos[0] + 10, pos[1] + 5))
        )
        self.assertFalse(app.main_curve.dragging)
        self.assertNotEqual(app.main_curve.easing.points, before)

    def test_preview_hides_boxes_in_snapshot_and_toggles(self):
        app = self.app
        app.main_curve.set_easing(app.cards[0].curve.easing)
        app.box_x = self.config.PREVIEW_START_X
        app.preview_active = False
        app.preview_requested = False
        app.handle_event(
            pygame.event.Event(
                pygame.MOUSEBUTTONDOWN,
                button=1,
                pos=app.go_button.rect.center,
            )
        )
        self.assertTrue(app.preview_requested)
        app.update(0.0)
        app.draw()
        self.assertTrue(app.preview_active)
        self.assertIsNotNone(app.preview_background)
        self.assertEqual(
            tuple(app.preview_background.get_at((340, 480)))[:3],
            self.config.WHITE,
        )
        app.update(app.preview_duration + 0.01)
        app.draw()
        self.assertFalse(app.preview_active)
        self.assertEqual(app.box_x, self.config.PREVIEW_END_X)


if __name__ == "__main__":
    unittest.main()
