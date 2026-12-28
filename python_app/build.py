# -*- coding: utf-8 -*-
"""
build.py — Python 静态数据新闻网页一键构建脚本

运行方式：
    python build.py

功能说明：
1. 调用 data_pipeline.py 核算 31 省覆盖率、收入年数、天门同比与分孩次增量；
2. 调用 charts.py 与 svg_engine.py 使用纯 Python 渲染全部 17 幅交互式 SVG 图表；
3. 调用 templates.py 组装完整 24 页网页并导出至 dist/index.html（同时复制必需图片资源至 dist/assets/）。
"""

from __future__ import annotations

import base64
import shutil
from pathlib import Path

from data_pipeline import (
    ASSETS_DIR,
    compute_prov31_coverage,
    compute_tianmen_parity,
    compute_tianmen_yoy,
)
from templates import build_html

DIST_DIR = Path(__file__).resolve().parent / "dist"
REQUIRED_ASSETS = (
    "felt_bg_light.png",
    "felt_bg_dark.png",
    "felt_cover.png",
    "felt_epilogue.png",
)


def build_site(output_dir: Path | None = None) -> Path:
    """构建完整静态站点并返回生成的 index.html 路径。"""
    target_dir = output_dir or DIST_DIR
    assets_out = target_dir / "assets"
    assets_out.mkdir(parents=True, exist_ok=True)

    # 1. 运行数据核算与全部 17 幅图表的 Python SVG 渲染
    html_content = build_html()
    index_path = target_dir / "index.html"
    index_path.write_text(html_content, encoding="utf-8")

    # 2. 复制静态背景与插画资源（注：中国地图已由 Python 直接渲染进 HTML，无需加载外部 JS）
    standalone_html = html_content
    for name in REQUIRED_ASSETS:
        src = ASSETS_DIR / name
        if src.exists():
            shutil.copy2(src, assets_out / name)
            b64 = base64.b64encode(src.read_bytes()).decode("ascii")
            standalone_html = standalone_html.replace(f"assets/{name}", f"data:image/png;base64,{b64}")

    # 3. 同步由 Python 生成可直接双击/发送的「单文件离线完整版 HTML」
    standalone_path = target_dir / "育儿补贴第一年_Python生成单文件版.html"
    standalone_path.write_text(standalone_html, encoding="utf-8")

    # 4. 打印简明构建报告（方便答辩/汇报现场演示 Python 运算输出）
    prov31 = compute_prov31_coverage()
    shanghai = next(p for p in prov31 if p[0] == "上海")
    tibet = next(p for p in prov31 if p[0] == "西藏")
    tm_yoy = compute_tianmen_yoy()
    tm_parity = compute_tianmen_parity()

    print("=" * 62)
    print("《育儿补贴第一年：能否托住下降的出生率？》Python 构建完成")
    print("=" * 62)
    print(f"• 31 省 3600 元覆盖率核算：上海 {shanghai[2]}% ～ 西藏 {tibet[2]}%（相差 {tibet[2]/shanghai[2]:.2f} 倍）")
    print(f"• 天门出生人口同比增速核算：2024 年 +{tm_yoy[9]}%，2025 年 +{tm_yoy[10]}%")
    print(f"• 天门分孩次增量贡献核算：一孩 {tm_parity[0]['sh']}（{tm_parity[0]['g']}）")
    print("• 已通过 Python SVG 引擎渲染：17 幅数据可视化图表（含 31 省地图、8 瓣云朵词云、桑基图、玫瑰图）")
    print(f"• 标准部署入口：{index_path} ({index_path.stat().st_size / 1024:.1f} KB)")
    print(f"• 单文件离线版：{standalone_path} ({standalone_path.stat().st_size / (1024 * 1024):.2f} MB)")
    print("=" * 62)
    return index_path


if __name__ == "__main__":
    build_site()
