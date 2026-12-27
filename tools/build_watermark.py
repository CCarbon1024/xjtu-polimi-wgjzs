# -*- coding: utf-8 -*-
"""
构建「庞然大物」水印矢量文件（文字已转为路径，任何设备不依赖字体）。

生成：
  assets/watermark-tile.svg    全站平铺水印砖（正方形网格，可在 CSS 中旋转平铺）
  assets/watermark-seal.svg    朱文方印（2×2，楷体，右上→右下→左上→左下）
  assets/watermark-lockup.svg  横版标版（印章 + 大字 + 拼音）

用法：  python tools/build_watermark.py
"""
from __future__ import annotations

import os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
FONT_DIR = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")

INK = "#a32e1a"          # 站点朱砂红 --red
WORD = "庞然大物"
PINYIN = "PANG RAN DA WU"

SERIF_CN = os.path.join(FONT_DIR, "STZHONGS.TTF")   # 华文中宋：大字 / 书画体
KAI_CN = os.path.join(FONT_DIR, "STKAITI.TTF")      # 华文楷体：印章
SERIF_EN = os.path.join(FONT_DIR, "georgia.ttf")    # Georgia：拼音小字


class Font:
    def __init__(self, path: str):
        self.path = path
        self.tt = TTFont(path, fontNumber=0)
        self.gs = self.tt.getGlyphSet()
        self.cmap = self.tt.getBestCmap()
        self.upem = self.tt["head"].unitsPerEm
        self._cache: dict[str, tuple[str, tuple, float]] = {}

    def glyph(self, ch: str):
        """返回 (svg path d, bounds(xMin,yMin,xMax,yMax), advance)  —— 字体单位"""
        if ch in self._cache:
            return self._cache[ch]
        name = self.cmap.get(ord(ch))
        if name is None:
            raise SystemExit(f"字体 {os.path.basename(self.path)} 缺少字形：{ch!r}")
        g = self.gs[name]
        spen = SVGPathPen(self.gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        g.draw(spen)
        bpen = BoundsPen(self.gs)
        g.draw(bpen)
        adv = self.tt["hmtx"][name][0]
        res = (spen.getCommands(), bpen.bounds or (0, 0, 0, 0), adv)
        self._cache[ch] = res
        return res


def run(font: Font, text: str, size: float, tracking_em: float = 0.0):
    """排一行字。返回 (paths[(d, x, y_baseline)], 总宽, 墨迹包围盒, cap 高度信息)

    坐标为相对坐标（x 从 0 起，基线 y=0，y 向上为正的字体坐标换算成 SVG 坐标前）。
    """
    s = size / font.upem
    pen_x = 0.0
    items = []
    x_min, y_min, x_max, y_max = 1e9, 1e9, -1e9, -1e9
    for i, ch in enumerate(text):
        if ch == " ":
            pen_x += size * 0.30 + tracking_em * size
            continue
        d, (x0, y0, x1, y1), adv = font.glyph(ch)
        sx = s if isinstance(s, float) else s
        items.append((d, pen_x, sx, s))
        x_min = min(x_min, pen_x + x0 * s)
        y_min = min(y_min, y0 * s)
        x_max = max(x_max, pen_x + x1 * s)
        y_max = max(y_max, y1 * s)
        pen_x += adv * s + (tracking_em * size if i < len(text) - 1 else 0)
    width = pen_x
    return items, width, (x_min, y_min, x_max, y_max)


def render_run(font: Font, text: str, size: float, tracking_em: float,
               x: float = 0.0, center_x: float | None = None,
               center_y: float | None = None, baseline_y: float | None = None):
    """把一行字排到指定位置。

    x: 左端起排位置；center_x: 若给出则按行宽水平居中于该 x。
    center_y: 按墨迹包围盒垂直居中于该 y（SVG 向下为正）；baseline_y: 直接指定基线。
    返回 (svg 片段, 墨迹包围盒, 行宽)。
    """
    items, width, (x0, y0, x1, y1) = run(font, text, size, tracking_em)
    dx = (center_x - width / 2) if center_x is not None else float(x)

    # 文字坐标：SVG y = base - fontY * s
    if center_y is not None:
        visual_cy = (y0 + y1) / 2  # 换算后、相对基线的墨迹中心（向上为正）
        base = center_y + visual_cy
    else:
        base = float(baseline_y)

    out = []
    for d, gx, sx, s in items:
        tx = dx + gx
        out.append(
            f'<path transform="translate({tx:.2f} {base:.2f}) scale({s:.5f} {-s:.5f})" d="{d}"/>'
        )
    bbox = (dx + x0, base - y1, dx + x1, base - y0)
    return "\n    ".join(out), bbox, width


# --------------------------------------------------------------------------- #
# 1. 平铺水印砖
# --------------------------------------------------------------------------- #
def build_tile():
    W, H = 560, 320
    cn = Font(SERIF_CN)
    en = Font(SERIF_EN)

    size = 64
    tracking = 0.19          # 字距
    # 先以 0 为行中心估算整体高度，再整体垂直居中
    cap_size, cap_track = 12.5, 0.36
    # 设计：大字中心 → 细线 → 拼音，三段间距
    gap1, gap2 = 34, 26
    # 估算比例：先求大字相对中心的范围
    _, _, (cx0, cy0, cx1, cy1) = run(cn, WORD, size, tracking)
    big_h = cy1 - cy0
    # 拼音墨迹高度
    _, _, (px0, py0, px1, py1) = run(en, PINYIN, cap_size, cap_track)
    cap_h = py1 - py0

    total = big_h + gap1 + gap2 + cap_h
    top = (H - total) / 2
    big_cy = top + big_h / 2
    rule_y = top + big_h + gap1
    cap_baseline = rule_y + gap2 + py1  # 拼音墨迹顶端 = rule_y + gap2

    # --- 大字（相对基线：范围 [-big_h/2, +big_h/2] 放在 big_cy）---
    chars_svg, cbbox, cw = render_run(cn, WORD, size, tracking, center_x=W/2, center_y=big_cy)

    # --- 细线 + 中央菱形 ---
    half = cw / 2
    d = 5.2
    line = (
        f'<path d="M{W/2 - half:.2f} {rule_y:.2f} H{W/2 - d - 6:.2f}"/>'
        f'<path d="M{W/2 + d + 6:.2f} {rule_y:.2f} H{W/2 + half:.2f}"/>'
        f'<rect x="{W/2 - d:.2f}" y="{rule_y - d:.2f}" width="{2*d:.2f}" height="{2*d:.2f}" '
        f'transform="rotate(45 {W/2} {rule_y:.2f})"/>'
    )

    # --- 拼音 ---
    cap_svg, pbbox, pw = render_run(en, PINYIN, cap_size, cap_track, center_x=W/2, baseline_y=cap_baseline)

    dims = (f"<!-- layout: chars y {big_cy:.1f}±{big_h/2:.1f}, rule y {rule_y:.1f}, "
            f"pinyin baseline {cap_baseline:.1f}, width {cw:.1f} -->")
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  {dims}
  <title>庞然大物 · 平铺水印砖 PANG RAN DA WU watermark tile</title>
  <g fill="{INK}" stroke="none">
    {chars_svg}
  </g>
  <g fill="{INK}" stroke="none">
    {line}
  </g>
  <g fill="{INK}" stroke="none">
    {cap_svg}
  </g>
</svg>
'''
    path = os.path.join(ASSETS, "watermark-tile.svg")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print("tile  ->", path, f"({len(svg)} bytes)  charsW={cw:.1f} capW={pw:.1f}")


# --------------------------------------------------------------------------- #
# 2. 朱文方印
# --------------------------------------------------------------------------- #
def seal_inner() -> str:
    """200×200 坐标系内的印章内容。"""
    S = 200
    kai = Font(KAI_CN)
    size = 60
    # 2×2：右列 庞/然，左列 大/物
    cells = [("庞", 139.5, 60.5), ("然", 139.5, 139.5), ("大", 60.5, 60.5), ("物", 60.5, 139.5)]
    parts = []
    for ch, cx, cy in cells:
        # 先取包围盒，按墨迹中心对齐格子中心（略偏下 1px 更稳）
        _, _, (x0, y0, x1, y1) = run(kai, ch, size, 0)
        base = cy + 1.5 + (y0 + y1) / 2
        s = size / kai.upem
        tx = cx - (x0 + x1) / 2
        d, _, _ = kai.glyph(ch)
        parts.append(
            f'<path transform="translate({tx:.2f} {base:.2f}) scale({s:.5f} {-s:.5f})" d="{d}"/>'
        )
    glyphs = "\n    ".join(parts)
    return f'''<rect x="11" y="11" width="178" height="178" rx="17" fill="none" stroke="{INK}" stroke-width="8"/>
    <rect x="22.5" y="22.5" width="155" height="155" rx="8" fill="none" stroke="{INK}" stroke-width="1.8"/>
    <g fill="{INK}" stroke="none">
    {glyphs}
    </g>'''


def build_seal():
    inner = seal_inner()
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" viewBox="0 0 200 200">
  <title>庞然大物 · 朱文方印 PANG RAN DA WU seal</title>
  <g>
    {inner}
  </g>
</svg>
'''
    path = os.path.join(ASSETS, "watermark-seal.svg")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print("seal  ->", path, f"({len(svg)} bytes)")


# --------------------------------------------------------------------------- #
# 3. 横版标版
# --------------------------------------------------------------------------- #
def build_lockup():
    W, H = 620, 164
    cn = Font(SERIF_CN)
    en = Font(SERIF_EN)

    seal_s = 0.66          # 132 / 200
    seal_x, seal_y = 6, 16
    inner = seal_inner()

    text_x = 176
    size = 56
    tracking = 0.16
    _, _, (x0, y0, x1, y1) = run(cn, WORD, size, tracking)
    big_cy = 70
    chars_svg, bbox, cw = render_run(cn, WORD, size, tracking, text_x, center_y=big_cy)
    text_w = cw

    cap_size, cap_track = 11.5, 0.34
    cap_svg, pbbox, pw = render_run(en, PINYIN, cap_size, cap_track, text_x + 1.5, baseline_y=119)
    # 拼音右侧延伸细线
    line_y = 115
    line_x0 = text_x + 1.5 + pw + 16
    line_x1 = W - 14

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <title>庞然大物 · 横版标版 horizontal lockup</title>
  <g transform="translate({seal_x} {seal_y}) scale({seal_s})">
    {inner}
  </g>
  <g fill="{INK}" stroke="none">
    {chars_svg}
  </g>
  <g fill="{INK}" stroke="none">
    {cap_svg}
    <path d="M{line_x0:.2f} {line_y} H{line_x1:.2f}" stroke="{INK}" stroke-width="1" fill="none"/>
  </g>
</svg>
'''
    path = os.path.join(ASSETS, "watermark-lockup.svg")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print("lockup->", path, f"({len(svg)} bytes)  textW={text_w:.1f} capW={pw:.1f}")


if __name__ == "__main__":
    os.makedirs(ASSETS, exist_ok=True)
    build_tile()
    build_seal()
    build_lockup()
