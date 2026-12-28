# -*- coding: utf-8 -*-
"""
charts.py — 全部 17 幅数据新闻可视化图表的纯 Python 矢量生成器

说明：
- 本模块直接调用 data_pipeline.py 的核算结果与 svg_engine.py 的矢量画布，
  使用纯 Python 代码生成全部 17 幅交互式 SVG / HTML 可视化图表；
- 多视图图表（图9 宁波/嘉兴玫瑰图、图12 三视角云朵词云、图16 二孩/三孩桑基图）
  均由 Python 一次性预渲染全部视图，前端仅负责轻量切换与悬停反馈。
"""

from __future__ import annotations

import math
from typing import Any

from data_pipeline import (
    AGE_BILL_CATS,
    AGE_BILL_STAGES,
    AGING_YEARS,
    ANNUAL_BIRTHS_WAN,
    CHILDCARE_BARRIERS,
    KID_SHARE_PCT,
    LOCAL_SUBSIDY_GRADIENT,
    MACRO_YEARS,
    NATIONAL_BIRTH_YOY,
    OLD_SHARE_PCT,
    OLDER_MOTHER_MILESTONES,
    PER_CAPITA_GDP,
    POLICY_PREFERENCES,
    TFR_VALUES,
    TFR_YEARS,
    TIANMEN_BIRTHS,
    TIANMEN_SANKEY,
    TIANMEN_YEARS,
    UNEMP_25_29,
    UNEMP_MONTHS,
    WC_DATA,
    WC_DIMS,
    WC_QUOTES,
    WC_SYNONYMS,
    WORK_HOURS_AGES,
    WORK_HOURS_CUM_LOSS,
    WORK_HOURS_WEEKLY_LOSS,
    compute_age_bill_metrics,
    compute_income_ratios,
    compute_prov31_coverage,
    compute_tianmen_parity,
    compute_tianmen_yoy,
    load_china_map_data,
)
from svg_engine import (
    CLOUD_SILHOUETTE_PATH,
    COL,
    SVGCanvas,
    layout_cloud_words,
    smooth_path,
)


def render_c1() -> str:
    """图1｜2000—2025 年中国人均 GDP 与出生人口双轴折线图。"""
    w, h = 1040, 335
    pad = {"l": 54, "r": 60, "t": 36, "b": 44}
    iw, ih = w - pad["l"] - pad["r"], h - pad["t"] - pad["b"]
    s = SVGCanvas(w, h)

    x_at = lambda i: pad["l"] + (i / 25.0) * iw
    y_l = lambda v: pad["t"] + ih - (v / 110000.0) * ih
    y_r = lambda v: pad["t"] + ih - ((v - 600.0) / 1350.0) * ih

    for v in (0, 25000, 50000, 75000, 100000):
        s.add("line", {"x1": pad["l"], "y1": y_l(v), "x2": pad["l"] + iw, "y2": y_l(v), "stroke": COL["grid"]})
        s.txt(pad["l"] - 8, y_l(v) + 4, "0" if v == 0 else f"{v / 10000:g}万", anchor="end", size=11.5, fill=COL["cobaltD"])

    for v in (600, 1000, 1400, 1800):
        s.txt(pad["l"] + iw + 8, y_r(v) + 4, f"{v}万", size=11.5, fill=COL["coralD"])

    s.txt(pad["l"], pad["t"] - 14, "人均 GDP（元）", size=12.5, weight=700, fill=COL["cobaltD"])
    s.txt(pad["l"] + iw, pad["t"] - 14, "全年出生人口（万人）", anchor="end", size=12.5, weight=700, fill=COL["coralD"])

    gdp_area = f"M {x_at(0):.2f},{y_l(0):.2f} " + " ".join(f"L {x_at(i):.2f},{y_l(v):.2f}" for i, v in enumerate(PER_CAPITA_GDP)) + f" L {x_at(25):.2f},{y_l(0):.2f} Z"
    brt_area = f"M {x_at(0):.2f},{pad['t'] + ih:.2f} " + " ".join(f"L {x_at(i):.2f},{y_r(v):.2f}" for i, v in enumerate(ANNUAL_BIRTHS_WAN)) + f" L {x_at(25):.2f},{pad['t'] + ih:.2f} Z"
    s.add("path", {"d": gdp_area, "fill": "url(#gCobaltArea)"})
    s.add("path", {"d": brt_area, "fill": "url(#gCoralArea)", "opacity": 0.55})

    s.add("polyline", {"class": "anim-line", "points": " ".join(f"{x_at(i):.2f},{y_l(v):.2f}" for i, v in enumerate(PER_CAPITA_GDP)), "fill": "none", "stroke": COL["cobalt"], "stroke-width": 3.5, "stroke-linecap": "round"})
    s.add("polyline", {"class": "anim-line", "points": " ".join(f"{x_at(i):.2f},{y_r(v):.2f}" for i, v in enumerate(ANNUAL_BIRTHS_WAN)), "fill": "none", "stroke": COL["coral"], "stroke-width": 3.7, "stroke-linecap": "round"})
    s.add("circle", {"cx": x_at(25), "cy": y_r(792), "r": 11, "fill": "rgba(230,82,59,0.20)"})

    s.txt(x_at(0) + 6, y_l(PER_CAPITA_GDP[0]) - 8, "7,942元", size=11.5, weight=700, fill=COL["cobaltD"])
    s.txt(x_at(25) - 4, y_l(PER_CAPITA_GDP[25]) - 10, "99,665元", anchor="end", size=12.5, weight=800, fill=COL["cobaltD"])
    s.txt(x_at(0) + 6, y_r(ANNUAL_BIRTHS_WAN[0]) - 10, "1771.5万", size=11.5, weight=700, fill=COL["coralD"])

    for idx, lbl, dy in [(16, "全面二孩 1786万", -12), (18, "2018分水岭", -12), (24, "龙年 954万", -11), (25, "新低 792万", 18)]:
        s.txt(x_at(idx), y_r(ANNUAL_BIRTHS_WAN[idx]) + dy, lbl, anchor="end" if idx == 25 else "middle", size=12, weight=700, fill=COL["coralD"])

    for i, yr in enumerate(MACRO_YEARS):
        diff = "基准年" if i == 0 else f"{'+' if ANNUAL_BIRTHS_WAN[i] >= ANNUAL_BIRTHS_WAN[i - 1] else ''}{ANNUAL_BIRTHS_WAN[i] - ANNUAL_BIRTHS_WAN[i - 1]:.1f}万"
        tp = f"<b>{yr}年</b><br>人均GDP：{PER_CAPITA_GDP[i]:,} 元<br>出生人口：{ANNUAL_BIRTHS_WAN[i]} 万人（{diff}）"
        g1 = s.add("g", {"class": "tgt", "data-tip": tp})
        g1.add("circle", {"cx": x_at(i), "cy": y_l(PER_CAPITA_GDP[i]), "r": 4.8 if i in (0, 25) else 2.8, "fill": COL["cobalt"], "stroke": "#fff", "stroke-width": 1.1})
        g2 = s.add("g", {"class": "tgt", "data-tip": tp})
        g2.add("circle", {"cx": x_at(i), "cy": y_r(ANNUAL_BIRTHS_WAN[i]), "r": 5 if i in (0, 16, 18, 24, 25) else 3, "fill": COL["coral"], "stroke": "#fff", "stroke-width": 1.2})
        if yr % 5 == 0 or yr in (2016, 2024):
            s.txt(x_at(i), pad["t"] + ih + 20, yr, anchor="middle", size=11.5)

    s.add("line", {"x1": pad["l"], "y1": h - 9, "x2": pad["l"] + 24, "y2": h - 9, "stroke": COL["cobalt"], "stroke-width": 3})
    s.txt(pad["l"] + 30, h - 5, "人均 GDP", size=11.5)
    s.add("line", {"x1": pad["l"] + 116, "y1": h - 9, "x2": pad["l"] + 140, "y2": h - 9, "stroke": COL["coral"], "stroke-width": 3})
    s.txt(pad["l"] + 146, h - 5, "全年出生人口", size=11.5)
    return s.to_xml()


