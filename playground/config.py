"""界面布局、颜色与资源路径。"""

from __future__ import annotations

from pathlib import Path

import pygame

ROOT_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT_DIR / "assets"
IMAGE_DIR = ASSETS_DIR / "images"
FONT_PATH = ASSETS_DIR / "fonts" / "HarmonyOS_Regular.ttf"

SCREEN_SIZE = (800, 600)
FPS = 60
CAPTION = "Cubic Bezier Playground — INS-Transition"
FPS_DISPLAY_INTERVAL = 0.5

# 颜色
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY_LABEL = (153, 153, 153)
AXIS_COLOR = (153, 153, 153)
AUX_LINE_COLOR = (96, 96, 96)
POINT_BORDER = (178, 178, 178)
PINK = (255, 0, 136)
TEAL = (0, 170, 187)
CARD_DEFAULT = (229, 229, 229)
CARD_HOVER = (177, 210, 214)
SLIDER_TRACK = (238, 238, 238)
SLIDER_FILL = (255, 204, 231)
SLIDER_BORDER = (221, 221, 221)
GO_DEFAULT = (204, 204, 204)
GO_HOVER = (255, 0, 136)

# 优先使用项目内置字体；找不到时再回退到系统字体
FONT_CANDIDATES = (
    "kaiti",
    "KaiTi",
    "Kaiti SC",
    "STKaiti",
    "DFKai-SB",
    "Noto Serif CJK SC",
    "Noto Sans CJK SC",
    "Noto Sans CJK",
    "WenQuanYi Zen Hei",
    "Microsoft YaHei",
    "SimHei",
    "DejaVu Sans",
)

# 主曲线编辑区
MAIN_CURVE_RECT = pygame.Rect(20, 150, 280, 280)
SHADOW_HEIGHT = 50

# 预设卡片：(名称, 卡片位置)
PRESET_SPECS = (
    ("ease", pygame.Rect(330, 110, 100, 100)),
    ("ease-in", pygame.Rect(450, 110, 100, 100)),
    ("ease-out", pygame.Rect(570, 110, 100, 100)),
    ("ease-in-out", pygame.Rect(330, 240, 100, 100)),
    ("linear", pygame.Rect(450, 240, 100, 100)),
)
PRESET_CURVE_INSET = 20
CARD_RADIUS = 10
CARD_LABEL_SIZE = 20
CARD_LABEL_GAP = 2
CARD_HOVER_TRANSITION = "0.12s"

# 顶部公式与标题
FORMULA_POS = (100, 20)
FORMULA_SIZE = 30
FORMULA_DECIMALS = 2
EASING_HEADING = "常用的非线性移动："
EASING_HEADING_POS = (320, 70)
HEADING_SIZE = 30

# 预览与比较
PREVIEW_HEADING = "预览 & 比较："
PREVIEW_HEADING_POS = (320, 370)
TIME_LABEL = "时间："
TIME_LABEL_POS = (330, 410)
TIME_LABEL_SIZE = 15
TIME_VALUE_POS = (650, 427)
TIME_VALUE_SIZE = 20

# 时间滑块
SLIDER_TRACK_RECT = pygame.Rect(330, 430, 300, 20)
SLIDER_KNOB_SIZE = (20, 20)
SLIDER_STEPS = 100
SLIDER_MIN = 0.1
SLIDER_MAX = 10.0
SLIDER_INITIAL_INDEX = 9  # 1.0 秒

# GO! 按钮
GO_RECT = pygame.Rect(530, 370, 40, 30)
GO_TEXT = "GO!"
GO_TEXT_SIZE = 22
GO_RADIUS = 5

# 预览方块
PREVIEW_BOX_SIZE = 50
PREVIEW_BOX_RADIUS = 10
PREVIEW_NONLINEAR_Y = 470
PREVIEW_LINEAR_Y = 540
PREVIEW_START_X = 330
PREVIEW_END_X = 700
PREVIEW_BOX_TEXT_SIZE = 18
