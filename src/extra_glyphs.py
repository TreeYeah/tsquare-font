"""
Shared Extended Symbols, Optical Numeric Colon, and Vertical Punctuation (.vert)
for all Tsquare Type System v8.0 families (Press, Metric, Slab, Roman, Pixel, Seal).
"""

from __future__ import annotations
import math
import skia

from stroke_engine import union_paths, _poly_path
from heiti_engine import rect_path, diff_path, diag_strip, miter_chevron


EXTRA_SYMBOLS = [
    ("\u20ac", "Euro"),
    ("\u00a3", "sterling"),
    ("\u00a5", "yen"),
    ("\u00a9", "copyright"),
    ("\u00ae", "registered"),
    ("\u2122", "trademark"),
    ("\u00b0", "degree"),
    ("\u00d7", "multiply"),
    ("\u00f7", "divide"),
    ("\u00b1", "plusminus"),
    ("\u2192", "arrowright"),
    ("\u2190", "arrowleft"),
    ("\u2191", "arrowup"),
    ("\u2193", "arrowdown"),
]

VERT_PUNCT_MAP = [
    ("quotedblleft",  "quotedblleft.vert"),
    ("quotedblright", "quotedblright.vert"),
    ("quoteleft",     "quoteleft.vert"),
    ("quoteright",    "quoteright.vert"),
    ("parenleft",     "parenleft.vert"),
    ("parenright",    "parenright.vert"),
    ("bracketleft",   "bracketleft.vert"),
    ("bracketright",  "bracketright.vert"),
    ("braceleft",     "braceleft.vert"),
    ("braceright",    "braceright.vert"),
    ("emdash",        "emdash.vert"),
    ("endash",        "endash.vert"),
    ("hyphen",        "hyphen.vert"),
    ("ellipsis",      "ellipsis.vert"),
    ("period",        "period.vert"),
    ("comma",         "comma.vert"),
    ("colon",         "colon.vert"),
    ("semicolon",     "semicolon.vert"),
]


def _bar_h(x0: float, yc: float, x1: float, thick: float, mode: str) -> skia.Path:
    if mode == "slab":
        import slab_engine
        return slab_engine.rrect(x0, yc - 0.5 * thick, x1, yc + 0.5 * thick, min(12.0, 0.38 * thick))
    if mode == "hei":
        import heiti_engine
        return heiti_engine.hei_hbar(x0, yc - 0.5 * thick, x1, yc + 0.5 * thick, flare=0.0, right_cut_deg=18.0)
    if mode == "shu":
        import stroke_engine
        return stroke_engine.stroke_h(x0, yc, x1, thick, serif_right=False, slope=0.0)
    return rect_path(x0, yc - 0.5 * thick, x1, yc + 0.5 * thick)


def _bar_v(xc: float, y0: float, y1: float, thick: float, mode: str) -> skia.Path:
    if mode == "slab":
        import slab_engine
        return slab_engine.rrect(xc - 0.5 * thick, y0, xc + 0.5 * thick, y1, min(12.0, 0.38 * thick))
    if mode == "hei":
        import heiti_engine
        return heiti_engine.hei_vstem(xc - 0.5 * thick, y0, xc + 0.5 * thick, y1, flare=0.0, top_bevel_deg=14.0)
    if mode == "shu":
        import stroke_engine
        return stroke_engine.stroke_v(xc, y1, y0, thick, top_serif=False, bot_style="flat")
    return rect_path(xc - 0.5 * thick, y0, xc + 0.5 * thick, y1)


def _dot(cx: float, cy: float, r: float, mode: str) -> skia.Path:
    if mode in ("hei", "pixel"):
        s = 2.0 * r
        return rect_path(cx - 0.5 * s, cy - 0.5 * s, cx + 0.5 * s, cy + 0.5 * s)
    p = skia.Path()
    p.addCircle(cx, cy, r)
    return p