def render_c2() -> str:
    """图2｜2015—2025 年少儿与老年人口占比的历史性交叉。"""
    w, h = 680, 330
    pad = {"l": 46, "r": 114, "t": 32, "b": 36}
    iw, ih = w - pad["l"] - pad["r"], h - pad["t"] - pad["b"]
    s = SVGCanvas(w, h)

    x_at = lambda i: pad["l"] + (i / 10.0) * iw
    y_at = lambda v: pad["t"] + ih - ((v - 9.5) / 9.5) * ih

    for v in (10, 12, 14, 16, 18):
        s.add("line", {"x1": pad["l"], "y1": y_at(v), "x2": pad["l"] + iw, "y2": y_at(v), "stroke": COL["grid"]})
        s.txt(pad["l"] - 8, y_at(v) + 4, f"{v}%", anchor="end", size=12, fill=COL["muted"])

    s.add("line", {"x1": x_at(5), "y1": pad["t"], "x2": x_at(5), "y2": pad["t"] + ih, "stroke": "rgba(23,27,36,0.16)", "stroke-dasharray": "4 3"})
    s.txt(x_at(5), pad["t"] - 9, "2020 七普修正", anchor="middle", size=11.5, fill=COL["muted"])

    band = (
        f"M {x_at(0):.2f},{y_at(KID_SHARE_PCT[0]):.2f} "
        + " ".join(f"L {x_at(i):.2f},{y_at(v):.2f}" for i, v in enumerate(KID_SHARE_PCT))
        + " "
        + " ".join(f"L {x_at(10 - i):.2f},{y_at(v):.2f}" for i, v in enumerate(reversed(OLD_SHARE_PCT)))
        + " Z"
    )
    s.add("path", {"d": band, "fill": "url(#gCobaltArea)", "opacity": 0.65})
    s.add("polyline", {"class": "anim-line", "points": " ".join(f"{x_at(i):.2f},{y_at(v):.2f}" for i, v in enumerate(KID_SHARE_PCT)), "fill": "none", "stroke": COL["cobalt"], "stroke-width": 3.8, "stroke-linecap": "round"})
    s.add("polyline", {"class": "anim-line", "points": " ".join(f"{x_at(i):.2f},{y_at(v):.2f}" for i, v in enumerate(OLD_SHARE_PCT)), "fill": "none", "stroke": COL["coral"], "stroke-width": 3.8, "stroke-linecap": "round"})
    s.add("circle", {"cx": x_at(9.45), "cy": y_at(15.58), "r": 19, "fill": "rgba(230,82,59,0.12)"})
    s.add("circle", {"cx": x_at(9.45), "cy": y_at(15.58), "r": 10, "fill": "rgba(230,82,59,0.22)"})

    s.txt(x_at(10) + 12, y_at(15.9) + 3, "65岁+ 15.9%", size=13.5, weight=800, fill=COL["coralD"])
    s.txt(x_at(10) + 12, y_at(15.1) + 7, "0—14岁 15.1%", size=13.5, weight=800, fill=COL["cobaltD"])
    s.txt(x_at(9.1), y_at(17.75), "★ 2025年首次交叉", anchor="middle", size=13, weight=800, fill=COL["coralD"])

    for i, yr in enumerate(AGING_YEARS):
        tp = f"<b>{yr}年</b><br>0—14岁占比：{KID_SHARE_PCT[i]}%<br>65岁及以上占比：{OLD_SHARE_PCT[i]}%"
        g1 = s.add("g", {"class": "tgt", "data-tip": tp})
        g1.add("circle", {"cx": x_at(i), "cy": y_at(KID_SHARE_PCT[i]), "r": 4.5, "fill": COL["cobalt"]})
        g2 = s.add("g", {"class": "tgt", "data-tip": tp})
        g2.add("circle", {"cx": x_at(i), "cy": y_at(OLD_SHARE_PCT[i]), "r": 4.5, "fill": COL["coral"]})
        if i % 2 == 0 or i == 10:
            s.txt(x_at(i), pad["t"] + ih + 22, yr, anchor="middle", size=12)

    return s.to_xml()


def render_c4() -> str:
    """图4｜2015—2025 年总和生育率与 2.1 世代更替水平对照。"""
    w, h = 660, 320
    pad = {"l": 44, "r": 26, "t": 34, "b": 36}
    iw, ih = w - pad["l"] - pad["r"], h - pad["t"] - pad["b"]
    s = SVGCanvas(w, h)

    x_at = lambda i: pad["l"] + (i / 10.0) * iw
    y_at = lambda v: pad["t"] + ih - ((v - 0.8) / 1.45) * ih

    for v in (1.0, 1.5, 2.0):
        s.add("line", {"x1": pad["l"], "y1": y_at(v), "x2": pad["l"] + iw, "y2": y_at(v), "stroke": COL["grid"]})
        s.txt(pad["l"] - 8, y_at(v) + 4, f"{v:.1f}", anchor="end", size=12, fill=COL["muted"])

    y_rep = y_at(2.1)
    s.add("line", {"x1": pad["l"], "y1": y_rep, "x2": pad["l"] + iw, "y2": y_rep, "stroke": COL["cobalt"], "stroke-width": 2.4, "stroke-dasharray": "6 4"})
    s.txt(pad["l"] + iw, y_rep - 9, "国际世代更替水平 2.1", anchor="end", size=13.5, weight=700, fill=COL["cobaltD"])

    hang_path = f"M {x_at(0):.2f},{y_rep:.2f} " + " ".join(f"L {x_at(i):.2f},{y_at(v):.2f}" for i, v in enumerate(TFR_VALUES)) + f" L {x_at(10):.2f},{y_rep:.2f} Z"
    s.add("path", {"d": hang_path, "fill": "url(#gCoralHang)"})
    s.add("polyline", {"class": "anim-line", "points": " ".join(f"{x_at(i):.2f},{y_at(v):.2f}" for i, v in enumerate(TFR_VALUES)), "fill": "none", "stroke": COL["coral"], "stroke-width": 3.7, "stroke-linecap": "round"})
    s.add("circle", {"cx": x_at(10), "cy": y_at(1.03), "r": 13, "fill": "rgba(230,82,59,0.18)"})

    for i, yr in enumerate(TFR_YEARS):
        v = TFR_VALUES[i]
        tp = f"<b>{yr}年</b><br>总和生育率：{v}<br>占 2.1 更替水平：{v / 2.1 * 100:.1f}%"
        g = s.add("g", {"class": "tgt", "data-tip": tp})
        g.add("circle", {"cx": x_at(i), "cy": y_at(v), "r": 5.6 if i in (2, 5, 10) else 4.2, "fill": COL["coral"]})
        s.txt(x_at(i), y_at(v) - 11, f"{v:.2f}", anchor="middle", size=12, weight=800 if i in (2, 5, 10) else 400, fill=COL["coralD"])
        if i % 2 == 0 or i == 10:
            s.txt(x_at(i), pad["t"] + ih + 22, yr, anchor="middle", size=12)

    return s.to_xml()


def render_c5() -> str:
    """图5｜2016—2024 年 ≥35 岁高龄产妇占比跃升斜率图。"""
    w, h = 680, 300
    pad = {"l": 128, "r": 146, "t": 40, "b": 40}
    iw, ih = w - pad["l"] - pad["r"], h - pad["t"] - pad["b"]
    s = SVGCanvas(w, h)

    xs = [pad["l"], pad["l"] + iw * 0.5, pad["l"] + iw]
    y_at = lambda v: pad["t"] + ih - ((v - 9.5) / 9.5) * ih

    for idx, x in enumerate(xs):
        s.add("line", {"x1": x, "y1": pad["t"], "x2": x, "y2": pad["t"] + ih, "stroke": "rgba(23,27,36,0.15)", "stroke-width": 1.6})
        s.txt(x, pad["t"] - 13, OLDER_MOTHER_MILESTONES[idx]["y"], anchor="middle", size=14.5, weight=800, fill=COL["ink"])

    area = f"M {xs[0]},{pad['t'] + ih} L {xs[0]},{y_at(11.40):.2f} L {xs[1]},{y_at(12.30):.2f} L {xs[2]},{y_at(17.26):.2f} L {xs[2]},{pad['t'] + ih} Z"
    s.add("path", {"d": area, "fill": "url(#gCoralArea)"})
    s.add("line", {"class": "anim-line", "x1": xs[0], "y1": y_at(11.40), "x2": xs[1], "y2": y_at(12.30), "stroke": COL["saffronD"], "stroke-width": 4.6, "stroke-linecap": "round"})
    s.add("line", {"class": "anim-line", "x1": xs[1], "y1": y_at(12.30), "x2": xs[2], "y2": y_at(17.26), "stroke": COL["coral"], "stroke-width": 5.2, "stroke-linecap": "round"})
    s.add("circle", {"cx": xs[2], "cy": y_at(17.26), "r": 16, "fill": "rgba(230,82,59,0.18)"})

    s.txt((xs[0] + xs[1]) / 2, (y_at(11.40) + y_at(12.30)) / 2 - 14, "+0.90 pct 缓升", anchor="middle", size=12.5, weight=700, fill=COL["saffronD"])
    s.txt((xs[1] + xs[2]) / 2 - 4, (y_at(12.30) + y_at(17.26)) / 2 - 16, "+4.96 pct 加速跃升", anchor="middle", size=13, weight=800, fill=COL["coralD"])

    for i, m in enumerate(OLDER_MOTHER_MILESTONES):
        col = COL["coral"] if i == 2 else COL["saffronD"]
        g = s.add("g", {"class": "tgt", "data-tip": f"<b>{m['y']}</b><br>≥35岁高龄产妇占比：<b>{m['v']:.2f}%</b><br>{m['note']}"})
        g.add("circle", {"cx": xs[i], "cy": y_at(m["v"]), "r": 8.5, "fill": "#fff", "stroke": col, "stroke-width": 3.6})
        if i == 0:
            s.txt(xs[0] - 16, y_at(m["v"]) + 5, "11.40%", anchor="end", size=18, weight=800, fill=COL["saffronD"])
            s.txt(xs[0] - 16, y_at(m["v"]) + 24, "≥35岁产妇占比", anchor="end", size=12, fill=COL["muted"])
        elif i == 1:
            s.txt(xs[1], y_at(m["v"]) + 27, "12.30%", anchor="middle", size=15, weight=700, fill=COL["ink2"])
        else:
            s.txt(xs[2] + 16, y_at(m["v"]) + 5, "17.26%", size=20, weight=800, fill=COL["coralD"])
            s.txt(xs[2] + 16, y_at(m["v"]) + 25, "累计 +5.86 pct", size=12.5, weight=700, fill=COL["coralD"])

    s.txt(w / 2, h - 8, "其余监测年：2017年 13.57%、2018年 12.49%、2019年 12.12%、2021年 13.09%、2023年 16.30%", anchor="middle", size=11.5, fill=COL["muted"])
    return s.to_xml()


