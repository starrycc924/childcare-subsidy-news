# -*- coding: utf-8 -*-
"""
svg_engine.py — 纯 Python 原生矢量 SVG 绘图与云朵词云排布引擎

功能说明：
1. 提供轻量级、零依赖的面向对象的 Python SVG 画布构建器 SVGCanvas；
2. 统一维护高饱和矿物色系色板（COL）、平滑三次贝塞尔路径生成器（smooth_path）；
3. 内置 8 瓣积云轮廓掩码（in_cloud / box_in_cloud）与黄金角阿基米德螺旋零重叠词云布局算法。
"""

from __future__ import annotations

import html
import math
from typing import Any

# 统一矿物色系设计令牌
COL: dict[str, str] = {
    "coral": "#E6523B",
    "coralD": "#BE3924",
    "coralL": "#F9B8AC",
    "cobalt": "#2A62B5",
    "cobaltD": "#1C488C",
    "cobaltL": "#AECBF2",
    "saffron": "#EEA51F",
    "saffronD": "#BC7B09",
    "saffronL": "#FAD98C",
    "emerald": "#1B987B",
    "emeraldD": "#11745D",
    "plum": "#7B68C4",
    "ink": "#171B24",
    "ink2": "#3E4554",
    "muted": "#78808F",
    "grid": "rgba(23,27,36,0.08)",
}


def _fmt_attr(val: Any) -> str:
    """格式化 SVG 属性值，自动转义特殊字符。"""
    if isinstance(val, float):
        s = f"{val:.2f}".rstrip("0").rstrip(".")
        return s if s != "-0" else "0"
    return html.escape(str(val), quote=True)


class SVGNode:
    """单个 SVG DOM 节点（支持任意嵌套子节点与文本内容）。"""

    def __init__(self, tag: str, attrs: dict[str, Any] | None = None, text: str | None = None) -> None:
        self.tag = tag
        self.attrs = dict(attrs or {})
        self.text = text
        self.children: list[SVGNode] = []

    def add(self, tag: str, attrs: dict[str, Any] | None = None, text: str | None = None) -> "SVGNode":
        child = SVGNode(tag, attrs, text)
        self.children.append(child)
        return child

    def txt(
        self,
        x: float,
        y: float,
        content: Any,
        *,
        fill: str | None = None,
        size: float = 12,
        anchor: str = "start",
        weight: int | str = 400,
        hand: bool = False,
        font_family: str | None = None,
        attrs: dict[str, Any] | None = None,
    ) -> "SVGNode":
        fam = font_family or (
            "Kaiti SC,STKaiti,KaiTi,Georgia,serif"
            if hand
            else "PingFang SC,Microsoft YaHei,sans-serif"
        )
        node_attrs: dict[str, Any] = {
            "x": x,
            "y": y,
            "fill": fill or COL["ink2"],
            "font-size": size,
            "font-family": fam,
            "text-anchor": anchor,
            "font-weight": weight,
        }
        if attrs:
            node_attrs.update(attrs)
        return self.add("text", node_attrs, text=str(content))

    def to_xml(self) -> str:
        attr_str = "".join(
            f' {k}="{_fmt_attr(v)}"'
            for k, v in self.attrs.items()
            if v is not None
        )
        if not self.children and self.text is None:
            return f"<{self.tag}{attr_str}/>"
        inner = (html.escape(self.text) if self.text is not None else "") + "".join(
            c.to_xml() for c in self.children
        )
        return f"<{self.tag}{attr_str}>{inner}</{self.tag}>"


class SVGCanvas(SVGNode):
    """顶层 <svg> 画布容器。"""

    def __init__(self, width: float, height: float, *, viewbox: str | None = None, attrs: dict[str, Any] | None = None) -> None:
        vb = viewbox or f"0 0 {width} {height}"
        base_attrs = {"xmlns": "http://www.w3.org/2000/svg", "viewBox": vb}
        if attrs:
            base_attrs.update(attrs)
        super().__init__("svg", base_attrs)
        self.width = width
        self.height = height


def smooth_path(pts: list[tuple[float, float]]) -> str:
    """将折线点列转换为平滑水平切线三次贝塞尔路径（用于堆叠面积图与占比曲线）。"""
    if not pts:
        return ""
    parts = [f"M {pts[0][0]:.2f},{pts[0][1]:.2f}"]
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        mx = (x0 + x1) / 2.0
        parts.append(f"C {mx:.2f},{y0:.2f} {mx:.2f},{y1:.2f} {x1:.2f},{y1:.2f}")
    return " ".join(parts)