def _ring(cx: float, cy: float, rx: float, ry: float, thick_x: float, thick_y: float, mode: str) -> skia.Path:
    if mode == "pixel":
        o = rect_path(cx - rx, cy - ry, cx + rx, cy + ry)
        i = rect_path(cx - rx + thick_x, cy - ry + thick_y, cx + rx - thick_x, cy + ry - thick_y)
        return diff_path(o, i)
    o = skia.Path()
    o.addOval(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry))
    i = skia.Path()
    i.addOval(skia.Rect.MakeLTRB(cx - rx + thick_x, cy - ry + thick_y, cx + rx - thick_x, cy + ry - thick_y))
    return diff_path(o, i)


def draw_colon_num(engine_mode: str, eng, wb: float) -> tuple[skia.Path, int]:
    """Optically centered colon for numerals (12:30, 09:45) — symmetric around y=366!"""
    if engine_mode == "hei":
        s = 94.0 * math.sqrt(wb)
        return union_paths([_dot(185, 515, 0.5 * s, "hei"), _dot(185, 217, 0.5 * s, "hei")]), 370
    elif engine_mode == "roman":
        r = 45.0 * math.sqrt(wb)
        return union_paths([_dot(185, 515, r, "roman"), _dot(185, 217, r, "roman")]), 370
    elif engine_mode == "slab":
        r = 50.0 * math.sqrt(wb)
        return union_paths([_dot(225, 515, r, "slab"), _dot(225, 217, r, "slab")]), 450
    elif engine_mode == "pixel":
        return union_paths([_dot(210, 516, 48, "pixel"), _dot(210, 216, 48, "pixel")]), 420
    else:
        r = 46.0 * math.sqrt(wb)
        return union_paths([_dot(225, 515, r, engine_mode), _dot(225, 217, r, engine_mode)]), 450