def render_c6() -> str:
    """图6｜一个孩子 = 13.4 年收入（18 年养育期年格矩阵）。"""
    groups = compute_income_ratios()
    w, h = 1020, 250
    s = SVGCanvas(w, h)
    defs = s.add("defs")
    cols, rows_n, cell, gap = 6, 3, 37, 8

    for gi, gr in enumerate(groups):
        ox, oy = 64 + gi * 322, 66
        gw = cols * (cell + gap) - gap
        col_d = COL[gr["colD_key"]]
        tip = f"<b>{gr['name']}</b><br>累计养育成本：{gr['cost_str']}<br>人均可支配收入：{gr['inc_str']}<br>折合 <b>{gr['yrs']} 年</b>全部收入（共 18 年养育期）"
        g = s.add("g", {"class": "tgt", "data-tip": tip})
        g.txt(ox + gw / 2, 24, gr["name"], anchor="middle", size=15.5, weight=800, fill=COL["ink"])
        g.txt(ox + gw / 2, 49, f"{gr['yrs']:.1f} 年 / 18 年", anchor="middle", size=16.5, weight=800, fill=col_d)

        full = math.floor(gr["yrs"])
        frac = gr["yrs"] - full
        for k in range(18):
            r, c = divmod(k, cols)
            x, y = ox + c * (cell + gap), oy + r * (cell + gap)
            g.add("rect", {"x": x, "y": y, "width": cell, "height": cell, "rx": 9, "fill": "rgba(23,27,36,0.055)"})
            if k < full:
                g.add("rect", {"x": x, "y": y, "width": cell, "height": cell, "rx": 9, "fill": gr["col"], "filter": "url(#vizDrop)"})
                g.txt(x + cell / 2, y + cell / 2 + 4, k + 1, anchor="middle", size=11.5, weight=700, fill="#fff")
            elif k == full and frac > 0.02:
                cid = f"clip-w-{gi}-{k}"
                cp = defs.add("clipPath", {"id": cid})
                cp.add("rect", {"x": x, "y": y, "width": cell * frac, "height": cell, "rx": 9})
                g.add("rect", {"x": x, "y": y, "width": cell, "height": cell, "rx": 9, "fill": gr["col"], "clip-path": f"url(#{cid})"})
                g.txt(x + cell / 2, y + cell / 2 + 4, k + 1, anchor="middle", size=11, fill=COL["ink2"])
            else:
                g.txt(x + cell / 2, y + cell / 2 + 4, k + 1, anchor="middle", size=11, fill=COL["muted"])

        g.txt(ox + gw / 2, oy + rows_n * (cell + gap) + 22, f"{gr['cost_str']} ÷ {gr['inc_str']}", anchor="middle", size=12, fill=COL["muted"])

    return s.to_xml()


def render_c7() -> str:
    """图7｜分年龄段月均成本堆叠面积图 + 文教支出占比复合图（支持图例悬停高亮）。"""
    totals, edu_pct = compute_age_bill_metrics()
    w, h = 1040, 340
    pad = {"l": 54, "r": 54, "t": 36, "b": 56}
    iw, ih = w - pad["l"] - pad["r"], h - pad["t"] - pad["b"]
    s = SVGCanvas(w, h, attrs={"id": "svg-c7"})

    x_at = lambda i: pad["l"] + (i / (len(AGE_BILL_STAGES) - 1)) * iw
    y_l = lambda v: pad["t"] + ih - (v / 3600.0) * ih
    y_r = lambda v: pad["t"] + ih - (v / 40.0) * ih

    for v in (0, 1000, 2000, 3000):
        s.add("line", {"x1": pad["l"], "y1": y_l(v), "x2": pad["l"] + iw, "y2": y_l(v), "stroke": COL["grid"]})
        s.txt(pad["l"] - 8, y_l(v) + 4, v, anchor="end", size=11.5, fill=COL["muted"])

    for v in (0, 10, 20, 30, 40):
        s.txt(pad["l"] + iw + 8, y_r(v) + 4, f"{v}%", size=11.5, fill=COL["coralD"])

    s.txt(pad["l"], pad["t"] - 14, "月均分摊支出（元/月）", size=12.5, weight=700, fill=COL["ink2"])
    s.txt(pad["l"] + iw, pad["t"] - 14, "文教支出占比（%）", anchor="end", size=12.5, weight=700, fill=COL["coralD"])

    prev = [0.0] * len(AGE_BILL_STAGES)
    for ci, cat in enumerate(AGE_BILL_CATS):
        col = COL[cat["col_key"]] if "col_key" in cat else cat["col_hex"]
        nxt = [p + cat["v"][i] for i, p in enumerate(prev)]
        top_pts = [(x_at(i), y_l(v)) for i, v in enumerate(nxt)]
        bot_pts = list(reversed([(x_at(i), y_l(v)) for i, v in enumerate(prev)]))
        d = smooth_path(top_pts) + f" L {bot_pts[0][0]:.2f},{bot_pts[0][1]:.2f}"
        for i in range(len(bot_pts) - 1):
            mx = (bot_pts[i][0] + bot_pts[i + 1][0]) / 2.0
            d += f" C {mx:.2f},{bot_pts[i][1]:.2f} {mx:.2f},{bot_pts[i + 1][1]:.2f} {bot_pts[i + 1][0]:.2f},{bot_pts[i + 1][1]:.2f}"
        d += " Z"
        sg = s.add("g", {
            "class": "series-grp tgt",
            "data-series": f"cat-{ci}",
            "data-tip": f"<b>{cat['k']}</b><br>0岁：{cat['v'][1]} 元/月<br>15—17岁：{cat['v'][7]} 元/月",
        })
        sg.add("path", {"d": d, "fill": col, "opacity": 0.88, "stroke": "#FBF8F3", "stroke-width": 1.4})
        prev = nxt

    s.txt(x_at(1), y_l(totals[1]) - 10, "0岁峰值 3177元/月", anchor="middle", size=12.5, weight=800, fill=COL["ink"])

    e_pts = [(x_at(i), y_r(v)) for i, v in enumerate(edu_pct)]
    edu_grp = s.add("g", {"class": "series-grp", "data-series": "edu-line"})
    edu_grp.add("path", {"class": "anim-line", "d": smooth_path(e_pts), "fill": "none", "stroke": COL["ink"], "stroke-width": 2.8, "stroke-dasharray": "6 4"})

    for i, stage in enumerate(AGE_BILL_STAGES):
        s.txt(x_at(i), pad["t"] + ih + 22, stage, anchor="middle", size=12)
        g = edu_grp.add("g", {"class": "tgt", "data-tip": f"<b>{stage}</b><br>月均总计：{totals[i]} 元/月<br>文教支出：{AGE_BILL_CATS[0]['v'][i]} 元（占 <b>{edu_pct[i]}%</b>）"})
        g.add("circle", {"cx": e_pts[i][0], "cy": e_pts[i][1], "r": 4.5, "fill": "#fff", "stroke": COL["ink"], "stroke-width": 2.3})
        if i in (1, 4, 5, 7):
            edu_grp.txt(e_pts[i][0], e_pts[i][1] - 10, f"{edu_pct[i]}%", anchor="middle", size=12, weight=800, fill=COL["ink"])

    lx = float(pad["l"])
    for ci, cat in enumerate(AGE_BILL_CATS):
        col = COL[cat["col_key"]] if "col_key" in cat else cat["col_hex"]
        item_w = len(cat["k"]) * 12.5 + 30
        lg = s.add("g", {"class": "leg-item", "data-series": f"cat-{ci}"})
        lg.add("rect", {"class": "leg-bg", "x": lx - 6, "y": h - 23, "width": item_w, "height": 22, "rx": 11})
        lg.add("rect", {"x": lx, "y": h - 18, "width": 12, "height": 12, "rx": 3, "fill": col})
        lg.txt(lx + 17, h - 8, cat["k"], size=12)
        lx += item_w + 8

    edu_leg = s.add("g", {"class": "leg-item", "data-series": "edu-line"})
    edu_leg.add("rect", {"class": "leg-bg", "x": lx - 6, "y": h - 23, "width": 108, "height": 22, "rx": 11})
    edu_leg.add("line", {"x1": lx, "y1": h - 12, "x2": lx + 18, "y2": h - 12, "stroke": COL["ink"], "stroke-width": 2.5, "stroke-dasharray": "4 3"})
    edu_leg.txt(lx + 23, h - 8, "文教支出占比", size=12, weight=700, fill=COL["ink"])
    return s.to_xml()


