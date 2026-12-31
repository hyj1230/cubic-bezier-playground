"""主应用：界面布局、事件处理与预览动画。"""

from __future__ import annotations

import pygame

from . import config
from .assets import Assets
from .curve import MAIN_CURVE_STYLE, CurveWidget
from .easing import LINEAR, PRESETS
from .widgets import GoButton, PresetCard, Slider


class PlaygroundApp:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption(config.CAPTION)
        self.screen = pygame.display.set_mode(config.SCREEN_SIZE)
        self.clock = pygame.time.Clock()
        self._fps_timer = 0.0
        self.assets = Assets()

        self.curve_bg = pygame.transform.scale(
            self.assets.image("curve_bg.png"),
            config.MAIN_CURVE_RECT.size,
        )
        self.shadow_top = pygame.transform.scale(
            self.assets.image("shadow_top.png"),
            (config.MAIN_CURVE_RECT.width, config.SHADOW_HEIGHT),
        )
        self.shadow_bottom = pygame.transform.scale(
            self.assets.image("shadow_bottom.png"),
            (config.MAIN_CURVE_RECT.width, config.SHADOW_HEIGHT),
        )

        self.main_curve = CurveWidget(
            config.MAIN_CURVE_RECT,
            PRESETS["ease"],
            MAIN_CURVE_STYLE,
            editable=True,
        )
        self.cards = [
            PresetCard(name, rect, PRESETS[name])
            for name, rect in config.PRESET_SPECS
        ]
        self.slider = Slider(
            config.SLIDER_TRACK_RECT,
            self.assets.image("slider_knob.png"),
            config.SLIDER_INITIAL_INDEX,
        )
        self.go_button = GoButton(config.GO_RECT)

        self.box_x = config.PREVIEW_START_X
        self.preview_requested = False
        self.preview_active = False
        self.preview_background: pygame.Surface | None = None
        self.preview_start_x = self.box_x
        self.preview_end_x = self.box_x
        self.preview_elapsed = 0.0
        self.preview_duration = 1.0

        self.running = True

    # ------------------------------------------------------------------ 事件与更新

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            self.running = False
            return
        if self.preview_active or self.preview_requested:
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            if self.main_curve.start_drag(pos):
                return
            for card in self.cards:
                if card.rect.collidepoint(pos):
                    self.main_curve.set_easing(card.curve.easing)
                    return
            if self.slider.begin_drag(pos):
                return
            if self.go_button.rect.collidepoint(pos):
                self.preview_requested = True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.main_curve.end_drag()
            self.slider.end_drag()
        elif event.type == pygame.MOUSEMOTION:
            if self.main_curve.dragging:
                self.main_curve.drag_to(event.pos)
            elif self.slider.dragging:
                self.slider.drag_to(event.pos)

    def update(self, dt: float) -> None:
        if self.preview_active:
            self.preview_elapsed += dt
            if self.preview_elapsed >= self.preview_duration:
                self.preview_elapsed = self.preview_duration
                self.box_x = self.preview_end_x
                self.preview_active = False
            return

        # 窗口失焦时可能收不到鼠标释放事件，这里做一次兜底
        if not pygame.mouse.get_pressed()[0]:
            self.main_curve.end_drag()
            self.slider.end_drag()

        mouse_pos = pygame.mouse.get_pos()
        for card in self.cards:
            card.update(mouse_pos)

    # ------------------------------------------------------------------ 绘制

    def draw(self) -> None:
        if self.preview_active:
            self._draw_preview()
            return

        self._draw_ui(draw_boxes=not self.preview_requested)
        if self.preview_requested:
            self._begin_preview()
            self._draw_preview()

    def _begin_preview(self) -> None:
        self.preview_requested = False
        self.preview_background = self.screen.copy()
        self.preview_start_x = self.box_x
        self.preview_end_x = (
            config.PREVIEW_END_X
            if self.box_x == config.PREVIEW_START_X
            else config.PREVIEW_START_X
        )
        self.preview_elapsed = 0.0
        self.preview_duration = self.slider.value
        self.preview_active = True

    def _draw_ui(self, *, draw_boxes: bool) -> None:
        self.screen.fill(config.WHITE)
        self._draw_main_curve_panel()
        self._draw_formula()

        self.assets.draw_text(
            self.screen,
            config.EASING_HEADING,
            config.EASING_HEADING_POS,
            size=config.HEADING_SIZE,
            color=config.BLACK,
        )
        for card in self.cards:
            card.draw(self.screen, self.assets)

        self.assets.draw_text(
            self.screen,
            config.PREVIEW_HEADING,
            config.PREVIEW_HEADING_POS,
            size=config.HEADING_SIZE,
            color=config.BLACK,
        )
        self.assets.draw_text(
            self.screen,
            config.TIME_LABEL,
            config.TIME_LABEL_POS,
            size=config.TIME_LABEL_SIZE,
            color=config.GRAY_LABEL,
        )
        self.slider.draw(self.screen)
        self.assets.draw_text(
            self.screen,
            f"{self.slider.value:.1f}秒",
            config.TIME_VALUE_POS,
            size=config.TIME_VALUE_SIZE,
            color=config.GRAY_LABEL,
        )

        mouse_pos = pygame.mouse.get_pos()
        go_hovered = self.go_button.rect.collidepoint(mouse_pos) and not self.preview_requested
        self.go_button.draw(self.screen, self.assets, go_hovered)

        if draw_boxes:
            self._draw_box(self.box_x, config.PREVIEW_NONLINEAR_Y, config.PINK, nonlinear=True)
            self._draw_box(self.box_x, config.PREVIEW_LINEAR_Y, config.TEAL, nonlinear=False)

    def _draw_main_curve_panel(self) -> None:
        rect = config.MAIN_CURVE_RECT
        self.screen.blit(self.shadow_top, (rect.x, rect.y - config.SHADOW_HEIGHT))
        self.screen.blit(self.shadow_bottom, (rect.x, rect.bottom))
        self.screen.blit(self.curve_bg, rect.topleft)

        pygame.draw.line(
            self.screen,
            config.AXIS_COLOR,
            (rect.left, rect.bottom),
            (rect.right, rect.bottom),
            2,
        )
        pygame.draw.line(
            self.screen,
            config.AXIS_COLOR,
            (rect.left, rect.bottom),
            (rect.left, rect.top),
            2,
        )

        self.assets.draw_text(
            self.screen,
            "时间",
            (rect.left, rect.bottom + 14),
            size=15,
            color=config.GRAY_LABEL,
        )
        progress_text = self.assets.text("任务进度", 15, config.GRAY_LABEL)
        # 稍微上移，避免与左下角控制点/端点重叠
        self.screen.blit(pygame.transform.rotate(progress_text, 90), (rect.left - 18, rect.bottom - 80))
        self.main_curve.draw(self.screen)

    def _draw_formula(self) -> None:
        x, y = config.FORMULA_POS
        p1x, p1y, p2x, p2y = self.main_curve.easing.points
        digits = config.FORMULA_DECIMALS
        pieces = (
            ("CubicBezier(", config.BLACK),
            (f"{p1x:.{digits}f}", config.PINK),
            (", ", config.BLACK),
            (f"{p1y:.{digits}f}", config.PINK),
            (", ", config.BLACK),
            (f"{p2x:.{digits}f}", config.TEAL),
            (", ", config.BLACK),
            (f"{p2y:.{digits}f}", config.TEAL),
            (")", config.BLACK),
        )
        for text, color in pieces:
            surface = self.assets.text(text, config.FORMULA_SIZE, color)
            self.screen.blit(surface, (x, y))
            x += surface.get_width()

    def _draw_box(self, x: float, y: int, color: tuple[int, int, int], *, nonlinear: bool) -> None:
        rect = pygame.Rect(round(x), y, config.PREVIEW_BOX_SIZE, config.PREVIEW_BOX_SIZE)
        pygame.draw.rect(self.screen, color, rect, border_radius=config.PREVIEW_BOX_RADIUS)
        size = config.PREVIEW_BOX_TEXT_SIZE
        font = self.assets.font(size)
        if nonlinear:
            lines = ("非", "线性")
            line_height = font.get_linesize()
            top = rect.centery - line_height * len(lines) // 2
            for index, line in enumerate(lines):
                label = self.assets.text(line, size, config.WHITE)
                self.screen.blit(
                    label,
                    (
                        rect.centerx - label.get_width() // 2,
                        top + index * line_height,
                    ),
                )
        else:
            label = self.assets.text("线性", size, config.WHITE)
            self.screen.blit(label, label.get_rect(center=rect.center))

    def _draw_preview(self) -> None:
        if self.preview_background is not None:
            self.screen.blit(self.preview_background, (0, 0))
        if self.preview_duration <= 0:
            progress = 1.0
        else:
            progress = min(self.preview_elapsed / self.preview_duration, 1.0)

        eased = self.main_curve.easing.solve(progress)
        linear_progress = LINEAR.solve(progress)
        distance = self.preview_end_x - self.preview_start_x
        self._draw_box(
            self.preview_start_x + distance * eased,
            config.PREVIEW_NONLINEAR_Y,
            config.PINK,
            nonlinear=True,
        )
        self._draw_box(
            self.preview_start_x + distance * linear_progress,
            config.PREVIEW_LINEAR_Y,
            config.TEAL,
            nonlinear=False,
        )

    # ------------------------------------------------------------------ 主循环

    def run(self) -> None:
        while self.running:
            dt = self.clock.tick(config.FPS) / 1000.0
            for event in pygame.event.get():
                self.handle_event(event)
            if not self.running:
                break
            self.update(dt)
            self.draw()
            pygame.display.flip()
            self._update_caption(dt)
        pygame.quit()

    def _update_caption(self, dt: float) -> None:
        """在窗口标题栏的括号里定期刷新实时 FPS。"""
        self._fps_timer += dt
        if self._fps_timer < config.FPS_DISPLAY_INTERVAL:
            return
        self._fps_timer = 0.0
        fps = int(round(self.clock.get_fps()))
        pygame.display.set_caption(f"{config.CAPTION} ({fps} FPS)")


def main() -> None:
    PlaygroundApp().run()