def draw_extra_symbol(ch: str, engine_mode: str, eng, weight_boost: float = 1.0) -> tuple[skia.Path, int]:
    wb = weight_boost
    if engine_mode == "roman":
        hw = 28.0 * (0.75 + 0.25 * wb)
        vw = 54.0 * wb
    elif engine_mode == "shu":
        hw = 36.0 * wb
        vw = 64.0 * wb
    elif engine_mode == "slab":
        hw = 54.0 * wb
        vw = 60.0 * wb
    elif engine_mode == "seal":
        hw = 52.0 * wb
        vw = 52.0 * wb
    elif engine_mode == "pixel":
        hw = 64.0
        vw = 64.0
    else:
        hw = 50.0 * wb
        vw = 58.0 * wb

    parts: list[skia.Path] = []

    if ch == "\u20ac":  # € Euro
        parts.append(eng.draw_letter("C", (155, -20, 710, 756), weight_boost=wb * 0.96))
        parts.append(_bar_h(75, 456, 560, hw * 0.90, engine_mode))
        parts.append(_bar_h(75, 276, 520, hw * 0.90, engine_mode))
        return union_paths(parts), 790

    elif ch == "\u00a3":  # £ Pound Sterling
        # Curved top hook + sturdy vertical stem + crossbar + base bar
        parts.append(eng.draw_letter("L", (165, -18, 695, 565), weight_boost=wb * 0.94))
        # Arch top joining stem at x≈215
        arch_o = skia.Path()
        arch_o.addOval(skia.Rect.MakeLTRB(165, 360, 675, 764))
        arch_i = skia.Path()
        arch_i.addOval(skia.Rect.MakeLTRB(165 + vw * 1.12, 360 + hw * 1.15, 675 - vw * 1.12, 764 - hw * 1.15))
        arch = diff_path(arch_o, arch_i)
        arch = diff_path(arch, rect_path(120, 320, 720, 560))
        arch = diff_path(arch, rect_path(475, 520, 720, 610))
        parts.append(arch)
        parts.append(_bar_h(88, 368, 545, hw * 0.92, engine_mode))
        return union_paths(parts), 780

    elif ch == "\u00a5":  # ¥ Yen / RMB
        parts.append(eng.draw_letter("Y", (125, -18, 675, 756), weight_boost=wb * 0.96))
        parts.append(_bar_h(118, 355, 682, hw * 0.90, engine_mode))
        parts.append(_bar_h(118, 188, 682, hw * 0.90, engine_mode))
        return union_paths(parts), 800

    elif ch == "\u00a9":  # © Copyright
        parts.append(_ring(450, 368, 360, 360, vw * 0.72, hw * 0.88 if engine_mode == "roman" else vw * 0.72, engine_mode))
        parts.append(eng.draw_letter("C", (265, 168, 615, 568), weight_boost=wb * 0.84))
        return union_paths(parts), 900

    elif ch == "\u00ae":  # ® Registered
        parts.append(_ring(450, 368, 360, 360, vw * 0.72, hw * 0.88 if engine_mode == "roman" else vw * 0.72, engine_mode))
        parts.append(eng.draw_letter("R", (285, 168, 625, 568), weight_boost=wb * 0.84))
        return union_paths(parts), 900

    elif ch == "\u2122":  # ™ Trademark
        parts.append(eng.draw_letter("T", (60, 395, 365, 764), weight_boost=wb * 0.82))
        parts.append(eng.draw_letter("M", (405, 395, 780, 764), weight_boost=wb * 0.82))
        return union_paths(parts), 840

    elif ch == "\u00b0":  # ° Degree
        r_out = 132.0
        th = max(28.0, min(48.0, 0.74 * vw))
        parts.append(_ring(230, 625, r_out, r_out, th, th * 0.86 if engine_mode == "roman" else th, engine_mode))
        return union_paths(parts), 460

    elif ch == "\u00d7":  # × Multiply
        t = (hw + vw) * 0.50
        parts.append(diag_strip((140, 578), (560, 158), t))
        parts.append(diag_strip((560, 578), (140, 158), t))
        return union_paths(parts), 700

    elif ch == "\u00f7":  # ÷ Divide
        parts.append(_bar_h(105, 368, 595, hw * 1.04, engine_mode))
        r = 52.0 * math.sqrt(wb)
        parts.append(_dot(350, 572, r, engine_mode))
        parts.append(_dot(350, 164, r, engine_mode))
        return union_paths(parts), 700

    elif ch == "\u00b1":  # ± Plus-Minus
        parts.append(_bar_h(110, 488, 590, hw * 1.02, engine_mode))
        parts.append(_bar_v(350, 265, 710, vw * 0.96, engine_mode))
        parts.append(_bar_h(110, 125, 590, hw * 1.02, engine_mode))
        return union_paths(parts), 700

    elif ch == "\u2192":  # → Right Arrow
        parts.append(_bar_h(80, 368, 835, hw * 0.96, engine_mode))
        parts.append(miter_chevron((615, 608), (875, 368), (615, 128), max(36.0, hw * 0.98)))
        return union_paths(parts), 960

    elif ch == "\u2190":  # ← Left Arrow
        parts.append(_bar_h(125, 368, 880, hw * 0.96, engine_mode))
        parts.append(miter_chevron((345, 608), (85, 368), (345, 128), max(36.0, hw * 0.98)))
        return union_paths(parts), 960

    elif ch == "\u2191":  # ↑ Up Arrow
        parts.append(_bar_v(380, 20, 725, vw * 0.92, engine_mode))
        parts.append(miter_chevron((155, 505), (380, 765), (605, 505), max(36.0, (hw + vw) * 0.50)))
        return union_paths(parts), 760

    elif ch == "\u2193":  # ↓ Down Arrow
        parts.append(_bar_v(380, 55, 760, vw * 0.92, engine_mode))
        parts.append(miter_chevron((155, 275), (380, 15), (605, 275), max(36.0, (hw + vw) * 0.50)))
        return union_paths(parts), 760

    return skia.Path(), 500


