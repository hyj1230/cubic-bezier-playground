"""界面控件：预设卡片、时间滑块、GO 按钮。"""

from __future__ import annotations

import pygame

from third_party.INS_Transition import State, TransitionData, TransitionGroup, linear

from .assets import Assets
from .config import (
    CARD_DEFAULT,
    CARD_HOVER,
    CARD_HOVER_TRANSITION,
    CARD_LABEL_GAP,
    CARD_LABEL_SIZE,
    CARD_RADIUS,
    GO_DEFAULT,
    GO_HOVER,
    GO_RADIUS,
    GO_TEXT,
    GO_TEXT_SIZE,
    GRAY_LABEL,
    PRESET_CURVE_INSET,
    SLIDER_BORDER,
    SLIDER_FILL,
    SLIDER_KNOB_SIZE,
    SLIDER_MAX,
    SLIDER_MIN,
    SLIDER_STEPS,
    SLIDER_TRACK,
    WHITE,
)
from .curve import PRESET_CURVE_STYLE, CurveWidget
from .easing import EasingCurve


def _lerp_color(t: float, color1: pygame.Color, color2: pygame.Color) -> pygame.Color:
    return color1.lerp(color2, t)


class PresetCard:
    """一个预设缓动曲线卡片；悬停时通过 INS-Transition 平滑变色。"""

    def __init__(
        self,
        name: str,
        rect: pygame.Rect,
        easing: EasingCurve,
    ) -> None:
        self.name = name
        self.rect = pygame.Rect(rect)
        inset = PRESET_CURVE_INSET
        self.curve = CurveWidget(
            self.rect.inflate(-2 * inset, -2 * inset),
            easing,
            PRESET_CURVE_STYLE,
        )

        self.color = pygame.Color(*CARD_DEFAULT)
        default_state = State.create(
            color=(pygame.Color(*CARD_DEFAULT), TransitionData(CARD_HOVER_TRANSITION, linear))
        )
        hover_state = State.create(
            color=(pygame.Color(*CARD_HOVER), TransitionData(CARD_HOVER_TRANSITION, linear))
        )
        self._group = TransitionGroup(
            self,
            default_state,
            lerp_funcs={"color": _lerp_color},
            hover=hover_state,
        )
        self._hovered = False

    def update(self, mouse_pos: tuple[int, int]) -> None:
        hovered = self.rect.collidepoint(mouse_pos)
        if hovered != self._hovered:
            self._hovered = hovered
            self._group.set_state("hover" if hovered else "default")
        self._group.update()

    def draw(self, surface: pygame.Surface, assets: Assets) -> None:
        pygame.draw.rect(surface, self.color, self.rect, border_radius=CARD_RADIUS)
        self.curve.draw(surface)
        label = assets.text(self.name, CARD_LABEL_SIZE, GRAY_LABEL)
        surface.blit(
            label,
            (
                self.rect.centerx - label.get_width() // 2,
                self.rect.bottom + CARD_LABEL_GAP,
            ),
        )


class Slider:
    def __init__(
        self,
        track_rect: pygame.Rect,
        knob_image: pygame.Surface,
        initial_index: int,
    ) -> None:
        self.track = pygame.Rect(track_rect)
        self.knob_image = knob_image
        self.knob_size = SLIDER_KNOB_SIZE
        self.travel = self.track.width - self.knob_size[0]
        self.index = initial_index
        self.dragging = False
        self._drag_offset = 0

    @property
    def value(self) -> float:
        return SLIDER_MIN + (SLIDER_MAX - SLIDER_MIN) * self.index / (SLIDER_STEPS - 1)

    @property
    def knob_rect(self) -> pygame.Rect:
        x = self.track.x + round(self.travel * self.index / (SLIDER_STEPS - 1))
        return pygame.Rect(x, self.track.y, *self.knob_size)

    def begin_drag(self, pos: tuple[int, int]) -> bool:
        knob = self.knob_rect
        if not knob.collidepoint(pos):
            return False
        self.dragging = True
        self._drag_offset = pos[0] - knob.x
        return True

    def drag_to(self, pos: tuple[int, int]) -> None:
        if not self.dragging:
            return
        x = pos[0] - self._drag_offset
        x = min(max(x, self.track.x), self.track.x + self.travel)
        self.index = round((x - self.track.x) / self.travel * (SLIDER_STEPS - 1))

    def end_drag(self) -> None:
        self.dragging = False

    def draw(self, surface: pygame.Surface) -> None:
        track = self.track
        pygame.draw.rect(surface, SLIDER_TRACK, track, border_radius=30)

        fill_width = self.knob_rect.x - track.x + self.knob_size[0]
        fill_rect = pygame.Rect(track.x, track.y, fill_width, track.height)
        pygame.draw.rect(surface, SLIDER_FILL, fill_rect, border_radius=30)

        border_rect = pygame.Rect(track.x - 2, track.y - 2, track.width + 4, track.height + 4)
        pygame.draw.rect(surface, SLIDER_BORDER, border_rect, 2, border_radius=30)
        surface.blit(self.knob_image, self.knob_rect.topleft)


class GoButton:
    def __init__(self, rect: pygame.Rect) -> None:
        self.rect = pygame.Rect(rect)

    def draw(self, surface: pygame.Surface, assets: Assets, hovered: bool) -> None:
        color = GO_HOVER if hovered else GO_DEFAULT
        pygame.draw.rect(surface, color, self.rect, border_radius=GO_RADIUS)
        text = assets.text(GO_TEXT, GO_TEXT_SIZE, WHITE)
        surface.blit(text, text.get_rect(center=self.rect.center))