def render_c8() -> str:
    """图8｜25—29 岁城镇调查失业率月度走势图。"""
    w, h = 660, 250
    pad = {"l": 44, "r": 22, "t": 28, "b": 36}
    iw, ih = w - pad["l"] - pad["r"], h - pad["t"] - pad["b"]
    s = SVGCanvas(w, h)

    x_at = lambda i: pad["l"] + (i / 24.0) * iw
    y_at = lambda val: pad["t"] + ih - ((val - 3.5) / 4.4) * ih

    for val in (4, 5, 6, 7, 8):
        s.add("line", {"x1": pad["l"], "y1": y_at(val), "x2": pad["l"] + iw, "y2": y_at(val), "stroke": COL["grid"]})
        s.txt(pad["l"] - 7, y_at(val) + 4, f"{val}%", anchor="end", size=11.5, fill=COL["muted"])

    s.add("rect", {"x": pad["l"], "y": y_at(4.0), "width": iw, "height": max(8.0, y_at(3.9) - y_at(4.0) + 4), "rx": 4, "fill": "rgba(42,98,181,0.20)"})
    s.txt(pad["l"] + iw - 4, y_at(4.22), "30—59 岁稳定区间 3.9%—4.0%", anchor="end", size=12.5, weight=700, fill=COL["cobaltD"])

    area = f"M {x_at(0):.2f},{y_at(4.0):.2f} " + " ".join(f"L {x_at(i):.2f},{y_at(val):.2f}" for i, val in enumerate(UNEMP_25_29)) + f" L {x_at(24):.2f},{y_at(4.0):.2f} Z"
    s.add("path", {"d": area, "fill": "url(#gCoralArea)"})
    s.add("polyline", {"class": "anim-line", "points": " ".join(f"{x_at(i):.2f},{y_at(val):.2f}" for i, val in enumerate(UNEMP_25_29)), "fill": "none", "stroke": COL["coral"], "stroke-width": 3.6, "stroke-linecap": "round"})
    s.add("circle", {"cx": x_at(14), "cy": y_at(7.3), "r": 12, "fill": "rgba(230,82,59,0.20)"})

    for i, val in enumerate(UNEMP_25_29):
        g = s.add("g", {"class": "tgt", "data-tip": f"<b>20{UNEMP_MONTHS[i]}</b><br>25—29 岁失业率：{val:.1f}%"})
        g.add("circle", {"cx": x_at(i), "cy": y_at(val), "r": 5.2 if i in (0, 14, 24) else 3.2, "fill": COL["coral"]})
        if i == 0:
            s.txt(x_at(i) + 4, y_at(val) - 10, "6.1%", size=12, weight=700, fill=COL["coralD"])
        elif i == 14:
            s.txt(x_at(i), y_at(val) - 12, "峰值 7.3%", anchor="middle", size=12.5, weight=800, fill=COL["coralD"])
        elif i == 24:
            s.txt(x_at(i) - 4, y_at(val) - 10, "6.9%", anchor="end", size=12, weight=700, fill=COL["coralD"])
        if i % 4 == 0:
            s.txt(x_at(i), pad["t"] + ih + 22, "20" + UNEMP_MONTHS[i], anchor="middle", size=11.5)

    return s.to_xml()


def render_c9_city(key: str) -> str:
    """图9（单城）｜未送托原因极坐标花瓣玫瑰图。"""
    d = CHILDCARE_BARRIERS[key]
    w, h, cx, cy, r_min, r_max = 640, 365, 320.0, 186.0, 28.0, 124.0
    s = SVGCanvas(w, h)

    for val in (20, 40, d["max"]):
        rr = r_min + (val / d["max"]) * (r_max - r_min)
        s.add("circle", {"cx": cx, "cy": cy, "r": rr, "fill": "none", "stroke": "rgba(23,27,36,0.08)", "stroke-dasharray": "3 3"})

    items = d["items"]
    n = len(items)
    step_a = (math.pi * 2.0) / n
    pad_a = 0.06
    for i, it in enumerate(items):
        col = COL[it["c_key"]]
        a0 = -math.pi / 2.0 + i * step_a + pad_a
        a1 = -math.pi / 2.0 + (i + 1) * step_a - pad_a
        a_mid = (a0 + a1) / 2.0
        r_out = r_min + math.sqrt(it["v"] / d["max"]) * (r_max - r_min)

        x0i, y0i = cx + r_min * math.cos(a0), cy + r_min * math.sin(a0)
        x1i, y1i = cx + r_min * math.cos(a1), cy + r_min * math.sin(a1)
        x0o, y0o = cx + r_out * math.cos(a0), cy + r_out * math.sin(a0)
        x1o, y1o = cx + r_out * math.cos(a1), cy + r_out * math.sin(a1)
        path_d = (
            f"M {x0i:.1f},{y0i:.1f} L {x0o:.1f},{y0o:.1f} "
            f"A {r_out:.1f},{r_out:.1f} 0 0 1 {x1o:.1f},{y1o:.1f} "
            f"L {x1i:.1f},{y1i:.1f} A {r_min:.1f},{r_min:.1f} 0 0 0 {x0i:.1f},{y0i:.1f} Z"
        )
        g = s.add("g", {"class": "tgt", "data-tip": f"<b>{it['l']}</b><br>{d['sub']}<br>占比：<b>{it['v']}%</b>"})
        g.add("path", {"d": path_d, "fill": col, "opacity": 0.90, "stroke": "#FBF8F3", "stroke-width": 2.6, "filter": "url(#vizDrop)"})

        r_dot, r_lbl = r_out + 8, r_max + 20
        dx, dy = math.cos(a_mid), math.sin(a_mid)
        lx1, ly1 = cx + r_dot * dx, cy + r_dot * dy
        lx2, ly2 = cx + r_lbl * dx, cy + r_lbl * dy
        side = 1 if dx >= -0.05 else -1
        lx3 = lx2 + side * 18
        s.add("polyline", {"points": f"{lx1:.1f},{ly1:.1f} {lx2:.1f},{ly2:.1f} {lx3:.1f},{ly2:.1f}", "fill": "none", "stroke": col, "stroke-width": 1.7, "opacity": 0.85})
        anchor = "start" if side > 0 else "end"
        s.txt(lx3 + side * 6, ly2 - 2, it["l"], anchor=anchor, size=13, weight=700, fill=COL["ink"])
        s.txt(lx3 + side * 6, ly2 + 16, f"{it['v']:.1f}%", anchor=anchor, size=14, weight=800, fill=COL["saffronD"] if col == COL["saffron"] else col)

    s.add("circle", {"cx": cx, "cy": cy, "r": r_min - 2, "fill": "#FBF8F3"})
    s.txt(cx, cy - 3, d["title"], anchor="middle", size=13, weight=800, fill=COL["ink"])
    s.txt(cx, cy + 12, "未送托", anchor="middle", size=10.5, fill=COL["muted"])
    return s.to_xml()


def render_c9_all() -> dict[str, str]:
    """用 Python 预渲染图9（宁波、嘉兴）全部花瓣玫瑰图。"""
    return {"nb": render_c9_city("nb"), "jx": render_c9_city("jx")}


