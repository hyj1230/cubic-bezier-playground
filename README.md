# Cubic Bezier Playground（贝塞尔缓动曲线演示）

一个用 **Pygame** 写的 CSS `cubic-bezier` 缓动曲线实验场：拖动两个控制点，点击预设曲线，调节时间，然后按 **GO!** 对照非线性缓动与线性运动。

核心缓动求解直接使用 [INS-Transition](https://github.com/hyj1230/INS-Transition) 的 `CubicBezier` 和预设缓动函数。旧版 `move.py` 中手写的 `calc`、二分法 `cubic_bezier` 和 0~100 坐标表已移除。

![主界面](docs/screenshots/main.png)

## 功能

- 在主曲线区域拖动粉色 / 青色控制点，实时改变曲线。
- 五个预设曲线：`ease`、`ease-in`、`ease-out`、`ease-in-out`、`linear`，悬停时卡片背景由 INS-Transition 的 `TransitionGroup` 做颜色过渡。
- 时间滑块可在 **0.1~10.0 秒**之间选择预览时长。
- 点击 **GO!** 后，粉色方块按当前自定义曲线运动，青色方块按 `linear` 运动，直观对比两者；再次点击会从终点反向运动。
- 顶部实时显示当前控制点，格式为 `CubicBezier(x1, y1, x2, y2)`（坐标已归一化到 0~1）。
- 窗口标题栏每 0.5 秒刷新一次实时 FPS，例如 `Cubic Bezier Playground — INS-Transition (60 FPS)`。

![预览对比](docs/screenshots/preview.png)

## 运行

环境要求：**Python 3.9 及以上**、**pygame 2.5 及以上**。已在 Python 3.13 + pygame 2.6.1 下验证。INS-Transition 已内嵌在仓库中，运行时不需要联网。

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
python main.py
```

## 操作

| 操作 | 方式 |
| --- | --- |
| 修改曲线 | 按住粉色或青色控制点拖动 |
| 套用预设 | 鼠标左键点击右侧的 `ease` 等卡片 |
| 调整预览时长 | 拖动时间滑块上的粉色圆球 |
| 开始 / 反向预览 | 点击 `GO!` |
| 退出 | 关闭窗口 |

控制点的横坐标被限制在 0\~1 之间；纵坐标不做限制，因此可以做出超出 0\~1 的 overshoot 缓动曲线。

## 核心缓动

旧实现使用的是 `move.cubic_bezier()`：对手写贝塞尔求值做二分逼近。现在项目使用 INS-Transition 的实现：

```python
from third_party.INS_Transition import CubicBezier, ease, linear

curve = CubicBezier(0.25, 0.10, 0.25, 1.00)  # 也可以直接使用 ease
curve.Solve(0.5)  # 传入进度 0~1，返回缓动后的进度
```

`playground/easing.py` 中的 `EasingCurve` 只是对这一求解器的薄封装，供界面读取控制点、计算预览值和绘制曲线；`playground/curve.py` 用 `EasingCurve.solve()` 绘制曲线，`playground/app.py` 用同一个求解器驱动预览方块。

预设卡片使用了 INS-Transition 的 `State`、`TransitionData`、`TransitionGroup` 和 `linear`，因此卡片悬停时的颜色变化也由该库完成。

## 项目结构

```text
.
├── LICENSE                 # AGPL-3.0
├── main.py
├── requirements.txt
├── playground/
│   ├── app.py              # 主循环、布局、事件与预览动画
│   ├── assets.py           # 图片/字体/文本缓存
│   ├── config.py           # 尺寸、颜色与布局常量
│   ├── curve.py            # 可编辑曲线的绘制与拖动
│   ├── easing.py           # INS-Transition 缓动求解封装
│   └── widgets.py          # 预设卡片、滑块、GO 按钮
├── third_party/
│   └── INS_Transition/     # 内嵌的 INS-Transition 源码（AGPL-3.0）
├── assets/
│   ├── fonts/HarmonyOS_Regular.ttf
│   └── images/
├── docs/screenshots/
└── tests/
```

## 测试

```bash
python -m unittest discover -s tests -v
```

共 9 个测试：

- 5 个缓动核心测试：验证预设来自 INS-Transition、预设和自定义曲线都调用同一个 `CubicBezier` 求解器、`linear` 接近恒等映射等。它们不依赖 pygame。
- 4 个界面冒烟测试：点击预设、拖动控制点、GO 预览及截图隐藏起始方块、窗口标题栏 FPS。没有安装 pygame 时会自动跳过。

## 与原项目的关系

本项目由 [pygame非线性（贝塞尔曲线）](https://github.com/InverseSkyTeam/ins-creations-archive/tree/main/29968040/python-44777015) 重构而来。

本次重构保留了原来的界面布局、操作手感和图片素材，但做了这些清理：

- 移除了原项目顶部依赖 `asset_info.json` 的平台校验 / 防盗代码；项目现在可以独立运行。
- 移除了 `old.py` 旧原型和把界面截图写到 `screen.png` 的逻辑，预览背景改为内存中的 `Surface`。
- 把 `move.py` 里的缓动求解、预设数据和贝塞尔绘制拆成了更清楚的模块。
- 修正图片文件名：原 `image/bezier_bg.jpg` 实际是 PNG，重命名为 `assets/images/curve_bg.png`；其他图片也换成了更明确的名字。
- 使用项目使用者提供的 `assets/fonts/HarmonyOS_Regular.ttf`（HarmonyOS Sans SC）；找不到时再回退到系统字体。
- 修正文字布局：GO! 按钮文字居中，预设卡片标签居中，预览方块内两行文字不再重叠，坐标轴标签避开控制点 / 端点。

## 许可证

本项目采用与 INS-Transition 相同的 **GNU AGPL-3.0** 许可证，完整条款见 [LICENSE](LICENSE)。

内嵌的 `third_party/INS_Transition` 来自 [hyj1230/INS-Transition](https://github.com/hyj1230/INS-Transition)（commit `839a98b`），同样使用 **AGPL-3.0**，见 [third_party/INS_Transition/LICENSE](third_party/INS_Transition/LICENSE)。