def _rotate_and_center(path: skia.Path, deg_cw: float, target_cx: float, target_cy: float) -> skia.Path:
    if path is None or path.isEmpty():
        return skia.Path()
    b = path.getBounds()
    cx = 0.5 * (b.left() + b.right())
    cy = 0.5 * (b.top() + b.bottom())
    p = skia.Path(path)
    m = skia.Matrix()
    m.setTranslate(-cx, -cy)
    p.transform(m)
    # In Y-up font coordinates, +deg in Skia rotates CCW, so -deg_cw rotates CW!
    r = skia.Matrix()
    r.setRotate(-deg_cw)
    p.transform(r)
    t = skia.Matrix()
    t.setTranslate(target_cx, target_cy)
    p.transform(t)
    return p


def draw_vert_punct(base_name: str, base_path: skia.Path, engine_mode: str, wb: float) -> tuple[skia.Path, int, int]:
    """
    Create authentic vertical-typesetting alternate (.vert) inside a 1000-wide column
    with vertical origin y=880 (`v_top = 880 - yMax`, `v_bot = 880 - yMin`).
    Every glyph is placed strictly inside `[0 .. vert_adv]` so ZERO vertical overlap ever occurs!
    Returns (path, horiz_adv=1000, vert_adv).
    """
    if base_name == "quotedblleft":
        # `﹁` sits cleanly above the next word (v_ink ≈ [120..400], next word starts at 470+92=562 -> 162u crisp gap!)
        return _rotate_and_center(base_path, 90.0, 500.0, 620.0), 1000, 470
    elif base_name == "quotedblright":
        # `﹂` hugs the preceding word cleanly (v_ink ≈ [60..340], next glyph starts at 500 -> crisp separation!)
        return _rotate_and_center(base_path, 90.0, 500.0, 680.0), 1000, 500
    elif base_name in ("quoteleft", "quoteright"):
        return _rotate_and_center(base_path, 90.0, 500.0, 680.0), 1000, 380
    elif base_name in ("parenleft", "bracketleft", "braceleft"):
        # `︵` sits cleanly above the next word (v_ink ≈ [150..350], next word starts at 440+92=532 -> 182u gap!)
        return _rotate_and_center(base_path, 90.0, 500.0, 630.0), 1000, 440
    elif base_name in ("parenright", "bracketright", "braceright"):
        # `︶` sits cleanly below the preceding word (v_ink ≈ [70..270], next glyph at 460!)
        return _rotate_and_center(base_path, 90.0, 500.0, 710.0), 1000, 460
    elif base_name == "emdash":
        return _rotate_and_center(base_path, 90.0, 500.0, 380.0), 1000, 1000
    elif base_name == "endash":
        return _rotate_and_center(base_path, 90.0, 500.0, 540.0), 1000, 680
    elif base_name == "hyphen":
        return _rotate_and_center(base_path, 90.0, 500.0, 670.0), 1000, 420
    elif base_name == "ellipsis":
        return _rotate_and_center(base_path, 90.0, 500.0, 430.0), 1000, 900
    elif base_name == "colon":
        return _rotate_and_center(base_path, 90.0, 500.0, 640.0), 1000, 480
    elif base_name == "semicolon":
        # Upright classical book semicolon sitting neatly upper-right (never rotated sideways!)
        return _rotate_and_center(base_path, 0.0, 740.0, 640.0), 1000, 520
    elif base_name == "period":
        # Classic vertical book period sitting gracefully upper-right inside its vertical cell!
        return _rotate_and_center(base_path, 0.0, 755.0, 680.0), 1000, 440
    elif base_name == "comma":
        # Classic vertical book comma sitting gracefully upper-right inside its vertical cell!
        return _rotate_and_center(base_path, 0.0, 755.0, 660.0), 1000, 460
    return _rotate_and_center(base_path, 0.0, 500.0, 580.0), 1000, 600