def render_c10() -> str:
    """图10｜女性在孩子 0—4 岁累计减少 2106 小时工时复合图。"""
    w, h = 1020, 215
    pad = {"l": 54, "r": 64, "t": 30, "b": 32}
    iw, ih = w - pad["l"] - pad["r"], h - pad["t"] - pad["b"]
    s = SVGCanvas(w, h)

    y_l = lambda v: pad["t"] + ih - (v / 18.0) * ih
    y_r = lambda v: pad["t"] + ih - (v / 2400.0) * ih

    for v in (0, 5, 10, 15):
        s.add("line", {"x1": pad["l"], "y1": y_l(v), "x2": pad["l"] + iw, "y2": y_l(v), "stroke": COL["grid"]})
        s.txt(pad["l"] - 8, y_l(v) + 4, f"{v}h", anchor="end", size=11.5, fill=COL["muted"])

    for v in (0, 1200, 2400):
        s.txt(pad["l"] + iw + 8, y_r(v) + 4, f"{v}h", size=11.5, fill=COL["coralD"])

    s.txt(pad["l"], pad["t"] - 11, "每周减少有报酬工时（小时）", size=12, weight=700, fill=COL["cobaltD"])
    s.txt(pad["l"] + iw, pad["t"] - 11, "四年累计减少工时（小时）", anchor="end", size=12, weight=700, fill=COL["coralD"])

    step, bw = iw / 5.0, 64
    pts = []
    for i, a in enumerate(WORK_HOURS_AGES):
        cx = pad["l"] + step * (i + 0.5)
        wk, cum = WORK_HOURS_WEEKLY_LOSS[i], WORK_HOURS_CUM_LOSS[i]
        g = s.add("g", {"class": "tgt", "data-tip": f"<b>孩子 {a}</b><br>每周减少：{wk} 小时<br>累计减少：{cum} 小时"})
        g.add("rect", {"x": cx - bw / 2, "y": y_l(wk), "width": bw, "height": y_l(0) - y_l(wk), "rx": 9, "fill": "url(#gCobaltSoftV)", "opacity": 0.82, "filter": "url(#vizDrop)"})
        s.txt(cx, y_l(wk) - 6, f"{wk:g}h/周", anchor="middle", size=11.5, weight=700, fill=COL["cobaltD"])
        s.txt(cx, pad["t"] + ih + 20, f"孩子 {a}", anchor="middle", size=12.5, weight=700)
        pts.append((cx, y_r(cum)))

    s.add("polyline", {"class": "anim-line", "points": " ".join(f"{px:.2f},{py:.2f}" for px, py in pts), "fill": "none", "stroke": COL["coral"], "stroke-width": 3.6, "stroke-linecap": "round"})
    s.add("circle", {"cx": pts[4][0], "cy": pts[4][1], "r": 13, "fill": "rgba(230,82,59,0.20)"})
    for i, (px, py) in enumerate(pts):
        s.add("circle", {"cx": px, "cy": py, "r": 6 if i == 4 else 4.4, "fill": COL["coral"]})
        s.txt(px, py - 9, f"{WORK_HOURS_CUM_LOSS[i]}h", anchor="middle", size=12.5, weight=800, fill=COL["coralD"])

    return s.to_xml()


def render_c11() -> str:
    """图11｜年轻人最想要的支持排序水平条形图。"""
    w, h = 640, 330
    pad = {"l": 120, "r": 66, "t": 12, "b": 12}
    iw = w - pad["l"] - pad["r"]
    s = SVGCanvas(w, h)

    for i, (label, val) in enumerate(POLICY_PREFERENCES):
        y = pad["t"] + i * 34
        bw = (val / 90.0) * iw
        is_sub = i == 3
        col = "url(#gCoralH)" if is_sub else ("url(#gCobaltH)" if i < 3 else "url(#gSlateH)")
        s.txt(pad["l"] - 12, y + 17, label, anchor="end", size=13.5, weight=700 if (is_sub or i < 3) else 400, fill=COL["coralD"] if is_sub else COL["ink"])
        s.add("rect", {"x": pad["l"], "y": y + 2, "width": iw, "height": 22, "rx": 11, "fill": "rgba(23,27,36,0.045)"})
        g = s.add("g", {"class": "tgt", "data-tip": f"<b>第 {i + 1} 名 · {label}</b><br>选择比例：{val}%"})
        g.add("rect", {"x": pad["l"], "y": y + 2, "width": bw, "height": 22, "rx": 11, "fill": col, "filter": "url(#vizDrop)" if (is_sub or i < 3) else "none"})
        s.txt(pad["l"] + bw + 9, y + 17.5, f"{val:.1f}%", size=13.5, weight=800, fill=COL["coralD"] if is_sub else (COL["cobaltD"] if i < 3 else COL["muted"]))

    return s.to_xml()


def render_c12_mode(mode: str) -> str:
    """图12（单视角）｜使用 Python 8 瓣云朵掩码与螺旋碰撞算法生成的零重叠词云 SVG。"""
    items = WC_DATA[mode]
    w, h, results = layout_cloud_words(items)
    s = SVGCanvas(w, h)
    defs = s.add("defs")

    grad_id = f"wcCloudFill-{mode}"
    glow_id = f"wcCloudGlow-{mode}"
    hero_id = f"wcHeroShadow-{mode}"

    cf = defs.add("linearGradient", {"id": grad_id, "x1": "0%", "y1": "0%", "x2": "0%", "y2": "100%"})
    cf.add("stop", {"offset": "0%", "stop-color": "#FFFFFF", "stop-opacity": "0.84"})
    cf.add("stop", {"offset": "58%", "stop-color": "#FFFBF0" if mode == "subsidy" else "#F8FBFF", "stop-opacity": "0.68"})
    cf.add("stop", {"offset": "100%", "stop-color": "#EDF4FE" if mode == "nobaby" else "#FDF2EC", "stop-opacity": "0.52"})

    cg = defs.add("filter", {"id": glow_id, "x": "-10%", "y": "-12%", "width": "120%", "height": "128%"})
    cg.add("feDropShadow", {"dx": "0", "dy": "14", "stdDeviation": "18", "flood-color": "#2A62B5", "flood-opacity": "0.09"})

    hs = defs.add("filter", {"id": hero_id, "x": "-12%", "y": "-14%", "width": "124%", "height": "132%"})
    hs.add("feDropShadow", {"dx": "0", "dy": "3", "stdDeviation": "3.2", "flood-color": "#1E2C48", "flood-opacity": "0.13"})

    s.add("path", {"d": CLOUD_SILHOUETTE_PATH, "fill": f"url(#{grad_id})", "filter": f"url(#{glow_id})"})
    s.add("path", {
        "d": CLOUD_SILHOUETTE_PATH,
        "fill": "none",
        "stroke": "rgba(214,140,14,0.22)" if mode == "subsidy" else "rgba(42,98,181,0.18)",
        "stroke-width": "1.8",
        "stroke-dasharray": "7 6",
        "stroke-linecap": "round",
    })

    # 装饰漂浮小云朵与星芒
    s.add("path", {"d": "M 122,128 C 102,128 92,112 104,100 C 110,84 134,82 146,92 C 160,82 184,88 188,104 C 202,106 206,128 188,128 Z", "fill": "rgba(255,255,255,0.72)", "stroke": "rgba(42,98,181,0.14)", "stroke-width": "1.2", "stroke-dasharray": "4 4"})
    s.add("path", {"d": "M 968,116 C 952,116 944,104 954,94 C 960,80 980,78 990,88 C 1002,80 1020,86 1024,98 C 1034,100 1038,116 1024,116 Z", "fill": "rgba(255,255,255,0.72)", "stroke": "rgba(230,82,59,0.15)", "stroke-width": "1.2", "stroke-dasharray": "4 4"})
    s.add("path", {"d": "M 254,58 L 258,68 L 268,72 L 258,76 L 254,86 L 250,76 L 240,72 L 250,68 Z", "fill": "#EEA51F", "opacity": "0.68"})
    s.add("path", {"d": "M 888,52 L 891,60 L 899,63 L 891,66 L 888,74 L 885,66 L 877,63 L 885,60 Z", "fill": "#2A62B5", "opacity": "0.52"})
    s.add("circle", {"cx": "218", "cy": "94", "r": "4", "fill": "#E6523B", "opacity": "0.45"})
    s.add("circle", {"cx": "922", "cy": "86", "r": "3.8", "fill": "#1B987B", "opacity": "0.45"})

    mode_label = "全部 4146 条评论" if mode == "all" else ("“为什么不生小孩” 2707 条" if mode == "nobaby" else "“育儿补贴” 1439 条")

    for d in results:
        dm = WC_DIMS[d["dim"]]
        word = d["word"]
        is_hero = d["idx"] < 14
        is_mid = 14 <= d["idx"] < 34
        font_fam = (
            '"Source Han Serif SC Heavy","Noto Serif SC Black","Noto Serif SC","STZhongsong","Songti SC",serif'
            if is_hero
            else ('"Noto Serif SC SemiBold","Noto Serif SC","STZhongsong","Songti SC",serif'
                  if is_mid
                  else '"Alibaba PuHuiTi M","Noto Sans SC Medium","PingFang SC","Microsoft YaHei",sans-serif')
        )
        weight = 900 if is_hero else (700 if is_mid else 600)
        syn = f'<br><span style="color:#B9C4D8">归并词：{WC_SYNONYMS[word]}</span>' if word in WC_SYNONYMS else ""
        quote_html = f'<br><span style="display:block;margin-top:5px;padding-top:5px;border-top:1px dashed rgba(255,255,255,0.2);color:#FFE8BF">{WC_QUOTES[word]}</span>' if word in WC_QUOTES else ""
        tip_html = f'<b style="font-size:13.5px">{word}</b> <span style="display:inline-block;padding:0 6px;border-radius:999px;background:{dm["col"]};font-size:10.5px;margin-left:4px">{dm["short"]}</span><br>出现 <b>{d["freq"]} 条</b>评论（占{mode_label}的 <b>{d["pct"]}</b>）{syn}{quote_html}'

        voice_tag = f"{word} · 社区原声" if word in WC_QUOTES else f"{word} · {dm['short']}"
        voice_txt = WC_QUOTES[word] if word in WC_QUOTES else f"在{mode_label}中共被提及 {d['freq']} 次，占比 {d['pct']}{('，归并表达含：' + WC_SYNONYMS[word]) if word in WC_SYNONYMS else ''}。"

        g = s.add("g", {
            "class": "tgt wc-word",
            "data-dim": d["dim"],
            "data-tip": tip_html,
            "data-vtag": voice_tag,
            "data-vcol": dm["col"],
            "data-vtxt": voice_txt,
        })
        t_attrs: dict[str, Any] = {
            "paint-order": "stroke",
            "stroke": "rgba(255,254,251,0.92)",
            "stroke-width": "4.8" if d["fs"] > 34 else ("3.4" if d["fs"] > 22 else "2.4"),
            "stroke-linejoin": "round",
        }
        if len(word) <= 2 and d["idx"] < 16:
            t_attrs["letter-spacing"] = "0.05em"
        if d["idx"] < 6:
            t_attrs["filter"] = f"url(#{hero_id})"
        g.txt(d["x"], round(d["y"] + d["fs"] * 0.35, 1), word, anchor="middle", size=d["fs"], weight=weight, fill=dm["col"], font_family=font_fam, attrs=t_attrs)

    return s.to_xml()