# ==============================================================================
# 云朵造型词云几何掩码与零重叠螺旋排布引擎（纯 Python 实现）
# ==============================================================================
CLOUD_PUFFS: list[tuple[float, float, float, float]] = [
    (570, 174, 240, 158),  # 中央高耸云顶
    (340, 218, 178, 124),  # 左侧云肩
    (800, 214, 182, 126),  # 右侧云肩
    (186, 290, 146, 90),   # 远左圆润云颊
    (954, 288, 148, 92),   # 远右圆润云颊
    (420, 316, 205, 72),   # 左下云腹
    (720, 316, 205, 72),   # 右下云腹
    (570, 326, 245, 66),   # 中央云底
]

CLOUD_SILHOUETTE_PATH = (
    "M 186,386 C 84,386 40,334 50,272 C 60,214 116,188 176,194 "
    "C 198,122 270,84 356,96 C 408,32 488,12 570,12 "
    "C 652,12 734,32 786,94 C 872,82 946,122 968,192 "
    "C 1028,186 1082,212 1092,270 C 1102,332 1058,386 954,386 "
    "C 858,393 710,398 570,398 C 430,398 282,393 186,386 Z"
)


def in_cloud(px: float, py: float) -> bool:
    """判断坐标点 (px, py) 是否落在 8 瓣积云轮廓内部。"""
    for cx, cy, rx, ry in CLOUD_PUFFS:
        dx = (px - cx) / rx
        dy = (py - cy) / ry
        if dx * dx + dy * dy <= 1.0:
            return True
    return False


def box_in_cloud(left: float, right: float, top: float, bot: float) -> bool:
    """严格检查词框的 4 个顶点与 4 条边中点全部位于云朵内部。"""
    mx = (left + right) / 2.0
    my = (top + bot) / 2.0
    return (
        in_cloud(left, top) and in_cloud(right, top)
        and in_cloud(left, bot) and in_cloud(right, bot)
        and in_cloud(mx, top) and in_cloud(mx, bot)
        and in_cloud(left, my) and in_cloud(right, my)
    )


def layout_cloud_words(items: list[tuple[str, int, str, str]]) -> tuple[int, int, list[dict[str, Any]]]:
    """
    在 1140×420 画布上执行黄金角阿基米德螺旋碰撞检测，
    将全部关键词无重叠排布于积云轮廓内部。
    """
    W, H = 1140, 420
    cx0, cy0 = 570.0, 248.0
    max_f = items[0][1]
    min_f = items[-1][1]
    is_small = len(items) <= 48
    min_fs = 16.0 if is_small else 14.5
    span_fs = 46.0 if is_small else 42.5
    pow_exp = 0.72 if is_small else 0.84

    placed: list[tuple[float, float, float, float]] = []
    results: list[dict[str, Any]] = []

    for idx, (word, freq, pct, dim) in enumerate(items):
        t = 1.0 if max_f == min_f else (freq - min_f) / (max_f - min_f)
        fs = round(min_fs + (t ** pow_exp) * span_fs, 1)
        pad_x = 7.5 if idx < 3 else (5.0 if idx < 14 else 3.5)
        pad_y = 3.8 if idx < 3 else 2.4
        ls_factor = 1.07 if (len(word) <= 2 and idx < 16) else 1.02
        bw = len(word) * fs * ls_factor + pad_x * 2.0
        bh = fs * 1.11 + pad_y * 2.0
        start_angle = idx * 2.399963  # 黄金角分散聚类

        placed_ok = False
        fx, fy = cx0, cy0
        for step in range(9600):
            ang = start_angle + step * 0.17
            rad = 0.0 if idx == 0 else (3.9 * math.sqrt(step))
            x = cx0 + math.cos(ang) * rad * 1.56
            y = cy0 + math.sin(ang) * rad * 0.78
            left, right = x - bw / 2.0, x + bw / 2.0
            top, bot = y - bh / 2.0, y + bh / 2.0
            if left < 36 or right > W - 36 or top < 14 or bot > H - 22:
                continue
            if not box_in_cloud(left, right, top, bot):
                continue
            hit = False
            for pl, pr, pt, pb in placed:
                if not (right <= pl or left >= pr or bot <= pt or top >= pb):
                    hit = True
                    break
            if not hit:
                placed.append((left, right, top, bot))
                fx, fy = x, y
                placed_ok = True
                break

        if placed_ok:
            results.append({
                "word": word,
                "freq": freq,
                "pct": pct,
                "dim": dim,
                "fs": fs,
                "x": round(fx, 1),
                "y": round(fy, 1),
                "idx": idx,
            })

    return W, H, results
