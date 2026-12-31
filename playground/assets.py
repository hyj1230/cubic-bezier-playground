"""图片、字体和文本渲染的加载与缓存。"""

from __future__ import annotations

import pygame

from .config import BLACK, FONT_CANDIDATES, FONT_PATH, IMAGE_DIR


class Assets:
    def __init__(self) -> None:
        self._images: dict[str, pygame.Surface] = {}
        self._fonts: dict[int, pygame.font.Font] = {}
        self._texts: dict[tuple[str, int, tuple[int, int, int]], pygame.Surface] = {}
        self._font_path = self._find_font()

    @staticmethod
    def _find_font() -> str | None:
        if FONT_PATH.is_file():
            return str(FONT_PATH)
        for name in FONT_CANDIDATES:
            try:
                path = pygame.font.match_font(name)
            except Exception:
                path = None
            if path:
                return path
        return None

    def image(self, filename: str) -> pygame.Surface:
        surface = self._images.get(filename)
        if surface is None:
            surface = pygame.image.load(str(IMAGE_DIR / filename)).convert_alpha()
            self._images[filename] = surface
        return surface

    def font(self, size: int) -> pygame.font.Font:
        font = self._fonts.get(size)
        if font is None:
            font = pygame.font.Font(self._font_path, size)
            self._fonts[size] = font
        return font

    def text(self, text: str, size: int, color: tuple[int, int, int] = BLACK) -> pygame.Surface:
        color = tuple(color)
        key = (text, size, color)
        surface = self._texts.get(key)
        if surface is None:
            surface = self.font(size).render(text, True, color)
            self._texts[key] = surface
        return surface

    def draw_text(
        self,
        target: pygame.Surface,
        text: str,
        pos: tuple[int, int],
        size: int = 30,
        color: tuple[int, int, int] = BLACK,
    ) -> None:
        target.blit(self.text(text, size, color), pos)