def render_c12_all() -> dict[str, str]:
    """用 Python 预渲染图12（全部、为什么不生小孩、育儿补贴）三套云朵词云。"""
    return {m: render_c12_mode(m) for m in ("all", "nobaby", "subsidy")}


def render_c13_map() -> str:
    """图13｜31 省 3600 元养育成本覆盖率真实中国国家地图（Albers 投影 + 南海诸岛附图）。"""
    prov31 = compute_prov31_coverage()
    by_name = {p[0]: {"cost": p[1], "cov": p[2]} for p in prov31[1:]}
    map_data = load_china_map_data()
    s = SVGCanvas(774, 612, viewbox="74 10 774 612")

    def map_color(name: str) -> str:
        d = by_name.get(name)
        if not d:
            return "#E6E3DC"
        if d["cov"] < 9.0:
            return "#E6523B"
        if d["cov"] < 12.5:
            return "#F59B82"
        if d["cov"] < 15.0:
            return "#F5CE6B"
        return "#2A62B5"

    label_shift = {
        "北京": (4, -16), "天津": (18, 3), "河北": (8, 16), "山西": (-7, 2), "上海": (24, 2), "江苏": (14, -4),
        "浙江": (14, 6), "广东": (4, 12), "甘肃": (8, 10), "内蒙古": (0, 22), "陕西": (0, 10),
        "香港": (18, 12), "澳门": (-12, 18), "海南": (0, 8), "宁夏": (0, 4), "台湾": (16, 4),
    }
    show_label = {
        "新疆", "西藏", "青海", "甘肃", "内蒙古", "黑龙江", "吉林", "辽宁", "北京", "上海", "江苏",
        "浙江", "广东", "广西", "云南", "四川", "贵州", "湖南", "湖北", "河南", "山东", "陕西",
        "山西", "河北", "安徽", "江西", "福建", "重庆", "海南", "宁夏", "台湾",
    }
    show_pct = {"上海", "北京", "浙江", "广东", "西藏", "甘肃", "贵州", "四川", "河南", "黑龙江", "新疆"}

    map_layer = s.add("g", {"filter": "url(#mapFloat)"})
    for p in map_data["provs"]:
        name = p["name"]
        d = by_name.get(name)
        tip_str = (
            f"<b>{name}</b><br>每孩月均分摊成本：{d['cost']:.2f} 元<br>300 元/月覆盖率：<b>{d['cov']:.2f}%</b>"
            if d
            else f"<b>{name}</b><br>暂缺同口径统计数据"
        )
        g = map_layer.add("g", {"class": "tgt", "data-tip": tip_str})
        g.add("path", {"d": p["d"], "fill": map_color(name), "stroke": "#FBF8F3", "stroke-width": 1.2, "stroke-linejoin": "round"})

    for p in map_data["provs"]:
        name = p["name"]
        if name not in show_label:
            continue
        d = by_name.get(name)
        dx, dy = label_shift.get(name, (0, 0))
        lx, ly = p["cx"] + dx, p["cy"] + dy
        dark_bg = bool(d and (d["cov"] < 9.0 or d["cov"] >= 15.0) and name not in ("北京", "上海", "天津", "台湾", "江苏", "浙江"))
        col = "#FFFFFF" if dark_bg else "#171B24"
        halo = (
            {"paint-order": "stroke", "stroke": "rgba(23,27,36,0.28)", "stroke-width": "2.4", "stroke-linejoin": "round"}
            if dark_bg
            else {"paint-order": "stroke", "stroke": "rgba(251,248,243,0.92)", "stroke-width": "3.2", "stroke-linejoin": "round"}
        )
        s.txt(lx, ly, name, anchor="middle", size=11, weight=700, fill=col, attrs=halo)
        if d and name in show_pct:
            s.txt(lx, ly + 12, f"{d['cov']:.1f}%", anchor="middle", size=10, weight=800, fill="#F5F7FA" if dark_bg else COL["coralD"], attrs=halo)

    defs = s.add("defs")
    cp = defs.add("clipPath", {"id": "scsClip"})
    cp.add("rect", {"x": 720, "y": 426, "width": 114, "height": 146, "rx": 6})
    s.add("rect", {"x": 720, "y": 426, "width": 114, "height": 146, "rx": 6, "fill": "rgba(230,240,252,0.72)", "stroke": "rgba(42,98,181,0.35)", "stroke-width": 1.1})
    scs_g = s.add("g", {"clip-path": "url(#scsClip)"})
    for d_str in map_data["scsLand"]:
        scs_g.add("path", {"d": d_str, "fill": "#E2DDD4", "stroke": "#FBF8F3", "stroke-width": 0.7})
    for d_str in map_data["scsDash"]:
        scs_g.add("path", {"d": d_str, "fill": "none", "stroke": "#2A62B5", "stroke-width": 1.4, "stroke-linecap": "round"})
    s.txt(777, 564, "南海诸岛", anchor="middle", size=10, fill=COL["cobaltD"], weight=700)

    legs = [
        ("< 9% 高成本低覆盖", "#E6523B"),
        ("9%—12.5%", "#F59B82"),
        ("12.5%—15%", "#F5CE6B"),
        ("≥ 15% 高覆盖", "#2A62B5"),
        ("暂缺", "#E6E3DC"),
    ]
    lx = 166.0
    for lbl, c in legs:
        s.add("rect", {"x": lx, "y": 598, "width": 14, "height": 14, "rx": 3.5, "fill": c})
        s.txt(lx + 19, 610, lbl, size=12.6, weight=600, fill=COL["ink2"])
        lx += len(lbl) * 10.8 + 38

    return s.to_xml()


def render_c14_slope() -> str:
    """图14｜各地育儿补贴的孩次梯度对比斜率图（平方根刻度）。"""
    w, h = 680, 345
    pad = {"l": 102, "r": 142, "t": 36, "b": 34}
    iw, ih = w - pad["l"] - pad["r"], h - pad["t"] - pad["b"]
    s = SVGCanvas(w, h)

    xs = [pad["l"], pad["l"] + iw * 0.5, pad["l"] + iw]
    axes = ["一孩", "二孩", "三孩及以上"]
    y_at = lambda v: pad["t"] + ih - (math.sqrt(v) / math.sqrt(10.5)) * ih

    for idx, x in enumerate(xs):
        s.add("line", {"x1": x, "y1": pad["t"], "x2": x, "y2": pad["t"] + ih, "stroke": "rgba(23,27,36,0.16)", "stroke-width": 1.6})
        s.txt(x, pad["t"] - 13, axes[idx], anchor="middle", size=15, weight=800, fill=COL["ink"])

    right_adj = [0, 0, -2, -6, 17, 2]
    for si, sr in enumerate(LOCAL_SUBSIDY_GRADIENT):
        col = COL[sr["c_key"]]
        pts = [(xs[j], y_at(val), val, j) for j, val in enumerate(sr["v"]) if val is not None]
        v0 = "未覆盖" if sr["v"][0] is None else f"{sr['v'][0]}万"
        tip = f"<b>{sr['n']}</b><br>一孩：{v0}｜二孩：{sr['v'][1]}万｜三孩+：{sr['v'][2]}万"
        g = s.add("g", {"class": "tgt", "data-tip": tip})
        g.add("polyline", {"class": "anim-line", "points": " ".join(f"{p[0]:.2f},{p[1]:.2f}" for p in pts), "fill": "none", "stroke": col, "stroke-width": sr["w"], "stroke-dasharray": sr.get("dash", "none"), "stroke-linecap": "round"})
        for p in pts:
            g.add("circle", {"cx": p[0], "cy": p[1], "r": 5.5, "fill": "#fff", "stroke": col, "stroke-width": 2.8})
        if si == 0:
            s.txt(xs[0] - 10, y_at(1.00) - 2, "1.00—1.08万", anchor="end", size=12, fill=COL["muted"])
        if si == 3:
            s.txt(xs[0] - 10, y_at(0.20) + 4, "郑州 0.20万", anchor="end", size=12, fill=COL["saffronD"])
        last = pts[-1]
        s.txt(xs[2] + 12, last[1] + 4 + right_adj[si], f"{sr['n']} · {last[2]:.2f}万", size=13, weight=700 if (si <= 1 or si == 5) else 500, fill=col)

    s.txt(pad["l"] - 34, h - 10, "注：纵轴采用平方根刻度，以便清晰辨识 10 万元与 1—4 万元梯次变化。", size=11.5, fill=COL["muted"])
    return s.to_xml()


def render_c15_tianmen() -> str:
    """图15｜天门市出生人口由降转增及与全国同比增速对照复合图（支持图例悬停高亮）。"""
    tm_yoy = compute_tianmen_yoy()
    w, h = 680, 340
    pad = {"l": 48, "r": 52, "t": 36, "b": 48}
    iw, ih = w - pad["l"] - pad["r"], h - pad["t"] - pad["b"]
    s = SVGCanvas(w, h, attrs={"id": "svg-c14"})

    step = iw / len(TIANMEN_YEARS)
    x_at = lambda i: pad["l"] + step * (i + 0.5)
    y_l = lambda v: pad["t"] + ih - (v / 22000.0) * ih
    y_r = lambda v: pad["t"] + ih - ((v + 25.0) / 50.0) * ih

    for v in (0, 5000, 10000, 15000, 20000):
        s.add("line", {"x1": pad["l"], "y1": y_l(v), "x2": pad["l"] + iw, "y2": y_l(v), "stroke": COL["grid"]})
        s.txt(pad["l"] - 7, y_l(v) + 4, "0" if v == 0 else f"{v / 10000:.1f}万", anchor="end", size=11.5, fill=COL["cobaltD"])

    for v in (-20, -10, 0, 10, 20):
        if v == 0:
            s.add("line", {"x1": pad["l"], "y1": y_r(0), "x2": pad["l"] + iw, "y2": y_r(0), "stroke": "rgba(23,27,36,0.22)", "stroke-dasharray": "3 3"})
        s.txt(pad["l"] + iw + 7, y_r(v) + 4, f"{v}%", size=11.5, fill=COL["coralD"])

    s.txt(pad["l"], pad["t"] - 14, "天门出生人口（人）", size=12.5, weight=700, fill=COL["cobaltD"])
    s.txt(pad["l"] + iw, pad["t"] - 14, "同比增速（%）", anchor="end", size=12.5, weight=700, fill=COL["coralD"])

    bw = 30
    bar_grp = s.add("g", {"class": "series-grp", "data-series": "tm-bar"})
    for i, v in enumerate(TIANMEN_BIRTHS):
        cx = x_at(i)
        col = "url(#gCoralV)" if i >= 9 else "url(#gCobaltSoftV)"
        yoy_str = "基准年" if tm_yoy[i] is None else f"{tm_yoy[i]}%"
        g = bar_grp.add("g", {"class": "tgt", "data-tip": f"<b>{TIANMEN_YEARS[i]}年</b><br>天门出生：{v:,} 人<br>天门同比：{yoy_str}｜全国：{NATIONAL_BIRTH_YOY[i]}%"})
        g.add("rect", {"x": cx - bw / 2, "y": y_l(v), "width": bw, "height": y_l(0) - y_l(v), "rx": 7, "fill": col, "opacity": 0.42 if i >= 9 else 0.28})
        if i in (1, 8, 9, 10):
            bar_grp.txt(cx, y_l(v) - 6, f"{v:,}", anchor="middle", size=10.5, weight=700, fill=COL["coralD"] if i >= 9 else COL["cobaltD"])

    nat_grp = s.add("g", {"class": "series-grp", "data-series": "nat-line"})
    nat_grp.add("polyline", {"points": " ".join(f"{x_at(i):.2f},{y_r(v):.2f}" for i, v in enumerate(NATIONAL_BIRTH_YOY)), "fill": "none", "stroke": COL["cobalt"], "stroke-width": 2.6, "stroke-dasharray": "5 4"})
    for i, v in enumerate(NATIONAL_BIRTH_YOY):
        g = nat_grp.add("g", {"class": "tgt", "data-tip": f"<b>{TIANMEN_YEARS[i]}年全国同比增速</b><br>全国：<b>{v}%</b>"})
        g.add("circle", {"cx": x_at(i), "cy": y_r(v), "r": 4.4 if i == 10 else 2.8, "fill": COL["cobalt"], "stroke": "#fff", "stroke-width": 1})
    nat_grp.txt(x_at(10), y_r(-16.98) + 16, "全国 -17.0%", anchor="end", size=12, weight=700, fill=COL["cobaltD"])

    tm_grp = s.add("g", {"class": "series-grp", "data-series": "tm-line"})
    tm_pts = [(x_at(i), y_r(v)) for i, v in enumerate(tm_yoy) if v is not None]
    tm_grp.add("polyline", {"class": "anim-line", "points": " ".join(f"{px:.2f},{py:.2f}" for px, py in tm_pts), "fill": "none", "stroke": COL["coral"], "stroke-width": 3.7, "stroke-linecap": "round"})
    tm_grp.add("circle", {"cx": x_at(9), "cy": y_r(17.01), "r": 12, "fill": "rgba(230,82,59,0.20)"})

    for i, yr in enumerate(TIANMEN_YEARS):
        if i % 2 == 0 or i in (9, 10):
            s.txt(x_at(i), pad["t"] + ih + 22, yr, anchor="middle", size=11.5)
        if tm_yoy[i] is not None:
            g = tm_grp.add("g", {"class": "tgt", "data-tip": f"<b>{yr}年同比增速</b><br>天门：<b>{tm_yoy[i]}%</b><br>全国：{NATIONAL_BIRTH_YOY[i]}%"})
            g.add("circle", {"cx": x_at(i), "cy": y_r(tm_yoy[i]), "r": 5.4 if i >= 9 else 3.8, "fill": COL["coral"], "stroke": "#fff", "stroke-width": 1.2})

    tm_grp.txt(x_at(9), y_r(17.01) - 12, "天门 +17.0%", anchor="middle", size=12.5, weight=800, fill=COL["coralD"])
    tm_grp.txt(x_at(10), y_r(1.94) - 11, "+1.9%", anchor="middle", size=12.5, weight=800, fill=COL["coralD"])

    # 图例（带悬停高亮单系列绑定属性）
    lg1 = s.add("g", {"class": "leg-item", "data-series": "tm-bar"})
    lg1.add("rect", {"class": "leg-bg", "x": pad["l"] - 6, "y": h - 20, "width": 100, "height": 22, "rx": 11})
    lg1.add("rect", {"x": pad["l"], "y": h - 14, "width": 11, "height": 11, "rx": 2, "fill": "rgba(42,98,181,0.38)"})
    lg1.txt(pad["l"] + 16, h - 5, "天门出生人口", size=11.5)

    lg2 = s.add("g", {"class": "leg-item", "data-series": "tm-line"})
    lg2.add("rect", {"class": "leg-bg", "x": pad["l"] + 106, "y": h - 20, "width": 112, "height": 22, "rx": 11})
    lg2.add("line", {"x1": pad["l"] + 114, "y1": h - 9, "x2": pad["l"] + 136, "y2": h - 9, "stroke": COL["coral"], "stroke-width": 3})
    lg2.txt(pad["l"] + 142, h - 5, "天门同比增速", size=11.5)

    lg3 = s.add("g", {"class": "leg-item", "data-series": "nat-line"})
    lg3.add("rect", {"class": "leg-bg", "x": pad["l"] + 230, "y": h - 20, "width": 112, "height": 22, "rx": 11})
    lg3.add("line", {"x1": pad["l"] + 240, "y1": h - 9, "x2": pad["l"] + 262, "y2": h - 9, "stroke": COL["cobalt"], "stroke-width": 2.4, "stroke-dasharray": "5 3"})
    lg3.txt(pad["l"] + 268, h - 5, "全国同比增速", size=11.5)

    return s.to_xml()


def render_c16_sankey(mode: str) -> str:
    """图16（单模式）｜天门“组合拳”综合补贴桑基图（纯 Python 计算三次贝塞尔流带）。"""
    ds = TIANMEN_SANKEY[mode]
    total = sum(it["v"] for it in ds["sources"])
    w, h, pad_y = 1020, 295, 18.0
    usable_h = h - pad_y * 2 - 5 * 11
    x_l, x_r, node_w = 252.0, 735.0, 18.0
    scale = usable_h / total
    s = SVGCanvas(w, h)
    defs = s.add("defs")

    cy_l = pad_y
    src_pos: dict[str, dict[str, Any]] = {}
    for item in ds["sources"]:
        nh = max(7.0, item["v"] * scale)
        src_pos[item["id"]] = {"y": cy_l, "h": nh, "item": item}
        cy_l += nh + 11.0

    t_totals = {t["id"]: 0.0 for t in ds["targets"]}
    for item in ds["sources"]:
        t_totals[item["target"]] += item["v"]

    t_gap = 20.0
    t_usable = h - pad_y * 2 - (len(ds["targets"]) - 1) * t_gap
    t_scale = t_usable / total
    cy_r = pad_y
    tgt_pos: dict[str, dict[str, Any]] = {}
    for t in ds["targets"]:
        nh = max(11.0, t_totals[t["id"]] * t_scale)
        tgt_pos[t["id"]] = {"y": cy_r, "h": nh, "cur_y": cy_r, "total": t_totals[t["id"]], "item": t}
        cy_r += nh + t_gap

    for idx, item in enumerate(ds["sources"]):
        sp = src_pos[item["id"]]
        tp = tgt_pos[item["target"]]
        rh = max(4.0, item["v"] * t_scale)
        y1a, y1b = sp["y"], sp["y"] + sp["h"]
        y2a, y2b = tp["cur_y"], tp["cur_y"] + rh
        tp["cur_y"] += rh
        x1, x2 = x_l + node_w, x_r
        mx = (x1 + x2) / 2.0
        gid = f"skg-{mode}-{idx}"
        lg = defs.add("linearGradient", {"id": gid, "x1": "0%", "y1": "0%", "x2": "100%", "y2": "0%"})
        lg.add("stop", {"offset": "0%", "stop-color": item["col"], "stop-opacity": "0.52"})
        lg.add("stop", {"offset": "100%", "stop-color": tp["item"]["col"], "stop-opacity": "0.32"})
        d = f"M {x1:.1f},{y1a:.1f} C {mx:.1f},{y1a:.1f} {mx:.1f},{y2a:.1f} {x2:.1f},{y2a:.1f} L {x2:.1f},{y2b:.1f} C {mx:.1f},{y2b:.1f} {mx:.1f},{y1b:.1f} {x1:.1f},{y1b:.1f} Z"
        g = s.add("g", {"class": "tgt", "data-tip": f"<b>{item['name']} → {tp['item']['name']}</b><br>金额：<b>{item['v']:.2f} 万元</b>（占 {item['v'] / total * 100:.1f}%）"})
        g.add("path", {"d": d, "fill": f"url(#{gid})"})

    for item in ds["sources"]:
        sp = src_pos[item["id"]]
        s.add("rect", {"x": x_l, "y": sp["y"], "width": node_w, "height": sp["h"], "rx": 6, "fill": item["col"], "filter": "url(#vizDrop)"})
        s.txt(x_l - 10, sp["y"] + sp["h"] / 2 + 4, f"{item['name']}  {item['v']:.2f}万", anchor="end", size=12, weight=600, fill=COL["ink"])

    for t in ds["targets"]:
        tp = tgt_pos[t["id"]]
        s.add("rect", {"x": x_r, "y": tp["y"], "width": node_w, "height": tp["h"], "rx": 6, "fill": t["col"], "filter": "url(#vizDrop)"})
        s.txt(x_r + node_w + 12, tp["y"] + tp["h"] / 2 - 2, t["name"], size=13.5, weight=800, fill=COL["ink"])
        s.txt(x_r + node_w + 12, tp["y"] + tp["h"] / 2 + 16, f"{tp['total']:.2f} 万元 · 占 {tp['total'] / total * 100:.1f}%", size=12, weight=700, fill=t["col"])

    return s.to_xml()


def render_c16_all() -> dict[str, str]:
    """用 Python 预渲染图16（二孩、三孩）两套桑基图。"""
    return {"two": render_c16_sankey("two"), "three": render_c16_sankey("three")}


def render_c17_parity() -> str:
    """图17｜天门分孩次出生人口变化与增量贡献分组柱状图。"""
    rows = compute_tianmen_parity()
    w, h = 640, 290
    pad = {"l": 48, "r": 22, "t": 46, "b": 50}
    iw, ih = w - pad["l"] - pad["r"], h - pad["t"] - pad["b"]
    s = SVGCanvas(w, h)
    y_at = lambda v: pad["t"] + ih - (v / 4100.0) * ih

    for v in (0, 1000, 2000, 3000, 4000):
        s.add("line", {"x1": pad["l"], "y1": y_at(v), "x2": pad["l"] + iw, "y2": y_at(v), "stroke": COL["grid"]})
        s.txt(pad["l"] - 7, y_at(v) + 4, v, anchor="end", size=11.5, fill=COL["muted"])

    step, bw = iw / 3.0, 46
    for i, r in enumerate(rows):
        cx = pad["l"] + step * (i + 0.5)
        g1 = s.add("g", {"class": "tgt", "data-tip": f"<b>{r['l']} · 2023年</b><br>{r['v23']} 人"})
        g1.add("rect", {"x": cx - bw - 4, "y": y_at(r["v23"]), "width": bw, "height": y_at(0) - y_at(r["v23"]), "rx": 8, "fill": "url(#gCobaltSoftV)", "opacity": 0.72})
        s.txt(cx - bw / 2 - 4, y_at(r["v23"]) - 6, r["v23"], anchor="middle", size=11.5, fill=COL["cobaltD"])

        col = "url(#gCoralV)" if r["hi"] else "url(#gSaffronV)"
        g2 = s.add("g", {"class": "tgt", "data-tip": f"<b>{r['l']} · 2024年</b><br>{r['v24']} 人（+{r['inc']} 人，{r['g']}）<br>{r['sh']}"})
        g2.add("rect", {"x": cx + 4, "y": y_at(r["v24"]), "width": bw, "height": y_at(0) - y_at(r["v24"]), "rx": 8, "fill": col, "filter": "url(#vizDrop)"})
        s.txt(cx + bw / 2 + 4, y_at(r["v24"]) - 6, r["v24"], anchor="middle", size=12, weight=800, fill=COL["coralD"] if r["hi"] else COL["saffronD"])

        top_y = min(y_at(r["v23"]), y_at(r["v24"]))
        s.txt(cx, top_y - 22, f"+{r['inc']} 人 · {r['g']}", anchor="middle", size=13, weight=800, fill=COL["coralD"] if r["hi"] else COL["saffronD"])
        s.txt(cx, pad["t"] + ih + 22, r["l"], anchor="middle", size=14, weight=800, fill=COL["ink"])
        s.txt(cx, pad["t"] + ih + 39, r["sh"], anchor="middle", size=11.5, fill=COL["muted"])

    s.add("rect", {"x": pad["l"], "y": 12, "width": 12, "height": 12, "rx": 3, "fill": COL["cobaltL"]})
    s.txt(pad["l"] + 17, 22, "2023年", size=11.5)
    s.add("rect", {"x": pad["l"] + 78, "y": 12, "width": 12, "height": 12, "rx": 3, "fill": COL["coral"]})
    s.txt(pad["l"] + 95, 22, "2024年 · 增速超整体", size=11.5)
    s.add("rect", {"x": pad["l"] + 240, "y": 12, "width": 12, "height": 12, "rx": 3, "fill": COL["saffron"]})
    s.txt(pad["l"] + 257, 22, "2024年 · 增速低于整体", size=11.5)
    return s.to_xml()


def render_all_charts() -> dict[str, Any]:
    """一键运行全部 17 幅可视化图表的 Python 渲染管线。"""
    return {
        "c1": render_c1(),
        "c2": render_c2(),
        "c4": render_c4(),
        "c5": render_c5(),
        "c6": render_c6(),
        "c7": render_c7(),
        "c8": render_c8(),
        "c9": render_c9_all(),
        "c10": render_c10(),
        "c11": render_c11(),
        "c12_wc": render_c12_all(),
        "c13_map": render_c13_map(),
        "c14_slope": render_c14_slope(),
        "c15_tm": render_c15_tianmen(),
        "c16_sankey": render_c16_all(),
        "c17_parity": render_c17_parity(),
    }
