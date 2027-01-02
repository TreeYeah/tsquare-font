"""
Tsquare Roman (词方刊本) — High-Contrast Modern Didone Editorial Serif Engine v1.0.
Didot × Bodoni × Luxury Magazine Display Serif fused with 1:1 Chinese square architecture:
  - Dramatic vertical-to-horizontal high contrast (~3:1 in hero slots, optically reinforced ~2:1 in tiny slots)
  - Authentic Classical Roman thick/thin diagonal physics (A, V, W, M, N, X, Y, Z, K)
  - Razor-crisp bilateral hairline serifs with silky concave Bodoni brackets (ZERO blunt T-bars!)
  - Flared triangular Roman arm beaks (T, E, F, L, Z) & lush Didone teardrop ball terminal (J, S, C, 2, 3, 5, 6, 9)
  - Zero-seam embedded Didone bowls (ZERO mid-height stem steps on B, D, P, R!)
"""

import math
import skia

from stroke_engine import (
    _poly_path,
    sample_quad,
    sample_cubic,
    union_paths,
)
from heiti_engine import (
    _dedup_pts,
    rect_path,
    clip_box,
    diff_path,
    clip_left_of,
    clip_right_of,
    _super_arc,
    super_rect_4c,
    horiz_slice_w,
    diag_strip,
    smooth_ribbon,
    draw_upright_S_backbone,
    draw_single_stroke_at,
)


# ---------------------------------------------------------------------------
# High-Contrast Didone / Bodoni Roman Primitives (Y-up, 1000 UPM)
# ---------------------------------------------------------------------------

def roman_serif(
    x_st0: float, x_st1: float, y_edge: float,
    sh: float, ext_l: float, ext_r: float,
    side: str = "bot", bracket_h: float | None = None,
) -> skia.Path:
    """
    Classical Modern Didone / Bodoni Hairline Serif with Silky Concave Brackets:
    - Crisp hairline flat horizontal foot sitting strictly on y_edge
    - Smooth concave quadratic bracket curving tangentially into stem walls [x_st0, x_st1]
    """
    x_l = x_st0 - max(0.0, ext_l)
    x_r = x_st1 + max(0.0, ext_r)
    bh = (sh * 1.15) if bracket_h is None else bracket_h
    bl = min(ext_l * 0.78, bh * 1.35) if ext_l > 1.5 else 0.0
    br = min(ext_r * 0.78, bh * 1.35) if ext_r > 1.5 else 0.0

    if side == "bot":
        pts: list[tuple[float, float]] = [(x_l, y_edge), (x_r, y_edge), (x_r, y_edge + sh)]
        if br > 1.0:
            pts.extend(sample_quad((x_st1 + br, y_edge + sh), (x_st1, y_edge + sh), (x_st1, y_edge + sh + bh), 7))
        else:
            pts.append((x_st1, y_edge + sh))
            pts.append((x_st1, y_edge + sh + 1.0))
        if bl > 1.0:
            pts.extend(sample_quad((x_st0, y_edge + sh + bh), (x_st0, y_edge + sh), (x_st0 - bl, y_edge + sh), 7))
        else:
            pts.append((x_st0, y_edge + sh + 1.0))
            pts.append((x_st0, y_edge + sh))
        pts.append((x_l, y_edge + sh))
    else:
        pts = [(x_l, y_edge), (x_l, y_edge - sh)]
        if bl > 1.0:
            pts.extend(sample_quad((x_st0 - bl, y_edge - sh), (x_st0, y_edge - sh), (x_st0, y_edge - sh - bh), 7))
        else:
            pts.append((x_st0, y_edge - sh))
            pts.append((x_st0, y_edge - sh - 1.0))
        if br > 1.0:
            pts.extend(sample_quad((x_st1, y_edge - sh - bh), (x_st1, y_edge - sh), (x_st1 + br, y_edge - sh), 7))
        else:
            pts.append((x_st1, y_edge - sh - 1.0))
            pts.append((x_st1, y_edge - sh))
        pts.append((x_r, y_edge - sh))
        pts.append((x_r, y_edge))
    return _poly_path(pts)


def roman_beak(
    x_outer: float, y_edge: float, bar_h: float,
    beak_w: float, drop_h: float,
    side: str = "top", align: str = "right",
) -> skia.Path:
    """
    Signature Flared Triangular Didone Beak (Image 2 T, E, F, L, Z!):
    - Razor-crisp outer vertical/slightly-splayed edge tapering into a sweeping concave inner curve
      flowing tangentially straight into the hairline horizontal bar!
    """
    splay = beak_w * 0.14
    if side == "top":
        y_in = y_edge - bar_h
        y_tip = y_edge - bar_h - drop_h
        if align == "right":
            # Outer-right crisp edge dropping slightly outward-inward -> concave inner curve left into arm
            pts = [
                (x_outer - beak_w * 1.45, y_edge),
                (x_outer, y_edge),
                (x_outer + splay, y_tip),
                (x_outer + splay - max(8.0, bar_h * 0.62), y_tip),
            ]
            pts.extend(sample_cubic(
                (x_outer + splay - max(8.0, bar_h * 0.62), y_tip),
                (x_outer - beak_w * 0.28, y_in - drop_h * 0.25),
                (x_outer - beak_w * 0.72, y_in),
                (x_outer - beak_w * 1.45, y_in),
                9,
            )[1:])
        else:
            pts = [
                (x_outer + beak_w * 1.45, y_edge),
                (x_outer + beak_w * 1.45, y_in),
            ]
            pts.extend(sample_cubic(
                (x_outer + beak_w * 1.45, y_in),
                (x_outer + beak_w * 0.72, y_in),
                (x_outer + beak_w * 0.28, y_in - drop_h * 0.25),
                (x_outer - splay + max(8.0, bar_h * 0.62), y_tip),
                9,
            )[1:])
            pts.extend([
                (x_outer - splay, y_tip),
                (x_outer, y_edge),
            ])
    else:
        y_in = y_edge + bar_h
        y_tip = y_edge + bar_h + drop_h
        if align == "right":
            pts = [
                (x_outer - beak_w * 1.45, y_edge),
                (x_outer - beak_w * 1.45, y_in),
            ]
            pts.extend(sample_cubic(
                (x_outer - beak_w * 1.45, y_in),
                (x_outer - beak_w * 0.72, y_in),
                (x_outer - beak_w * 0.28, y_in + drop_h * 0.25),
                (x_outer + splay - max(8.0, bar_h * 0.62), y_tip),
                9,
            )[1:])
            pts.extend([
                (x_outer + splay, y_tip),
                (x_outer, y_edge),
            ])
        else:
            pts = [
                (x_outer + beak_w * 1.45, y_edge),
                (x_outer, y_edge),
                (x_outer - splay, y_tip),
                (x_outer - splay + max(8.0, bar_h * 0.62), y_tip),
            ]
            pts.extend(sample_cubic(
                (x_outer - splay + max(8.0, bar_h * 0.62), y_tip),
                (x_outer + beak_w * 0.28, y_in + drop_h * 0.25),
                (x_outer + beak_w * 0.72, y_in),
                (x_outer + beak_w * 1.45, y_in),
                9,
            )[1:])
    return _poly_path(pts)


def roman_ring(
    x0: float, y0: float, x1: float, y1: float,
    vw_l: float, vw_r: float, hw_b: float, hw_t: float,
    rx_l: float, rx_r: float, ry_b: float, ry_t: float,
    exp: float = 2.08,
) -> skia.Path:
    """
    True High-Contrast Didone Dual-Contour Ring (outer CW + inner CCW, kWinding):
    - Dramatic vertical thick flanks tapering with silky G2 smoothness into razor-crisp hairline crowns!
    """
    def _pts(ax0, ay0, ax1, ay1, arxl, arxr, aryb, aryt, e):
        w, h = max(0.5, ax1 - ax0), max(0.5, ay1 - ay0)
        rxl = max(0.0, min(arxl, w * 0.48)); rxr = max(0.0, min(arxr, w * 0.48))
        if rxl + rxr > w * 0.96:
            s = (w * 0.96) / (rxl + rxr); rxl *= s; rxr *= s
        ryb = max(0.0, min(aryb, h * 0.48)); ryt = max(0.0, min(aryt, h * 0.48))
        if ryb + ryt > h * 0.96:
            s = (h * 0.96) / (ryb + ryt); ryb *= s; ryt *= s
        out: list[tuple[float, float]] = []
        if rxr > 1.2 and ryt > 1.2:
            out.extend(_super_arc(ax1 - rxr, ay1 - ryt, rxr, ryt, math.pi * 0.5, 0.0, e, 16))
        else:
            out.append((ax1, ay1))
        if rxr > 1.2 and ryb > 1.2:
            out.extend(_super_arc(ax1 - rxr, ay0 + ryb, rxr, ryb, 0.0, -math.pi * 0.5, e, 16))
        else:
            out.append((ax1, ay0))
        if rxl > 1.2 and ryb > 1.2:
            out.extend(_super_arc(ax0 + rxl, ay0 + ryb, rxl, ryb, -math.pi * 0.5, -math.pi, e, 16))
        else:
            out.append((ax0, ay0))
        if rxl > 1.2 and ryt > 1.2:
            out.extend(_super_arc(ax0 + rxl, ay1 - ryt, rxl, ryt, math.pi, math.pi * 0.5, e, 16))
        else:
            out.append((ax0, ay1))
        return _dedup_pts(out)

    outer_pts = _pts(x0, y0, x1, y1, rx_l, rx_r, ry_b, ry_t, exp)
    ix0, iy0, ix1, iy1 = x0 + vw_l, y0 + hw_b, x1 - vw_r, y1 - hw_t
    if ix1 <= ix0 + 2.0 or iy1 <= iy0 + 2.0:
        return _poly_path(outer_pts)
    # Didone inner counter is slightly more rectangular-elliptical (sharp optical vertical axis!)
    irx_l = max(0.0, rx_l - vw_l * 0.70) if rx_l > 1.2 else 0.0
    irx_r = max(0.0, rx_r - vw_r * 0.70) if rx_r > 1.2 else 0.0
    iry_b = max(0.0, ry_b - hw_b * 0.85) if ry_b > 1.2 else 0.0
    iry_t = max(0.0, ry_t - hw_t * 0.85) if ry_t > 1.2 else 0.0
    inner_pts = _pts(ix0, iy0, ix1, iy1, irx_l, irx_r, iry_b, iry_t, max(1.94, exp - 0.14))
    p = skia.Path()
    p.setFillType(skia.PathFillType.kWinding)
    p.addPath(_poly_path(outer_pts))
    p.addPath(_poly_path(list(reversed(inner_pts))))
    return p


def roman_bowl_attached(
    x_join: float, y0: float, x1: float, y1: float,
    vw_r: float, hw_b: float, hw_t: float,
    rx_r: float, ry_b: float, ry_t: float,
    exp: float = 2.08,
) -> skia.Path:
    """
    Seamless open right-facing Didone bowl rooted inside stem core at x_join!
    ZERO duplicate left vertical wall -> ZERO mid-height stem step on B, D, P, R!
    """
    w, h = max(1.0, x1 - x_join), max(1.0, y1 - y0)
    rx = max(0.0, min(rx_r, w * 0.92))
    ry_t_c = max(0.0, min(ry_t, h * 0.48))
    ry_b_c = max(0.0, min(ry_b, h * 0.48))
    if ry_t_c + ry_b_c > h * 0.96:
        s = (h * 0.96) / (ry_t_c + ry_b_c)
        ry_t_c *= s
        ry_b_c *= s

    outer: list[tuple[float, float]] = [(x_join, y1)]
    if rx > 1.2 and ry_t_c > 1.2:
        outer.extend(_super_arc(x1 - rx, y1 - ry_t_c, rx, ry_t_c, math.pi * 0.5, 0.0, exp, 15))
    else:
        outer.append((x1, y1))
    if rx > 1.2 and ry_b_c > 1.2:
        outer.extend(_super_arc(x1 - rx, y0 + ry_b_c, rx, ry_b_c, 0.0, -math.pi * 0.5, exp, 15))
    else:
        outer.append((x1, y0))
    outer.append((x_join, y0))

    ix1, iy0, iy1 = x1 - vw_r, y0 + hw_b, y1 - hw_t
    if ix1 <= x_join + 1.5 or iy1 <= iy0 + 1.5:
        return _poly_path(outer)

    iw, ih = ix1 - x_join, iy1 - iy0
    irx = max(0.0, min(rx - vw_r * 0.70, iw * 0.92)) if rx > 1.2 else 0.0
    iry_b = max(0.0, min(ry_b_c - hw_b * 0.86, ih * 0.48)) if ry_b_c > 1.2 else 0.0
    iry_t = max(0.0, min(ry_t_c - hw_t * 0.86, ih * 0.48)) if ry_t_c > 1.2 else 0.0
    if iry_b + iry_t > ih * 0.96:
        s = (ih * 0.96) / (iry_b + iry_t)
        iry_b *= s
        iry_t *= s

    in_exp = max(1.94, exp - 0.14)
    inner: list[tuple[float, float]] = [(x_join, iy0)]
    if irx > 1.2 and iry_b > 1.2:
        inner.extend(_super_arc(ix1 - irx, iy0 + iry_b, irx, iry_b, -math.pi * 0.5, 0.0, in_exp, 14))
    else:
        inner.append((ix1, iy0))
    if irx > 1.2 and iry_t > 1.2:
        inner.extend(_super_arc(ix1 - irx, iy1 - iry_t, irx, iry_t, 0.0, math.pi * 0.5, in_exp, 14))
    else:
        inner.append((ix1, iy1))
    inner.append((x_join, iy1))
    return _poly_path(outer + inner)


def _circle_poly(cx: float, cy: float, r: float, steps: int = 24) -> skia.Path:
    pts = [(cx + r * math.cos(2.0 * math.pi * i / steps), cy + r * math.sin(2.0 * math.pi * i / steps)) for i in range(steps)]
    return _poly_path(pts)


def _arc_pts(cx: float, cy: float, r: float, a0: float, a1: float, steps: int = 18) -> list[tuple[float, float]]:
    return [
        (cx + r * math.cos(a0 + (a1 - a0) * i / steps), cy + r * math.sin(a0 + (a1 - a0) * i / steps))
        for i in range(steps + 1)
    ]


def _didone_J_hook(x0: float, jy0: float, sx: float, vw: float, y1: float, hw: float) -> skia.Path:
    """
    Single continuous closed-contour Bodoni/Didot J stem + sweeping bottom arch + C1-tangent teardrop ball!
    - ZERO glued lollipop circle, ZERO pinched neck, ZERO downward protrusion below the hook belly!
    - Outer contour flows smoothly from bottom trough up the left wall x0 directly tangent into the ball at 180 deg,
      wraps clockwise around the ball pearl, and flows cleanly back into the inner bottom hairline!
    """
    sx_r = sx + vw
    jH = y1 - jy0
    avail_w = max(hw * 2.4, sx - x0)
    # Refined classical Bodoni pearl radius (clamped safely for narrow & wide slots alike!)
    ball_r = max(hw * 1.08, min(vw * 0.44, avail_w * 0.30, jH * 0.088))
    ball_cx = x0 + ball_r
    hook_rise = max(ball_r * 1.55, min(jH * 0.165, avail_w * 0.56))
    ball_cy = jy0 + hook_rise
    hw_bot = max(hw * 1.02, min(hw * 1.12, hook_rise - ball_r * 0.85))
    # Bottom trough strictly between ball right edge and inner stem
    ball_r_edge = ball_cx + ball_r
    x_trough = max(ball_r_edge + 0.18 * max(4.0, sx - ball_r_edge), ball_cx + 0.46 * (sx - ball_cx))
    r_stem_y = min(jH * 0.38, max(hook_rise * 1.75, avail_w * 0.90))

    # 1. Outer right stem down to curve onset -> bottom trough -> exact left-equator tangent (x0, ball_cy)
    c_out1 = sample_cubic(
        (sx_r, jy0 + r_stem_y),
        (sx_r, jy0 + 0.08 * r_stem_y),
        (x_trough + 0.58 * (sx_r - x_trough), jy0),
        (x_trough, jy0),
        16,
    )
    c_out2 = sample_cubic(
        (x_trough, jy0),
        (x0 + 0.34 * (x_trough - x0), jy0),
        (x0, jy0 + 0.34 * hook_rise),
        (x0, ball_cy),
        14,
    )
    # 2. Clockwise ball arc from 180 deg (left tangent) over top (90 -> 0) to -24 deg (lush teardrop pearl!)
    th_in = math.radians(-24.0)
    arc_ball = _arc_pts(ball_cx, ball_cy, ball_r, math.pi, th_in, steps=20)
    p_in = arc_ball[-1]
    # Exact clockwise tangent at th_in is (sin(th_in), -cos(th_in)); smooth teardrop neck into inner bottom trough!
    dy_neck = max(4.0, p_in[1] - (jy0 + hw_bot))
    c_in1 = sample_cubic(
        p_in,
        (p_in[0] + math.sin(th_in) * (0.42 * dy_neck), p_in[1] - math.cos(th_in) * (0.42 * dy_neck)),
        (ball_r_edge + 0.18 * (x_trough - ball_r_edge), jy0 + hw_bot),
        (x_trough, jy0 + hw_bot),
        14,
    )
    # 3. Inner trough sweeping right & up into inner vertical stem
    c_in2 = sample_cubic(
        (x_trough, jy0 + hw_bot),
        (x_trough + 0.54 * (sx - x_trough), jy0 + hw_bot),
        (sx, jy0 + hw_bot + 0.18 * (r_stem_y - hw_bot)),
        (sx, jy0 + r_stem_y),
        16,
    )
    poly = [(sx_r, y1)] + c_out1 + c_out2[1:] + arc_ball[1:] + c_in1[1:] + c_in2[1:] + [(sx, y1)]
    return _poly_path(poly)


def _super_pt_r(cx: float, cy: float, a: float, b: float, th: float, exp: float) -> tuple[float, float]:
    c, s = math.cos(th), math.sin(th)
    p = 2.0 / exp
    x = cx + a * (1.0 if c >= 0 else -1.0) * (abs(c) ** p)
    y = cy + b * (1.0 if s >= 0 else -1.0) * (abs(s) ** p)
    return x, y


def _super_tan_cw_r(a: float, b: float, th: float, exp: float) -> tuple[float, float]:
    c, s = math.cos(th), math.sin(th)
    p = 2.0 / exp
    dx = a * p * (max(1e-7, abs(c)) ** (p - 1.0)) * s
    dy = -b * p * (max(1e-7, abs(s)) ** (p - 1.0)) * c
    L = max(1e-7, math.hypot(dx, dy))
    return dx / L, dy / L


def _didone_6_arch(x0: float, x1: float, y_join: float, y_top: float, vw: float, hw: float, ball_r: float, by1_bowl: float = 0.0, style: str = "ball_slim") -> skia.Path:
    """
    Broad Stadium-Cap Concentric Didone Arch for Digit 6 (mirrored 180° for 9):
    - Uses exact roman_ring geometry: left superellipse quadrant (rx, ry) + horizontal crown bridge [x0+rx, x1-rx]
      + right superellipse quadrant (rx, ry) -> 100% matched fullness to digit 0, 8, and 6/9's own bowl!
    - ZERO pointy hump in wide num_q (1969), ZERO pointy tip in narrow num_d3 (909), ZERO crookedness!
    - True concentric Didone inner contour -> 100% natural smooth thick->thin->thick stroke modulation!
    """
    W = x1 - x0
    aH = y_top - y_join
    ar = W / max(1.0, aH / 0.72)

    rx_o = min(W * 0.45, aH * 0.50)
    ry_o = min(aH * 0.70, W * 0.48)
    cx_l = x0 + rx_o
    cx_r = x1 - rx_o
    cy_c = y_top - ry_o

    exp_o, exp_i = 2.12, 2.00
    hw_top = hw * 1.06
    rx_il = max(2.0, rx_o - vw * 0.88)
    ry_i = max(2.0, ry_o - hw_top)
    ix_l = x0 + vw

    if style == "open_concentric":
        th_end = math.radians(26.0 if ar < 0.38 else (32.0 if ar < 0.78 else 36.0))
        outer = [(x0, y_join)]
        if cy_c > y_join + 1.0:
            outer.append((x0, cy_c))
        for i in range(1, 19):
            th = math.pi + (math.pi * 0.5 - math.pi) * i / 18.0
            outer.append(_super_pt_r(cx_l, cy_c, rx_o, ry_o, th, exp_o))
        if cx_r > cx_l + 0.5:
            outer.append((cx_r, y_top))
        for i in range(1, 19):
            th = math.pi * 0.5 + (th_end - math.pi * 0.5) * i / 18.0
            outer.append(_super_pt_r(cx_r, cy_c, rx_o, ry_o, th, exp_o))

        vw_r = min(vw * 0.76, rx_o * 0.75)
        rx_ir = max(2.0, rx_o - vw_r * 0.88)
        ix_r_center = (x1 - vw_r) - rx_ir
        inner_r = [_super_pt_r(ix_r_center, cy_c, rx_ir, ry_i, th_end + (math.pi * 0.5 - th_end) * i / 18.0, exp_i) for i in range(19)]
        ix_l_center = ix_l + rx_il
        inner_l = [_super_pt_r(ix_l_center, cy_c, rx_il, ry_i, math.pi * 0.5 + (math.pi - math.pi * 0.5) * i / 18.0, exp_i) for i in range(19)]

        poly = outer + inner_r + inner_l
        if cy_c > y_join + 1.0:
            poly.append((ix_l, y_join))
        return _poly_path(poly)

    ball_scale = 1.00 if style == "ball_full" else 0.78
    deg_end = 18.0 if ar < 0.38 else (24.0 if ar < 0.78 else 28.0)
    th_end = math.radians(deg_end)
    r_b = max(hw * 0.82, min(ball_r * 0.74 * ball_scale, W * 0.125 * ball_scale, ry_o * 0.28))

    if by1_bowl > 0.0:
        min_gap = max(22.0, aH * 0.15)
        for d in range(int(deg_end), 52):
            th_try = math.radians(float(d))
            px, py = _super_pt_r(cx_r, cy_c, rx_o, ry_o, th_try, exp_o)
            tx, ty = _super_tan_cw_r(rx_o, ry_o, th_try, exp_o)
            cy_try = py - tx * r_b
            if cy_try - r_b >= by1_bowl + min_gap:
                th_end = th_try
                break

    outer = [(x0, y_join)]
    if cy_c > y_join + 1.0:
        outer.append((x0, cy_c))
    for i in range(1, 19):
        th = math.pi + (math.pi * 0.5 - math.pi) * i / 18.0
        outer.append(_super_pt_r(cx_l, cy_c, rx_o, ry_o, th, exp_o))
    if cx_r > cx_l + 0.5:
        outer.append((cx_r, y_top))
    for i in range(1, 19):
        th = math.pi * 0.5 + (th_end - math.pi * 0.5) * i / 18.0
        outer.append(_super_pt_r(cx_r, cy_c, rx_o, ry_o, th, exp_o))

    p_t = outer[-1]
    tx, ty = _super_tan_cw_r(rx_o, ry_o, th_end, exp_o)
    nx, ny = ty, -tx
    cx_b = p_t[0] + nx * r_b
    cy_b = p_t[1] + ny * r_b

    ang0 = math.atan2(p_t[1] - cy_b, p_t[0] - cx_b)
    wrap = 182.0 if style == "ball_full" else 180.0
    ang1 = ang0 - math.radians(wrap)
    arc_b = [
        (cx_b + r_b * math.cos(ang0 + (ang1 - ang0) * i / 20),
         cy_b + r_b * math.sin(ang0 + (ang1 - ang0) * i / 20))
        for i in range(21)
    ]
    p_in = arc_b[-1]
    tx_in, ty_in = math.sin(ang1), -math.cos(ang1)

    y_ic = y_top - hw_top
    ix_l_center = ix_l + rx_il
    x_ir_top = max(ix_l_center, min(cx_r, p_in[0] - max(8.0, 0.35 * (p_in[0] - ix_l_center))))
    p_ic_r = (x_ir_top, y_ic)

    dx_n = max(4.0, p_in[0] - p_ic_r[0])
    dy_n = max(3.0, p_ic_r[1] - p_in[1])
    t_step = min((0.56 * dy_n) / max(0.35, ty_in), 0.72 * dx_n / max(0.25, abs(tx_in)) if abs(tx_in) > 0.1 else 9999.0)
    cp1 = (max(p_ic_r[0] + 0.15 * dx_n, p_in[0] + tx_in * t_step), min(y_ic, p_in[1] + ty_in * t_step))
    cp2 = (p_ic_r[0] + 0.56 * dx_n, y_ic)

    inner_r = sample_cubic(p_in, cp1, cp2, p_ic_r, 18)
    inner_l = [_super_pt_r(ix_l_center, cy_c, rx_il, ry_i, math.pi * 0.5 + (math.pi - math.pi * 0.5) * i / 18.0, exp_i) for i in range(19)]

    poly = outer + arc_b[1:] + inner_r[1:] + inner_l
    if cy_c > y_join + 1.0:
        poly.append((ix_l, y_join))
    return _poly_path(poly)


def _mirror_path_180(path: skia.Path, mx: float, my: float) -> skia.Path:
    m = skia.Matrix()
    m.setAll(-1.0, 0.0, 2.0 * mx, 0.0, -1.0, 2.0 * my, 0.0, 0.0, 1.0)
    out = skia.Path(path)
    out.transform(m)
    return out


def draw_didone_S(x0: float, y0: float, x1: float, y1: float, vw: float, hw: float) -> skia.Path:
    """
    Luxury High-Contrast Didone S:
    - Dramatic lush central spine, razor-delicate horizontal arches, crisp Didone vertical beaks!
    """
    L, R = x0 + 0.50 * vw, x1 - 0.50 * vw
    B, T = y0 + 0.52 * hw, y1 - 0.52 * hw
    W, H = max(6.0, R - L), max(6.0, T - B)
    MX = 0.5 * (L + R)
    Lu = L + 0.055 * W
    Ru = R - 0.045 * W
    mid_y = B + 0.525 * H
    pts = (
        sample_cubic((Ru, T - 0.17 * H), (Ru, T), (MX + 0.24 * W, T), (MX - 0.01 * W, T), 12)[:-1]
        + sample_cubic((MX - 0.01 * W, T), (Lu + 0.14 * W, T), (Lu, T - 0.06 * H), (Lu, B + 0.74 * H), 14)[:-1]
        + sample_cubic((Lu, B + 0.74 * H), (Lu, B + 0.58 * H), (MX - 0.12 * W, mid_y + 0.03 * H), (MX, mid_y), 14)[:-1]
        + sample_cubic((MX, mid_y), (MX + 0.14 * W, mid_y - 0.03 * H), (R, B + 0.43 * H), (R, B + 0.26 * H), 14)[:-1]
        + sample_cubic((R, B + 0.26 * H), (R, B + 0.05 * H), (R - 0.16 * W, B), (MX + 0.01 * W, B), 14)[:-1]
        + sample_cubic((MX + 0.01 * W, B), (L + 0.22 * W, B), (L, B + 0.02 * H), (L, B + 0.18 * H), 12)
    )
    n = len(pts)
    scales = []
    for i in range(n):
        t = i / (n - 1)
        spine = 0.34 * math.exp(-((t - 0.50) / 0.17) ** 2)
        scales.append(0.92 + spine)
    s_rib = clip_box(smooth_ribbon(pts, hw * 1.06, vw * 1.02, width_scales=scales, cap_start="horizontal", cap_end="horizontal"), x0 - 20, y0, x1 + 20, y1)
    # Crisp Didone terminal serifs seamlessly tangent to S's outer flanks (ZERO outer notch!)
    bk_t = _poly_path([
        (Ru + 0.50 * vw, y1), (Ru + 0.50 * vw, T - 0.20 * H),
        (Ru + 0.50 * vw - hw * 0.98, T - 0.20 * H), (Ru, T - 0.02 * H),
    ])
    bk_b = _poly_path([
        (L - 0.50 * vw, y0), (L - 0.50 * vw, B + 0.20 * H),
        (L - 0.50 * vw + hw * 0.98, B + 0.20 * H), (L, B + 0.02 * H),
    ])
    return clip_box(union_paths([s_rib, bk_t, bk_b]), x0 - 20, y0, x1 + 20, y1)


def draw_didone_ampersand(wb: float) -> skia.Path:
    """High-Contrast Didone Ampersand (`&`) with generous upper counter & crisp flush Didot hairline terminal serifs."""
    hw_e = 24.0 * (0.75 + 0.25 * wb)
    vw_e = 78.0 * wb
    pts = (
        sample_cubic((734, -38), (578, 126), (396, 315), (262, 515), 18)[:-1]
        + sample_cubic((262, 515), (206, 604), (218, 770), (382, 770), 16)[:-1]
        + sample_cubic((382, 770), (522, 770), (540, 636), (482, 534), 16)[:-1]
        + sample_cubic((482, 534), (420, 434), (138, 368), (138, 178), 20)[:-1]
        + sample_cubic((138, 178), (138, -22), (346, -48), (492, 46), 18)[:-1]
        + sample_cubic((492, 46), (594, 112), (664, 226), (694, 344), 16)
    )
    n = len(pts)
    scales = [0.98 - 0.12 * math.exp(-((i / (n - 1) - 0.50) / 0.12) ** 2) for i in range(n)]
    body = clip_box(smooth_ribbon(pts, hw_e, vw_e, width_scales=scales, cap_start="horizontal", cap_end="horizontal"), 60.0, -38.0, 820.0, 800.0)
    sh = max(16.0, hw_e * 0.90)
    s_arm = rect_path(624.0, 344.0 - sh, 760.0, 344.0)
    s_foot = rect_path(662.0, -38.0, 778.0, -38.0 + sh)
    return union_paths([body, s_arm, s_foot])


def draw_didone_at(wb: float) -> skia.Path:
    """True High-Contrast Didone `@` (thick vertical outer flanks, hairline crowns, seamless inner `a`)."""
    w_adj = 1.0 + 0.80 * (wb - 1.0)
    hw_a = 21.0 * (0.75 + 0.25 * w_adj)
    vw_a = 60.0 * w_adj
    inner = (
        sample_cubic((598, 496), (546, 590), (334, 594), (276, 434), 16)[:-1]
        + sample_cubic((276, 434), (234, 314), (294, 178), (434, 178), 16)[:-1]
        + sample_cubic((434, 178), (534, 178), (580, 272), (595, 366), 12)
    )
    outer = (
        sample_cubic((602, 542), (596, 412), (578, 266), (602, 212), 14)[:-1]
        + sample_cubic((602, 212), (634, 152), (776, 188), (792, 386), 16)[:-1]
        + sample_cubic((792, 386), (808, 662), (642, 778), (452, 778), 18)[:-1]
        + sample_cubic((452, 778), (212, 778), (98, 608), (98, 372), 18)[:-1]
        + sample_cubic((98, 372), (98, 104), (272, -44), (506, -44), 18)[:-1]
        + sample_cubic((506, -44), (622, -44), (696, -12), (748, 22), 10)
    )
    n_out = len(outer)
    sc_out = [1.0 - 0.35 * max(0.0, (i / (n_out - 1) - 0.88) / 0.12) for i in range(n_out)]
    return union_paths([
        smooth_ribbon(inner, hw_a, vw_a * 0.96, cap_start="flat", cap_end="flat"),
        smooth_ribbon(outer, hw_a * 0.96, vw_a, width_scales=sc_out, cap_start="horizontal", cap_end="flat"),
    ])


def _didone_comma_path(cx: float, cy: float, r: float, tail_dx: float, tail_dy: float, flip: bool = False) -> skia.Path:
    """TRUE single-closed-contour Bodoni/Didot pearl-crescent comma/apostrophe (ZERO glued circle bump!)."""
    a_out = math.radians(-4.0)
    arc_pearl = _arc_pts(cx, cy, r, a_out, math.radians(276.0), steps=28)
    p_out = arc_pearl[0]
    p_in = arc_pearl[-1]
    tip = (cx - tail_dx, cy - tail_dy)
    c_in = sample_cubic(
        p_in,
        (p_in[0] + 0.04 * r, p_in[1] - 0.45 * tail_dy),
        (tip[0] + 0.56 * tail_dx, tip[1] + 0.24 * tail_dy),
        tip,
        16,
    )
    t_arr_x, t_arr_y = -math.sin(a_out), math.cos(a_out)
    ctrl_out_2 = (p_out[0] - t_arr_x * (0.48 * tail_dy), p_out[1] - t_arr_y * (0.48 * tail_dy))
    ctrl_out_1 = (tip[0] + 0.78 * tail_dx, tip[1] + 0.14 * tail_dy)
    c_out = sample_cubic(tip, ctrl_out_1, ctrl_out_2, p_out, 18)
    pts = arc_pearl + c_in[1:] + c_out[1:-1]
    p = _poly_path(pts)
    if flip:
        my = 0.5 * ((cy + r) + tip[1])
        m = skia.Matrix()
        m.setAll(-1.0, 0.0, 2.0 * cx, 0.0, -1.0, 2.0 * my, 0.0, 0.0, 1.0)
        p.transform(m)
    return p


def _didone_teardrop_club(cx: float, y_top: float, y_bot: float, rx_top: float, ry_top: float, half_bot: float) -> skia.Path:
    """Classical Bodoni/Didot sculpted teardrop club (for `!`, `"`, and tilted `` ` ``)."""
    cy_t = y_top - ry_top
    top_arc = [
        (cx + rx_top * math.cos(math.pi * i / 20), cy_t + ry_top * math.sin(math.pi * i / 20))
        for i in range(21)
    ]
    H_t = cy_t - y_bot
    left_c = sample_cubic(
        (cx - rx_top, cy_t),
        (cx - rx_top, cy_t - 0.34 * H_t),
        (cx - half_bot - 0.18 * (rx_top - half_bot), y_bot + 0.32 * H_t),
        (cx - half_bot, y_bot),
        16,
    )
    right_c = sample_cubic(
        (cx + half_bot, y_bot),
        (cx + half_bot + 0.18 * (rx_top - half_bot), y_bot + 0.32 * H_t),
        (cx + rx_top, cy_t - 0.34 * H_t),
        (cx + rx_top, cy_t),
        16,
    )
    return _poly_path(top_arc + left_c[1:] + right_c[1:-1])


def _didone_question_mark(wb: float) -> skia.Path:
    """Museum-grade Bodoni/Didot Question Mark: single closed contour with C1 teardrop ball & G2 stem!"""
    hw_c = 23.0 * (0.75 + 0.25 * wb)
    vw_r = 84.0 * wb
    st_w = 25.0 * (0.75 + 0.25 * wb)
    st_w_mid = 33.0 * (0.75 + 0.25 * wb)
    r_b = 43.0 * math.sqrt(wb)
    x_left, x_right = 104.0, 436.0
    y_top, cx_st, y_stem_bot = 776.0, 250.0, 198.0
    ball_cx, ball_cy = x_left + r_b, 620.0
    x_crown, y_belly = 258.0, 610.0

    c_out1 = sample_cubic((x_left, ball_cy), (x_left, y_top - 48.0), (x_left + 58.0, y_top), (x_crown, y_top), 16)
    c_out2 = sample_cubic((x_crown, y_top), (x_right - 50.0, y_top), (x_right, y_top - 52.0), (x_right, y_belly), 16)
    c_out3 = sample_cubic((x_right, y_belly), (x_right, 472.0), (cx_st + 0.5 * st_w_mid, 456.0), (cx_st + 0.5 * st_w_mid, 326.0), 18)
    c_out4 = sample_cubic((cx_st + 0.5 * st_w_mid, 326.0), (cx_st + 0.5 * st_w_mid, 275.0), (cx_st + 0.5 * st_w, 240.0), (cx_st + 0.5 * st_w, y_stem_bot), 8)
    c_in4 = sample_cubic((cx_st - 0.5 * st_w, y_stem_bot), (cx_st - 0.5 * st_w, 240.0), (cx_st - 0.5 * st_w_mid, 275.0), (cx_st - 0.5 * st_w_mid, 332.0), 8)
    x_in_r = x_right - vw_r
    c_in3 = sample_cubic((cx_st - 0.5 * st_w_mid, 332.0), (cx_st - 0.5 * st_w_mid, 466.0), (x_in_r, 488.0), (x_in_r, y_belly + 6.0), 18)
    c_in2 = sample_cubic((x_in_r, y_belly + 6.0), (x_in_r, y_top - hw_c - 42.0), (x_in_r - 36.0, y_top - hw_c), (x_crown, y_top - hw_c), 16)
    th_in = math.radians(24.0)
    arc_ball = _arc_pts(ball_cx, ball_cy, r_b, th_in, -math.pi, steps=20)
    p_in = arc_ball[0]
    dy_neck = max(8.0, (y_top - hw_c) - p_in[1])
    c_in1 = sample_cubic(
        (x_crown, y_top - hw_c),
        (ball_cx + r_b + 0.16 * max(8.0, x_crown - (ball_cx + r_b)), y_top - hw_c),
        (p_in[0] - math.sin(th_in) * (0.42 * dy_neck), p_in[1] + math.cos(th_in) * (0.42 * dy_neck)),
        p_in,
        14,
    )
    poly = c_out1 + c_out2[1:] + c_out3[1:] + c_out4[1:] + c_in4 + c_in3[1:] + c_in2[1:] + c_in1[1:] + arc_ball[1:-1]
    r_dot = 47.0 * math.sqrt(wb)
    return union_paths([_poly_path(poly), _circle_poly(cx_st, -38.0 + r_dot + 2.0, r_dot, 24)])


def draw_didone_asterisk(wb: float) -> skia.Path:
    """Classical 6-petal Didone flared teardrop asterisk."""
    cx, cy = 295.0, 558.0
    r_outer = 160.0
    r_tip = 25.0 * math.sqrt(wb)
    r_core = 13.0 * wb
    parts = []
    for k in range(6):
        ang = math.pi / 2 + k * math.pi / 3
        ux, uy = math.cos(ang), math.sin(ang)
        nx, ny = -uy, ux
        tx, ty = cx + (r_outer - r_tip) * ux, cy + (r_outer - r_tip) * uy
        parts.append(_poly_path([
            (cx + r_core * nx, cy + r_core * ny),
            (tx + r_tip * 0.92 * nx, ty + r_tip * 0.92 * ny),
            (tx - r_tip * 0.92 * nx, ty - r_tip * 0.92 * ny),
            (cx - r_core * nx, cy - r_core * ny),
        ]))
        parts.append(_circle_poly(tx, ty, r_tip, 16))
    parts.append(_circle_poly(cx, cy, r_core * 1.3, 14))
    return union_paths(parts)


# ---------------------------------------------------------------------------
# Optical High-Contrast Didone Weight Calculator (Vogue Magazine Display!)
# ---------------------------------------------------------------------------

def calc_roman_weights(x0: float, y0: float, x1: float, y1: float, role: str = "normal") -> tuple[float, float]:
    w = max(40.0, x1 - x0)
    h = max(40.0, y1 - y0)
    min_dim = min(w, h)
    eff = 0.55 * math.sqrt(w * h) + 0.45 * min_dim

    if role == "enclosure":
        return 26.0, 80.0

    t = max(0.0, min(1.0, (eff - 190.0) / 590.0))
    vw = 43.0 + 57.0 * (t ** 0.80)
    hw = 21.5 + 10.5 * (t ** 0.72)  # Crisp Didone hairline floor that survives <=38px body screens!

    vw = min(vw, w * 0.275)
    hw = min(hw, h * 0.140)
    hw = min(hw, vw / 1.92)
    return max(20.5, hw), max(31.0, vw)


_ROMAN_MAX_ASPECT = {
    "I": 1.12, "J": 1.40, "P": 1.50, "B": 1.50, "R": 1.55, "F": 1.60,
    "O": 1.65, "Q": 1.60, "C": 1.65, "G": 1.60, "S": 1.18, "U": 1.60,
    "A": 1.80, "V": 1.80, "X": 1.80, "Y": 1.80, "Z": 1.85,
}


# ---------------------------------------------------------------------------
# 26 Tsquare Roman High-Contrast Didone Editorial Latin Letters
# ---------------------------------------------------------------------------

def draw_letter(ch: str, box: tuple[float, float, float, float], weight_boost: float = 1.0, bar_frac: float | None = None, join_frac: float | None = None, keystone: bool = False, ref_box: tuple[float, float, float, float] | None = None) -> skia.Path:
    ch = ch.upper()
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    max_ar = _ROMAN_MAX_ASPECT.get(ch)
    if max_ar is not None and bh > 1 and (bw / bh) > max_ar:
        adj_w = 0.22 * bw + 0.78 * (bh * max_ar)
        mid_x = 0.5 * (x0 + x1)
        x0, x1 = mid_x - 0.5 * adj_w, mid_x + 0.5 * adj_w

    if ch == "S" and bh > 540 and 0.86 < (x1 - x0) / bh < 1.25:
        target_w = bh * 0.84
        mid_x = 0.5 * (x0 + x1)
        x0, x1 = mid_x - 0.5 * target_w, mid_x + 0.5 * target_w

    if ch == "I" and ref_box is not None:
        w_ref = max(40.0, ref_box[2] - ref_box[0])
        h_ref = max(40.0, ref_box[3] - ref_box[1])
        hw, vw = calc_roman_weights(ref_box[0], ref_box[1], ref_box[2], ref_box[3])
    elif ch == "I" and (x1 - x0) < (y1 - y0) * 0.38:
        w_ref = max(x1 - x0, (y1 - y0) * 0.36)
        h_ref = y1 - y0
        hw, vw = calc_roman_weights(0.0, y0, w_ref, y1)
    else:
        w_ref = x1 - x0
        h_ref = y1 - y0
        hw, vw = calc_roman_weights(x0, y0, x1, y1)
    max_vw_r = 0.360 if weight_boost > 1.38 else (0.305 if weight_boost > 1.20 else 0.275)
    max_hw_r = 0.215 if weight_boost > 1.38 else (0.165 if weight_boost > 1.20 else 0.145)
    hw_scale = (0.52 + 0.48 * weight_boost) if weight_boost > 1.38 else (0.75 + 0.25 * weight_boost)
    hw = min(hw * hw_scale, max(15.5, h_ref * max_hw_r))
    vw = min(vw * weight_boost, max(28.0, w_ref * max_vw_r))
    if ch == "I":
        vw = min(vw, (x1 - x0) * 0.56)
    hw = min(hw, vw / (1.75 if weight_boost > 1.38 else 1.95))

    W = max(8.0, x1 - x0)
    H = max(8.0, y1 - y0)
    MX = 0.5 * (x0 + x1)
    MY = 0.5 * (y0 + y1)
    ovs_r = min(14.0, H * 0.017)
    ovs_p = min(9.5, H * 0.012)

    # Signature razor-crisp Didone hairline serif metrics!
    sh = max(13.0, min(hw * 0.92, H * 0.095))
    ext = min(vw * 0.68, W * 0.155)
    ext_in = min(vw * 0.56, W * 0.125)
    bh_br = min(sh * 1.25, H * 0.075)
    thin_d = max(hw * 1.18, vw * 0.36)  # Classical Didone thin upstroke width!
    parts: list[skia.Path] = []

    if ch == "A":
        # Classical Roman A (Image 2 LAZY!): THIN left upstroke, THICK right downstroke, crisp hairline crossbar & feet!
        y_top = y1 + ovs_p
        H_a = y_top - y0
        ax0, ax1 = x0 + ext * 0.65, x1 - ext * 0.65
        aW = max(vw * 2.2, ax1 - ax0)
        apex_w = min(vw * 0.72, aW * 0.18)
        dx_leg = (MX - 0.5 * apex_w) - ax0
        w_l = max(thin_d, horiz_slice_w(dx_leg, H_a, thin_d * 0.96, aW * 0.22))
        w_r = max(vw * 0.92, horiz_slice_w(dx_leg, H_a, vw * 0.96, aW * 0.36))
        leg_l = _poly_path([(MX - 0.5 * apex_w, y_top), (MX - 0.5 * apex_w + w_l, y_top), (ax0 + w_l, y0), (ax0, y0)])
        leg_r = _poly_path([(MX + 0.5 * apex_w - w_r, y_top), (MX + 0.5 * apex_w, y_top), (ax1, y0), (ax1 - w_r, y0)])
        leg_l = clip_left_of(leg_l, (MX + 0.5 * apex_w, y_top), (ax1, y0), y0 - 20, y_top + 20, x0 - 80)
        leg_r = clip_right_of(leg_r, (MX - 0.5 * apex_w, y_top), (ax0, y0), y0 - 20, y_top + 20, x1 + 80)
        parts.append(clip_box(leg_l, x0, y0, x1, y_top))
        parts.append(clip_box(leg_r, x0, y0, x1, y_top))
        in_gap = max(0.0, (ax1 - w_r) - (ax0 + w_l))
        in_e = 0.0 if keystone else min(ext_in * 0.78, in_gap * 0.38)
        # Authentic Didot unbracketed hairline foot serifs on diagonal legs (ZERO stray bracket spikes!)
        parts.append(roman_serif(ax0, ax0 + w_l, y0, sh, ext * 0.65, in_e, side="bot", bracket_h=0.0))
        parts.append(roman_serif(ax1 - w_r, ax1, y0, sh, in_e, ext * 0.65, side="bot", bracket_h=0.0))
        bar_y0 = y0 + (bar_frac if bar_frac is not None else 0.28) * H
        t_bar = (bar_y0 + 0.5 * hw - y0) / H_a
        bx_l = ax0 + t_bar * dx_leg + w_l * 0.35
        bx_r = ax1 - t_bar * dx_leg - w_r * 0.35
        parts.append(rect_path(bx_l, bar_y0, bx_r, bar_y0 + hw * 0.96))

    elif ch == "B":
        # High-contrast Didone B (Image 2 BROWN!): thick straight stem + zero-seam high-contrast bowls + hairline serifs!
        sx = x0 + ext * 0.68
        x_join = sx + 0.50 * vw
        mid_y = y0 + 0.53 * H
        hw_m = hw * 0.96
        u_y0, l_y1 = mid_y - 0.50 * hw_m, mid_y + 0.50 * hw_m
        ux1 = x1 - 0.06 * W
        uh, lh = y1 - u_y0, l_y1 - y0
        parts.append(rect_path(sx, y0, sx + vw, y1))
        parts.append(roman_serif(sx, sx + vw, y1, sh, ext * 0.68, 0.0, side="top", bracket_h=bh_br))
        parts.append(roman_serif(sx, sx + vw, y0, sh, ext * 0.68, 0.0, side="bot", bracket_h=bh_br))
        parts.append(roman_bowl_attached(x_join, u_y0, ux1, y1, vw * 0.94, hw_m, hw * 1.02, min((ux1 - sx) * 0.56, uh * 0.49), uh * 0.49, uh * 0.49, exp=2.08))
        parts.append(roman_bowl_attached(x_join, y0, x1, l_y1, vw * 1.02, hw * 1.04, hw_m, min((x1 - sx) * 0.56, lh * 0.49), lh * 0.49, lh * 0.49, exp=2.08))

    elif ch == "C":
        cy0, cy1 = y0 - ovs_r, y1 + ovs_r
        cH = cy1 - cy0
        rx, ry = min(W * 0.47, cH * 0.45), min(cH * 0.45, W * 0.48)
        ring = roman_ring(x0, cy0, x1, cy1, vw * 1.04, vw * 0.86, hw * 1.05, hw * 1.05, rx, rx, ry, ry, exp=2.08)
        cut_top = cy1 - max(hw * 1.40, min(ry * 0.80, cH * 0.30))
        cut_bot = cy0 + max(hw * 1.30, min(ry * 0.78, cH * 0.28))
        if cut_top <= cut_bot + 10.0:
            cut_top, cut_bot = MY + 0.14 * cH, MY - 0.14 * cH
        ring = diff_path(ring, rect_path(MX + 0.04 * W, cut_bot, x1 + 40.0, cut_top))
        parts.append(ring)
        # Classical Didone vertical beak on upper-right C terminal!
        bk_t = _poly_path([
            (x1, cy1 - ry * 0.14), (x1, cut_top - hw * 0.12),
            (x1 - max(hw * 1.05, vw * 0.36), cut_top - hw * 0.12),
            (x1 - vw * 0.78, cy1 - ry * 0.14),
        ])
        parts.append(clip_box(bk_t, x0, cut_top - hw * 0.14, x1, cy1))

    elif ch == "D":
        # High-contrast Didone D (Image 2 DOG!): thick left stem + hairline top/bottom sweeping into thick right arch!
        sx = x0 + ext * 0.68
        x_join = sx + 0.50 * vw
        rx_r, ry = min((x1 - sx) * 0.60, H * 0.47), min(H * 0.46, (x1 - sx) * 0.56)
        parts.append(rect_path(sx, y0, sx + vw, y1))
        parts.append(roman_serif(sx, sx + vw, y1, sh, ext * 0.68, 0.0, side="top", bracket_h=bh_br))
        parts.append(roman_serif(sx, sx + vw, y0, sh, ext * 0.68, 0.0, side="bot", bracket_h=bh_br))
        parts.append(roman_bowl_attached(x_join, y0, x1, y1, vw * 1.04, hw * 1.04, hw * 1.04, rx_r, ry, ry, exp=2.08))

    elif ch == "E":
        # Crisp Didone E (Image 2 THE / OVER!): thick stem + hairline bars + dramatic flared triangular beaks!
        sx = x0 + ext * 0.68
        parts.append(rect_path(sx, y0, sx + vw, y1))
        parts.append(roman_serif(sx, sx + vw, y1, sh, ext * 0.68, 0.0, side="top", bracket_h=bh_br))
        parts.append(roman_serif(sx, sx + vw, y0, sh, ext * 0.68, 0.0, side="bot", bracket_h=bh_br))
        parts.append(rect_path(sx, y1 - hw * 1.04, x1, y1))
        drop_e = min(hw * 2.55, H * 0.18)
        beak_w = min(vw * 0.92, W * 0.24)
        parts.append(roman_beak(x1, y1, hw * 1.04, beak_w, drop_e, side="top", align="right"))
        mid_y = y0 + 0.51 * H
        mx_r = x1 - 0.13 * W
        parts.append(rect_path(sx + 0.2 * vw, mid_y - 0.48 * hw, mx_r, mid_y + 0.48 * hw))
        # Refined symmetric Didone cross-serif on E's middle arm!
        mh_e = min(hw * 1.12, H * 0.072)
        parts.append(roman_serif(mx_r - hw * 0.92, mx_r, mid_y + 0.48 * hw + mh_e, hw * 0.92, 0.0, 0.0, side="top", bracket_h=0.0))
        parts.append(rect_path(mx_r - hw * 0.92, mid_y - 0.48 * hw - mh_e, mx_r, mid_y + 0.48 * hw + mh_e))
        parts.append(rect_path(sx, y0, x1, y0 + hw * 1.04))
        parts.append(roman_beak(x1, y0, hw * 1.04, beak_w, drop_e * 1.08, side="bot", align="right"))

    elif ch == "F":
        sx = x0 + ext * 0.72
        parts.append(rect_path(sx, y0, sx + vw, y1))
        parts.append(roman_serif(sx, sx + vw, y1, sh, ext * 0.72, 0.0, side="top", bracket_h=bh_br))
        parts.append(roman_serif(sx, sx + vw, y0, sh, ext * 0.72, min(ext_in * 1.05, W * 0.16), side="bot", bracket_h=bh_br))
        parts.append(rect_path(sx, y1 - hw * 1.04, x1, y1))
        drop_f = min(hw * 2.65, H * 0.19)
        beak_w = min(vw * 0.92, W * 0.24)
        parts.append(roman_beak(x1, y1, hw * 1.04, beak_w, drop_f, side="top", align="right"))
        mid_y = y0 + 0.50 * H
        mx_r = x1 - 0.14 * W
        parts.append(rect_path(sx + 0.2 * vw, mid_y - 0.48 * hw, mx_r, mid_y + 0.48 * hw))
        mh_f = min(hw * 1.12, H * 0.072)
        parts.append(rect_path(mx_r - hw * 0.92, mid_y - 0.48 * hw - mh_f, mx_r, mid_y + 0.48 * hw + mh_f))

    elif ch == "G":
        # Luxury Didone G (Image 2 DOG!): dramatic thin-to-thick bowl + crisp hairline top spur & horizontal crossbar!
        gy0, gy1 = y0 - ovs_r, y1 + ovs_r
        gH = gy1 - gy0
        rx, ry = min(W * 0.47, gH * 0.45), min(gH * 0.45, W * 0.48)
        ring = roman_ring(x0, gy0, x1, gy1, vw * 1.04, vw * 0.94, hw * 1.06, hw * 1.05, rx, rx, ry, ry, exp=2.08)
        mid_y = gy0 + 0.46 * gH
        cut_top = gy1 - max(hw * 1.40, min(ry * 0.78, gH * 0.29))
        cut_bot = mid_y + 0.50 * hw
        if cut_top > cut_bot + 4.0:
            ring = diff_path(ring, rect_path(MX + 0.04 * W, cut_bot, x1 + 40.0, cut_top))
        else:
            ring = diff_path(ring, rect_path(MX + 0.04 * W, mid_y + 0.25 * hw, x1 + 40.0, gy1 - hw * 1.15))
        parts.append(ring)
        # Upper Didone vertical beak
        bk_t = _poly_path([
            (x1, gy1 - ry * 0.14), (x1, cut_top - hw * 0.10),
            (x1 - max(hw * 1.05, vw * 0.36), cut_top - hw * 0.10),
            (x1 - vw * 0.78, gy1 - ry * 0.14),
        ])
        parts.append(clip_box(bk_t, x0, cut_top - hw * 0.12, x1, gy1))
        # Flush Roman horizontal crossbar with crisp bilateral serif cap!
        parts.append(roman_serif(x1 - vw * 0.94, x1, mid_y + 0.50 * hw, sh, min(W * 0.34, ext * 1.5), min(ext * 0.30, W * 0.05), side="top", bracket_h=bh_br * 0.75))

    elif ch == "H":
        # Classic Didone H (Image 2 THE!): twin proud thick verticals + razor-crisp hairline crossbar + bracketed serifs!
        sx_l = x0 + ext * 0.68
        sx_r = x1 - ext * 0.68 - vw
        in_e = min(ext_in * 0.90, max(0.0, (sx_r - (sx_l + vw)) * 0.32))
        parts.append(rect_path(sx_l, y0, sx_l + vw, y1))
        parts.append(rect_path(sx_r, y0, sx_r + vw, y1))
        parts.append(roman_serif(sx_l, sx_l + vw, y1, sh, ext * 0.68, in_e, side="top", bracket_h=bh_br))
        parts.append(roman_serif(sx_l, sx_l + vw, y0, sh, ext * 0.68, in_e, side="bot", bracket_h=bh_br))
        parts.append(roman_serif(sx_r, sx_r + vw, y1, sh, in_e, ext * 0.68, side="top", bracket_h=bh_br))
        parts.append(roman_serif(sx_r, sx_r + vw, y0, sh, in_e, ext * 0.68, side="bot", bracket_h=bh_br))
        mid_y = y0 + 0.515 * H
        parts.append(rect_path(sx_l + 0.2 * vw, mid_y - 0.50 * hw, sx_r + 0.8 * vw, mid_y + 0.50 * hw))

    elif ch == "I":
        cap_w = min(W, max(W * 0.76, vw * 2.55))
        e_i = max(0.0, 0.5 * (cap_w - vw))
        parts.append(rect_path(MX - 0.5 * vw, y0, MX + 0.5 * vw, y1))
        parts.append(roman_serif(MX - 0.5 * vw, MX + 0.5 * vw, y1, sh, e_i, e_i, side="top", bracket_h=bh_br))
        parts.append(roman_serif(MX - 0.5 * vw, MX + 0.5 * vw, y0, sh, e_i, e_i, side="bot", bracket_h=bh_br))

    elif ch == "J":
        # SIGNATURE IMAGE-2 J (JUMPS!!): single-contour C1-tangent Didone hook + tucked teardrop pearl!
        jy0 = y0 - ovs_r
        sx = x1 - ext * 0.70 - vw
        parts.append(roman_serif(sx, sx + vw, y1, sh, min(ext * 0.95, W * 0.20), ext * 0.70, side="top", bracket_h=bh_br))
        parts.append(_didone_J_hook(x0, jy0, sx, vw, y1, hw))

    elif ch == "K":
        # Classical Didone K: THICK left stem, crisp parallel THIN upper-right arm, parallel THICK lower-right leg!
        sx = x0 + ext * 0.68
        rx_end = x1 - ext * 0.58
        parts.append(rect_path(sx, y0, sx + vw, y1))
        parts.append(roman_serif(sx, sx + vw, y1, sh, ext * 0.68, min(ext_in * 0.85, W * 0.12), side="top", bracket_h=bh_br))
        parts.append(roman_serif(sx, sx + vw, y0, sh, ext * 0.68, min(ext_in * 0.95, W * 0.14), side="bot", bracket_h=bh_br))
        ky_meet = y0 + 0.38 * H
        p_u0 = (sx + 0.72 * vw, ky_meet)
        dx_est = max(12.0, rx_end - p_u0[0] - 0.5 * thin_d)
        dy_u = max(12.0, y1 - ky_meet)
        L_u = math.hypot(dx_est, dy_u)
        sw_u = max(hw * 0.98, thin_d * 0.96)
        u_h = min(sw_u * L_u / dy_u, (rx_end - sx - vw) * 0.34)
        p_u1 = (rx_end - 0.50 * u_h, y1)
        upper_arm = diag_strip(p_u0, p_u1, sw_u, ext=max(sw_u * 2.5, 140.0))
        parts.append(clip_box(upper_arm, sx + 0.45 * vw, y0, rx_end, y1))

        t_j = 0.30
        jx = p_u0[0] + t_j * (p_u1[0] - p_u0[0])
        jy = p_u0[1] + t_j * (p_u1[1] - p_u0[1])
        dx_l = max(12.0, rx_end - jx - 0.5 * vw)
        dy_l = max(12.0, jy - y0)
        L_l = math.hypot(dx_l, dy_l)
        sw_l = math.hypot(hw * 1.45 * (dx_l / L_l), vw * 0.94 * (dy_l / L_l))
        l_h = min(sw_l * L_l / dy_l, (rx_end - sx - vw) * 0.44)
        p_l1 = (rx_end - 0.50 * l_h, y0)
        lower_leg = diag_strip((jx, jy), p_l1, sw_l, ext=max(sw_l * 2.5, 140.0))
        dux, duy = p_u1[0] - p_u0[0], p_u1[1] - p_u0[1]
        ul = max(1e-6, math.hypot(dux, duy))
        nx_u, ny_u = -duy / ul, dux / ul
        ax0, ay0 = p_u0[0] + nx_u * (0.48 * sw_u), p_u0[1] + ny_u * (0.48 * sw_u)
        ax1, ay1 = p_u1[0] + nx_u * (0.48 * sw_u), p_u1[1] + ny_u * (0.48 * sw_u)
        halfplane = _poly_path([(x0 - 80, y0 - 80), (x1 + 80, y0 - 80), (x1 + 80, y1 + 80), (ax1, ay1), (ax0, ay0), (x0 - 80, ay0)])
        leg_c = skia.Op(lower_leg, halfplane, skia.PathOp.kIntersect_PathOp)
        parts.append(clip_box(leg_c if leg_c is not None else lower_leg, sx + 0.45 * vw, y0, rx_end, y1))
        parts.append(roman_serif(rx_end - u_h, rx_end, y1, sh, min(ext_in * 0.65, W * 0.10), ext * 0.55, side="top", bracket_h=0.0))
        parts.append(roman_serif(rx_end - l_h, rx_end, y0, sh, min(ext_in * 0.55, W * 0.08), ext * 0.55, side="bot", bracket_h=0.0))

    elif ch == "L":
        sx = x0 + ext * 0.68
        parts.append(rect_path(sx, y0, sx + vw, y1))
        parts.append(roman_serif(sx, sx + vw, y1, sh, ext * 0.68, min(ext_in * 1.05, W * 0.15), side="top", bracket_h=bh_br))
        parts.append(roman_serif(sx, sx + vw, y0, sh, ext * 0.68, 0.0, side="bot", bracket_h=bh_br))
        parts.append(rect_path(sx, y0, x1, y0 + hw * 1.06))
        drop_l = min(hw * 2.95, H * 0.22)
        beak_w = min(vw * 0.96, W * 0.25)
        parts.append(roman_beak(x1, y0, hw * 1.06, beak_w, drop_l, side="bot", align="right"))

    elif ch == "M":
        # Classical Roman M (Image 2 JUMPS!): THIN left stem, THICK left diag, THIN right diag, THICK right stem!
        vw_r = min(vw * 0.96, W * 0.24)
        vw_l = max(thin_d * 1.06, vw_r * 0.38)
        e_m = min(ext * 0.62, W * 0.085)
        sx_l = x0 + e_m
        sx_r = x1 - e_m - vw_r
        parts.append(rect_path(sx_l, y0, sx_l + vw_l, y1))
        parts.append(rect_path(sx_r, y0, sx_r + vw_r, y1))
        in_m = min(ext_in * 0.68, W * 0.085)
        parts.append(roman_serif(sx_l, sx_l + vw_l, y1, sh, e_m, 0.0, side="top", bracket_h=bh_br * 0.85))
        parts.append(roman_serif(sx_l, sx_l + vw_l, y0, sh, e_m, in_m, side="bot", bracket_h=bh_br * 0.90))
        parts.append(roman_serif(sx_r, sx_r + vw_r, y1, sh, 0.0, e_m, side="top", bracket_h=bh_br * 0.85))
        parts.append(roman_serif(sx_r, sx_r + vw_r, y0, sh, in_m, e_m, side="bot", bracket_h=bh_br * 0.90))
        vy = y0 + 0.14 * H
        apex_w = min(vw_r * 0.62, W * 0.14)
        dx_m = (MX - 0.5 * apex_w) - sx_l
        dl_w = max(vw_r * 0.86, horiz_slice_w(dx_m, y1 - vy, vw_r * 0.90, W * 0.27))
        dr_w = max(thin_d, horiz_slice_w(dx_m, y1 - vy, thin_d * 0.94, W * 0.18))
        dl_p = _poly_path([(sx_l, y1), (sx_l + dl_w, y1), (MX - 0.5 * apex_w + dl_w * 0.86, vy), (MX - 0.5 * apex_w, vy)])
        dr_p = _poly_path([(sx_r + vw_r - dr_w, y1), (sx_r + vw_r, y1), (MX + 0.5 * apex_w, vy), (MX + 0.5 * apex_w - dr_w * 0.90, vy)])
        dl_p = clip_left_of(dl_p, (sx_r + vw_r, y1), (MX + 0.5 * apex_w, vy), vy - 20, y1 + 20, x0 - 80)
        dr_p = clip_right_of(dr_p, (sx_l, y1), (MX - 0.5 * apex_w, vy), vy - 20, y1 + 20, x1 + 80)
        parts.append(clip_box(dl_p, sx_l, vy, sx_r + vw_r, y1))
        parts.append(clip_box(dr_p, sx_l, vy, sx_r + vw_r, y1))

    elif ch == "N":
        # Classical Roman N (Image 2 BROWN!): THIN left & right vertical stems + THICK center diagonal!
        vw_s = max(thin_d * 1.08, vw * 0.38)
        e_n = min(ext * 0.65, W * 0.095)
        sx_l = x0 + e_n
        sx_r = x1 - e_n - vw_s
        in_n = min(ext_in * 0.80, max(0.0, (sx_r - (sx_l + vw_s)) * 0.32))
        parts.append(rect_path(sx_l, y0, sx_l + vw_s, y1))
        parts.append(rect_path(sx_r, y0, sx_r + vw_s, y1))
        parts.append(roman_serif(sx_l, sx_l + vw_s, y1, sh, e_n, 0.0, side="top", bracket_h=bh_br * 0.85))
        parts.append(roman_serif(sx_l, sx_l + vw_s, y0, sh, e_n, in_n, side="bot", bracket_h=bh_br * 0.95))
        parts.append(roman_serif(sx_r, sx_r + vw_s, y1, sh, in_n, e_n, side="top", bracket_h=bh_br * 0.95))
        dn_h = max(vw * 0.94, horiz_slice_w(sx_r - sx_l, H, vw * 0.96, W * 0.36))
        parts.append(clip_box(_poly_path([(sx_l, y1), (sx_l + dn_h, y1), (sx_r + vw_s, y0), (sx_r + vw_s - dn_h, y0)]), sx_l, y0, sx_r + vw_s, y1))

    elif ch == "O":
        # Pure Didone High-Contrast O (Image 2 BROWN / FOX / DOG!)
        oy0, oy1 = y0 - ovs_r, y1 + ovs_r
        oH = oy1 - oy0
        rx, ry = min(W * 0.48, oH * 0.47), min(oH * 0.47, W * 0.48)
        parts.append(roman_ring(x0, oy0, x1, oy1, vw * 1.04, vw * 1.04, hw * 1.06, hw * 1.06, rx, rx, ry, ry, exp=2.04))

    elif ch == "P":
        sx = x0 + ext * 0.68
        x_join = sx + 0.50 * vw
        py0 = y0 + 0.39 * H
        bh_p = y1 - py0
        parts.append(rect_path(sx, y0, sx + vw, y1))
        parts.append(roman_serif(sx, sx + vw, y1, sh, ext * 0.68, 0.0, side="top", bracket_h=bh_br))
        parts.append(roman_serif(sx, sx + vw, y0, sh, ext * 0.68, min(ext_in * 1.05, W * 0.15), side="bot", bracket_h=bh_br))
        parts.append(roman_bowl_attached(x_join, py0, x1, y1, vw * 1.00, hw * 1.02, hw * 1.04, min((x1 - sx) * 0.56, bh_p * 0.49), bh_p * 0.49, bh_p * 0.49, exp=2.08))

    elif ch == "Q":
        # Image-2 QUICK Q: tall dramatic Didone oval + sinuous sweeping calligraphic tail!
        parts.append(draw_letter("O", (x0, y0, x1, y1), weight_boost=weight_boost))
        pts_q = sample_cubic(
            (MX - 0.02 * W, y0 + 0.14 * H),
            (MX + 0.10 * W, y0 - 0.07 * H),
            (MX + 0.24 * W, y0 - 0.10 * H),
            (min(x1 - 0.04 * W, MX + 0.40 * W), y0 - 0.05 * H),
            18,
        )
        n_q = len(pts_q)
        scales_q = [0.60 + 0.55 * math.sin(math.pi * i / (n_q - 1)) for i in range(n_q)]
        parts.append(smooth_ribbon(pts_q, hw * 1.35, vw * 0.82, width_scales=scales_q, cap_start="flat", cap_end="point"))

    elif ch == "R":
        sx = x0 + ext * 0.68
        x_join = sx + 0.50 * vw
        py0 = y0 + 0.43 * H
        bh_r = y1 - py0
        parts.append(rect_path(sx, y0, sx + vw, y1))
        parts.append(roman_serif(sx, sx + vw, y1, sh, ext * 0.68, 0.0, side="top", bracket_h=bh_br))
        parts.append(roman_serif(sx, sx + vw, y0, sh, ext * 0.68, min(ext_in * 0.92, W * 0.12), side="bot", bracket_h=bh_br))
        parts.append(roman_bowl_attached(x_join, py0, x1 - 0.04 * W, y1, vw * 0.96, hw * 1.02, hw * 1.04, min((x1 - sx) * 0.55, bh_r * 0.49), bh_r * 0.49, bh_r * 0.49, exp=2.08))
        # Sweeping Didone curved R leg with crisp bottom-right hairline serif!
        leg_x0 = sx + 0.48 * (x1 - sx)
        leg_x1 = x1 - 0.50 * vw - ext * 0.42
        leg_top = py0 + 0.50 * hw
        pts_r = sample_cubic(
            (leg_x0, leg_top),
            (min(leg_x1, leg_x0 + 0.25 * W), leg_top - 0.03 * H),
            (leg_x1, y0 + 0.26 * H),
            (leg_x1, y0),
            16,
        )
        parts.append(clip_box(smooth_ribbon(pts_r, hw * 1.05, vw * 0.96, cap_start="flat", cap_end="horizontal"), x0, y0, x1 + 30.0, py0 + hw))
        parts.append(roman_serif(leg_x1 - 0.48 * vw, leg_x1 + 0.48 * vw, y0, sh, min(ext_in * 0.40, W * 0.06), ext * 0.48, side="bot", bracket_h=bh_br * 0.85))

    elif ch == "S":
        sy0, sy1 = y0 - ovs_r, y1 + ovs_r
        parts.append(draw_didone_S(x0, sy0, x1, sy1, vw, hw))

    elif ch == "T":
        # Iconic Image-2 THE T: razor-crisp hairline top bar + twin dramatic downward flared Roman beaks + thick stem + bilateral foot!
        parts.append(rect_path(x0, y1 - hw * 1.06, x1, y1))
        drop_t = min(hw * 2.90, H * 0.22)
        beak_w = min(vw * 0.94, W * 0.21)
        parts.append(roman_beak(x0, y1, hw * 1.06, beak_w, drop_t, side="top", align="left"))
        parts.append(roman_beak(x1, y1, hw * 1.06, beak_w, drop_t, side="top", align="right"))
        parts.append(rect_path(MX - 0.50 * vw, y0, MX + 0.50 * vw, y1 - 0.2 * hw))
        if not keystone:
            e_t = min(ext * 1.25, W * 0.22)
            parts.append(roman_serif(MX - 0.50 * vw, MX + 0.50 * vw, y0, sh, e_t, e_t, side="bot", bracket_h=bh_br * 1.05))

    elif ch == "U":
        # Classical Didone U: THICK left stem sweeping into hairline bottom arch rising into THIN right stem (Image 2 QUICK/JUMPS!)
        uy0 = y0 - ovs_r
        uH = y1 - uy0
        e_u = min(ext * 0.65, W * 0.10)
        ux0, ux1 = x0 + e_u, x1 - e_u
        uW = max(vw * 2.2, ux1 - ux0)
        vw_r = max(thin_d * 1.15, vw * 0.42)
        rx, ry = min(uW * 0.48, uH * 0.45), min(uH * 0.44, uW * 0.48)
        outer = super_rect_4c(ux0, uy0, ux1, y1, 0.0, 0.0, (rx, ry), (rx, ry), exp=2.08)
        ix0, iy0, ix1 = ux0 + vw, uy0 + hw * 1.06, ux1 - vw_r
        if ix1 > ix0 + 1.5:
            inner = super_rect_4c(ix0, iy0, ix1, y1 + 30.0, 0.0, 0.0, (max(0.0, rx - vw * 0.72), max(0.0, ry - hw * 0.86)), (max(0.0, rx - vw_r * 0.72), max(0.0, ry - hw * 0.86)), exp=1.96)
            parts.append(diff_path(outer, inner))
        else:
            parts.append(outer)
        in_u = min(ext_in * 0.78, max(0.0, (ix1 - ix0) * 0.30))
        parts.append(roman_serif(ux0, ux0 + vw, y1, sh, e_u, in_u, side="top", bracket_h=bh_br))
        parts.append(roman_serif(ux1 - vw_r, ux1, y1, sh, in_u, e_u, side="top", bracket_h=bh_br * 0.90))

    elif ch == "V":
        # Classical Roman V (Image 2 OVER!): THICK left downstroke, THIN right upstroke, razor-sharp apex & bilateral top serifs!
        y_bot = y0 - ovs_p
        H_v = y1 - y_bot
        vx0, vx1 = x0 + ext * 0.65, x1 - ext * 0.65
        vW = max(vw * 2.2, vx1 - vx0)
        apex_w = min(vw * 0.70, vW * 0.18)
        dx_leg = (MX - 0.5 * apex_w) - vx0
        w_l = max(vw * 0.92, horiz_slice_w(dx_leg, H_v, vw * 0.98, vW * 0.36))
        w_r = max(thin_d, horiz_slice_w(dx_leg, H_v, thin_d * 0.96, vW * 0.22))
        vl = _poly_path([(vx0, y1), (vx0 + w_l, y1), (MX - 0.5 * apex_w + w_l * 0.88, y_bot), (MX - 0.5 * apex_w, y_bot)])
        vr = _poly_path([(vx1 - w_r, y1), (vx1, y1), (MX + 0.5 * apex_w, y_bot), (MX + 0.5 * apex_w - w_r * 0.90, y_bot)])
        vl = clip_left_of(vl, (vx1, y1), (MX + 0.5 * apex_w, y_bot), y_bot - 20, y1 + 20, x0 - 80)
        vr = clip_right_of(vr, (vx0, y1), (MX - 0.5 * apex_w, y_bot), y_bot - 20, y1 + 20, x1 + 80)
        parts.append(clip_box(vl, x0, y_bot, x1, y1))
        parts.append(clip_box(vr, x0, y_bot, x1, y1))
        in_gap = max(0.0, (vx1 - w_r) - (vx0 + w_l))
        in_e = min(ext_in * 0.78, in_gap * 0.36)
        parts.append(roman_serif(vx0, vx0 + w_l, y1, sh, ext * 0.65, in_e, side="top", bracket_h=0.0))
        parts.append(roman_serif(vx1 - w_r, vx1, y1, sh, in_e, ext * 0.65, side="top", bracket_h=0.0))

    elif ch == "W":
        # Classical Roman W (Image 2 BROWN!): THICK - thin - THICK - thin alternation!
        y_bot = y0 - ovs_p
        H_w = y1 - y_bot
        e_w = min(ext * 0.55, W * 0.08)
        wx0, wx1 = x0 + e_w, x1 - e_w
        wW = max(vw * 3.0, wx1 - wx0)
        apex_w = min(vw * 0.62, wW * 0.13)
        xa, xb = wx0 + 0.26 * wW, wx0 + 0.74 * wW
        ym = y_bot + 0.84 * H_w
        w_dn1 = max(vw * 0.84, horiz_slice_w((xa - 0.5 * apex_w) - wx0, H_w, vw * 0.90, wW * 0.25))
        w_up1 = max(thin_d, horiz_slice_w((MX - 0.5 * apex_w) - (xa - 0.5 * apex_w), ym - y_bot, thin_d * 0.92, wW * 0.16))
        w_dn2 = max(vw * 0.80, horiz_slice_w((MX - 0.5 * apex_w) - (xa - 0.5 * apex_w), ym - y_bot, vw * 0.86, wW * 0.23))
        s1 = _poly_path([(wx0, y1), (wx0 + w_dn1, y1), (xa - 0.5 * apex_w + w_dn1 * 0.88, y_bot), (xa - 0.5 * apex_w, y_bot)])
        s2 = _poly_path([(MX - 0.5 * apex_w, ym), (MX - 0.5 * apex_w + w_up1 * 0.90, ym), (xa + 0.5 * apex_w, y_bot), (xa + 0.5 * apex_w - w_up1 * 0.90, y_bot)])
        s3 = _poly_path([(MX + 0.5 * apex_w - w_dn2 * 0.88, ym), (MX + 0.5 * apex_w, ym), (xb - 0.5 * apex_w + w_dn2 * 0.88, y_bot), (xb - 0.5 * apex_w, y_bot)])
        s4 = _poly_path([(wx1 - w_up1, y1), (wx1, y1), (xb + 0.5 * apex_w, y_bot), (xb + 0.5 * apex_w - w_up1 * 0.90, y_bot)])
        s1 = clip_left_of(s1, (MX + 0.5 * apex_w, ym), (xa + 0.5 * apex_w, y_bot), y_bot - 20, y1 + 20, x0 - 80)
        s2 = clip_right_of(s2, (wx0, y1), (xa - 0.5 * apex_w, y_bot), y_bot - 20, y1 + 20, x1 + 80)
        s2 = clip_left_of(s2, (MX + 0.5 * apex_w, ym), (xb + 0.5 * apex_w, y_bot), y_bot - 20, y1 + 20, x0 - 80)
        s3 = clip_left_of(s3, (wx1, y1), (xb + 0.5 * apex_w, y_bot), y_bot - 20, y1 + 20, x0 - 80)
        s3 = clip_right_of(s3, (MX - 0.5 * apex_w, ym), (xa - 0.5 * apex_w, y_bot), y_bot - 20, y1 + 20, x1 + 80)
        s4 = clip_right_of(s4, (MX - 0.5 * apex_w, ym), (xb - 0.5 * apex_w, y_bot), y_bot - 20, y1 + 20, x1 + 80)
        for s in (s1, s2, s3, s4):
            parts.append(clip_box(s, x0, y_bot, x1, y1))
        parts.append(roman_serif(wx0, wx0 + w_dn1, y1, sh, e_w, min(e_w * 0.80, wW * 0.08), side="top", bracket_h=0.0))
        parts.append(roman_serif(wx1 - w_up1, wx1, y1, sh, min(e_w * 0.80, wW * 0.08), e_w, side="top", bracket_h=0.0))

    elif ch == "X":
        # Classical Roman X (Image 2 FOX!): THICK main diagonal + THIN cross diagonal + 4 crisp hairline serifs!
        xx0, xx1 = x0 + ext * 0.62, x1 - ext * 0.62
        xW = max(vw * 2.2, xx1 - xx0)
        xh_thick = max(vw * 0.92, horiz_slice_w(xW * 0.78, H, vw * 0.98, xW * 0.36))
        xh_thin  = max(thin_d, horiz_slice_w(xW * 0.78, H, thin_d * 0.98, xW * 0.22))
        parts.append(clip_box(_poly_path([(xx0, y1), (xx0 + xh_thick, y1), (xx1, y0), (xx1 - xh_thick, y0)]), x0, y0, x1, y1))
        parts.append(clip_box(_poly_path([(xx1 - xh_thin, y1), (xx1, y1), (xx0 + xh_thin, y0), (xx0, y0)]), x0, y0, x1, y1))
        in_x = min(ext_in * 0.68, max(0.0, (xx1 - xh_thick - (xx0 + xh_thin)) * 0.32))
        parts.append(roman_serif(xx0, xx0 + xh_thick, y1, sh, ext * 0.62, in_x, side="top", bracket_h=0.0))
        parts.append(roman_serif(xx1 - xh_thin, xx1, y1, sh, in_x, ext * 0.62, side="top", bracket_h=0.0))
        parts.append(roman_serif(xx0, xx0 + xh_thin, y0, sh, ext * 0.62, in_x, side="bot", bracket_h=0.0))
        parts.append(roman_serif(xx1 - xh_thick, xx1, y0, sh, in_x, ext * 0.62, side="bot", bracket_h=0.0))

    elif ch == "Y":
        # Classical Roman Y (Image 2 LAZY!): THICK left arm, THIN right arm, THICK vertical stem + crisp bilateral foot!
        jy = y0 + (join_frac if join_frac is not None else 0.43) * H
        yx0, yx1 = x0 + ext * 0.62, x1 - ext * 0.62
        yW = max(vw * 2.2, yx1 - yx0)
        stem_w = vw
        wl = max(stem_w * 0.60, horiz_slice_w((MX - 0.5 * stem_w) - yx0, y1 - jy, vw * 0.96, yW * 0.36))
        wr = max(thin_d, horiz_slice_w((MX - 0.5 * stem_w) - yx0, y1 - jy, thin_d * 0.96, yW * 0.22))
        al = _poly_path([(yx0, y1), (yx0 + wl, y1), (MX - 0.5 * stem_w + wl * 0.92, jy), (MX - 0.5 * stem_w, jy)])
        ar = _poly_path([(yx1 - wr, y1), (yx1, y1), (MX + 0.5 * stem_w, jy), (MX + 0.5 * stem_w - wr * 0.92, jy)])
        al = clip_left_of(al, (yx1, y1), (MX + 0.5 * stem_w, jy), jy - 20, y1 + 20, x0 - 80)
        ar = clip_right_of(ar, (yx0, y1), (MX - 0.5 * stem_w, jy), jy - 20, y1 + 20, x1 + 80)
        parts.append(clip_box(al, x0, jy, x1, y1))
        parts.append(clip_box(ar, x0, jy, x1, y1))
        parts.append(rect_path(MX - 0.5 * stem_w, y0, MX + 0.5 * stem_w, jy + 0.08 * H))
        in_y = min(ext_in * 0.70, max(0.0, (yx1 - wr - (yx0 + wl)) * 0.32))
        parts.append(roman_serif(yx0, yx0 + wl, y1, sh, ext * 0.62, in_y, side="top", bracket_h=0.0))
        parts.append(roman_serif(yx1 - wr, yx1, y1, sh, in_y, ext * 0.62, side="top", bracket_h=0.0))
        if not keystone:
            e_yb = min(ext * 1.15, W * 0.22)
            parts.append(roman_serif(MX - 0.5 * stem_w, MX + 0.5 * stem_w, y0, sh, e_yb, e_yb, side="bot", bracket_h=bh_br))

    elif ch == "Z":
        # Classical Roman Z (Image 2 LAZY!): hairline top & bottom bars with dramatic flared Roman beaks + THICK diagonal!
        zh = max(vw * 0.92, horiz_slice_w(W * 0.82, H, vw * 0.98, W * 0.36))
        diag = _poly_path([(x1 - zh, y1), (x1, y1), (x0 + zh, y0), (x0, y0)])
        parts.append(rect_path(x0, y1 - hw * 1.06, x1, y1))
        parts.append(rect_path(x0, y0, x1, y0 + hw * 1.06))
        drop_z = min(hw * 2.85, H * 0.22)
        beak_w = min(vw * 0.94, W * 0.24)
        parts.append(roman_beak(x0, y1, hw * 1.06, beak_w, drop_z, side="top", align="left"))
        parts.append(roman_beak(x1, y0, hw * 1.06, beak_w, drop_z * 1.08, side="bot", align="right"))
        parts.append(clip_box(diag, x0, y0, x1, y1))

    return union_paths(parts)


# ---------------------------------------------------------------------------
# 7 High-Contrast Didone Enclosures (C, F, G, L, H, M, O — Image 2 FOX/OVER/LAZY!)
# ---------------------------------------------------------------------------

def draw_enclosure(ch: str, frame: tuple[float, float, float, float] = (80, -52, 920, 788), weight_boost: float = 1.0, bar_frac: float | None = None) -> skia.Path:
    ch = ch.upper()
    x0, y0, x1, y1 = frame
    hw, vw = calc_roman_weights(x0, y0, x1, y1, role="enclosure")
    hw_scale = (0.52 + 0.48 * weight_boost) if weight_boost > 1.38 else (0.75 + 0.25 * weight_boost)
    hw = min(hw * hw_scale, 56.0 if weight_boost > 1.38 else 42.0)
    vw = min(vw * weight_boost, 120.0 if weight_boost > 1.38 else 98.0)
    W, H = x1 - x0, y1 - y0
    MX = 0.5 * (x0 + x1)
    sh = hw * 0.94
    bh_br = sh * 1.35
    ext_e = min(vw * 0.58, W * 0.065)
    parts: list[skia.Path] = []

    if ch == "C":
        rx, ry = min(W * 0.24, H * 0.26), min(H * 0.25, W * 0.26)
        ring = roman_ring(x0, y0, x1, y1, vw * 1.04, vw, hw * 1.08, hw * 1.06, rx, 0.0, ry, ry, exp=2.22)
        ring = diff_path(ring, rect_path(x1 - vw - 4.0, y0 + hw * 1.08, x1 + 20.0, y1 - hw * 1.06))
        parts.append(ring)
        parts.append(roman_beak(x1, y1, hw * 1.06, vw * 0.90, hw * 2.55, side="top", align="right"))
        parts.append(roman_beak(x1, y0, hw * 1.08, vw * 0.90, hw * 2.55, side="bot", align="right"))

    elif ch == "F":
        # Iconic Image-2 FOX frame: proud thick left stem + hairline top beam + inward-safe bottom serif!
        sx = x0 + ext_e * 0.55
        parts.append(rect_path(sx, y0, sx + vw, y1))
        parts.append(roman_serif(sx, sx + vw, y1, sh, ext_e * 0.55, 0.0, side="top", bracket_h=bh_br))
        parts.append(roman_serif(sx, sx + vw, y0, sh, ext_e * 0.55, ext_e * 0.30, side="bot", bracket_h=bh_br))
        parts.append(rect_path(sx, y1 - hw * 1.08, x1, y1))
        parts.append(roman_beak(x1, y1, hw * 1.08, vw * 0.92, hw * 2.80, side="top", align="right"))
        ty = y0 + 0.50 * H
        parts.append(rect_path(sx + 0.2 * vw, ty - 0.48 * hw, sx + vw + 0.062 * W, ty + 0.48 * hw))

    elif ch == "G":
        rx, ry = min(W * 0.24, H * 0.26), min(H * 0.25, W * 0.26)
        ring = roman_ring(x0, y0, x1, y1, vw * 1.04, vw * 0.96, hw * 1.08, hw * 1.06, rx, 0.0, ry, ry, exp=2.22)
        gy = y0 + 0.38 * H
        ring = diff_path(ring, rect_path(x1 - vw - 4.0, gy, x1 + 20.0, y1 - hw * 1.06))
        parts.append(ring)
        parts.append(roman_beak(x1, y1, hw * 1.06, vw * 0.90, hw * 2.50, side="top", align="right"))
        parts.append(roman_serif(x1 - vw * 0.96, x1, gy, sh, 0.115 * W, ext_e * 0.25, side="top", bracket_h=bh_br * 0.75))

    elif ch == "L":
        # Iconic Image-2 LAZY frame: proud thick left stem + inward-safe top serif (ZERO L+E collision!) + rising Roman beak!
        sx = x0 + ext_e * 0.55
        parts.append(rect_path(sx, y0, sx + vw, y1))
        parts.append(roman_serif(sx, sx + vw, y1, sh, ext_e * 0.55, ext_e * 0.30, side="top", bracket_h=bh_br))
        parts.append(roman_serif(sx, sx + vw, y0, sh, ext_e * 0.55, 0.0, side="bot", bracket_h=bh_br))
        parts.append(rect_path(sx, y0, x1, y0 + hw * 1.10))
        parts.append(roman_beak(x1, y0, hw * 1.10, vw * 0.95, hw * 3.10, side="bot", align="right"))

    elif ch == "H":
        sx_l, sx_r = x0 + ext_e * 0.55, x1 - ext_e * 0.55 - vw
        beam_y = y0 + (bar_frac if bar_frac is not None else 0.76) * H
        parts.append(rect_path(sx_l, y0, sx_l + vw, y1))
        parts.append(rect_path(sx_r, y0, sx_r + vw, y1))
        parts.append(roman_serif(sx_l, sx_l + vw, y1, sh, ext_e * 0.55, ext_e * 0.52, side="top", bracket_h=bh_br))
        parts.append(roman_serif(sx_l, sx_l + vw, y0, sh, ext_e * 0.55, ext_e * 0.52, side="bot", bracket_h=bh_br))
        parts.append(roman_serif(sx_r, sx_r + vw, y1, sh, ext_e * 0.52, ext_e * 0.55, side="top", bracket_h=bh_br))
        parts.append(roman_serif(sx_r, sx_r + vw, y0, sh, ext_e * 0.52, ext_e * 0.55, side="bot", bracket_h=bh_br))
        parts.append(rect_path(sx_l + 0.2 * vw, beam_y - 0.52 * hw, sx_r + 0.8 * vw, beam_y + 0.52 * hw))

    elif ch == "M":
        # Classical Roman M-gate: thin left vertical, thick left-inner diag, thin right-inner diag, thick right vertical!
        vw_r = vw * 0.98
        vw_l = max(hw * 1.45, vw_r * 0.42)
        sx_l, sx_r = x0 + ext_e * 0.55, x1 - ext_e * 0.55 - vw_r
        vy = y0 + 0.71 * H
        parts.append(rect_path(sx_l, y0, sx_l + vw_l, y1))
        parts.append(rect_path(sx_r, y0, sx_r + vw_r, y1))
        parts.append(roman_serif(sx_l, sx_l + vw_l, y1, sh, ext_e * 0.55, 0.0, side="top", bracket_h=bh_br * 0.85))
        parts.append(roman_serif(sx_l, sx_l + vw_l, y0, sh, ext_e * 0.55, ext_e * 0.90, side="bot", bracket_h=bh_br))
        parts.append(roman_serif(sx_r, sx_r + vw_r, y1, sh, 0.0, ext_e * 0.55, side="top", bracket_h=bh_br * 0.85))
        parts.append(roman_serif(sx_r, sx_r + vw_r, y0, sh, ext_e * 0.90, ext_e * 0.55, side="bot", bracket_h=bh_br))
        apex_w = min(vw * 0.84, W * 0.13)
        dl_h = min(W * 0.19, max(vw * 0.96, horiz_slice_w((MX - 0.5 * apex_w) - sx_l, y1 - vy, hw * 1.35, W * 0.19)))
        dr_h = min(W * 0.13, max(hw * 1.40, horiz_slice_w((MX - 0.5 * apex_w) - sx_l, y1 - vy, hw * 0.95, W * 0.13)))
        dl_e = _poly_path([(sx_l, y1), (sx_l + dl_h, y1), (MX - 0.5 * apex_w + dl_h * 0.74, vy), (MX - 0.5 * apex_w, vy)])
        dr_e = _poly_path([(sx_r + vw_r - dr_h, y1), (sx_r + vw_r, y1), (MX + 0.5 * apex_w, vy), (MX + 0.5 * apex_w - dr_h * 0.74, vy)])
        dl_e = clip_left_of(dl_e, (sx_r + vw_r, y1), (MX + 0.5 * apex_w, vy), vy - 20, y1 + 20, x0 - 80)
        dr_e = clip_right_of(dr_e, (sx_l, y1), (MX - 0.5 * apex_w, vy), vy - 20, y1 + 20, x1 + 80)
        parts.append(clip_box(dl_e, sx_l, vy, sx_r + vw_r, y1))
        parts.append(clip_box(dr_e, sx_l, vy, sx_r + vw_r, y1))

    elif ch == "O":
        # Iconic Image-2 OVER Didone squircle frame (thick vertical walls + razor hairline top & bottom arches!)
        rx, ry = min(W * 0.25, H * 0.25), min(H * 0.25, W * 0.25)
        parts.append(roman_ring(x0, y0, x1, y1, vw * 1.04, vw * 1.04, hw * 1.12, hw * 1.12, rx, rx, ry, ry, exp=2.34))

    elif ch == "P":
        # High-contrast Didone 尸 / 户 half-enclosure: proud left stem + taut 32%-height hairline upper loop + thick right curve!
        sx = x0 + ext_e * 0.55
        x_join = sx + 0.50 * vw
        py0 = y0 + 0.68 * H
        bh_p = y1 - py0
        parts.append(rect_path(sx, y0, sx + vw, y1))
        parts.append(roman_serif(sx, sx + vw, y1, sh, ext_e * 0.55, 0.0, side="top", bracket_h=bh_br))
        parts.append(roman_serif(sx, sx + vw, y0, sh, ext_e * 0.55, ext_e * 0.24, side="bot", bracket_h=bh_br))
        parts.append(roman_bowl_attached(
            x_join, py0, x1, y1, vw * 1.02, hw * 1.04, hw * 1.06,
            min((x1 - sx) * 0.38, bh_p * 0.49), bh_p * 0.49, bh_p * 0.49, exp=2.10,
        ))

    elif ch == "U":
        # High-contrast Didone 凵 cradle with smooth concentric bottom curves & razor hairline base!
        sx_l, sx_r = x0 + ext_e * 0.55, x1 - ext_e * 0.55
        uW = sx_r - sx_l
        vw_lu = vw * 1.04
        vw_ru = max(hw * 2.0, vw * 0.84)
        hw_bu = hw * 1.14
        rx, ry = min(uW * 0.26, H * 0.26), min(H * 0.26, uW * 0.26)
        outer = super_rect_4c(sx_l, y0, sx_r, y1, 0.0, 0.0, (rx, ry), (rx, ry), exp=2.32)
        ix0, iy0, ix1 = sx_l + vw_lu, y0 + hw_bu, sx_r - vw_ru
        irx_l, irx_r = max(0.0, rx - vw_lu * 0.74), max(0.0, rx - vw_ru * 0.74)
        iry = max(0.0, ry - hw_bu * 0.86)
        inner = super_rect_4c(ix0, iy0, ix1, y1 + 36.0, 0.0, 0.0, (irx_r, iry), (irx_l, iry), exp=2.18)
        parts.append(diff_path(outer, inner))
        parts.append(roman_serif(sx_l, sx_l + vw_lu, y1, sh, ext_e * 0.55, ext_e * 0.25, side="top", bracket_h=bh_br))
        parts.append(roman_serif(sx_r - vw_ru, sx_r, y1, sh, ext_e * 0.25, ext_e * 0.55, side="top", bracket_h=bh_br))

    return union_paths(parts)


# ---------------------------------------------------------------------------
# High-Contrast Didone Digits 0-9 & Editorial Punctuation
# ---------------------------------------------------------------------------

def draw_digit(ch: str, box: tuple[float, float, float, float] = (52, -10, 528, 742), weight_boost: float = 1.0) -> skia.Path:
    x0, y0, x1, y1 = box
    hw, vw = calc_roman_weights(x0, y0, x1, y1)
    hw *= (0.75 + 0.25 * weight_boost)
    vw *= weight_boost
    W, H = x1 - x0, y1 - y0
    MX, MY = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    ovs = min(10.0, H * 0.012, W * 0.034)
    sh = hw * 0.92
    bh_br = sh * 1.25
    ball_r = max(hw * 1.15, vw * 0.48)
    parts: list[skia.Path] = []

    if ch == "0":
        oy0, oy1 = y0 - ovs, y1 + ovs
        oH = oy1 - oy0
        rx, ry = min(W * 0.48, oH * 0.47), min(oH * 0.47, W * 0.48)
        return roman_ring(x0, oy0, x1, oy1, vw * 1.04, vw * 1.04, hw * 1.06, hw * 1.06, rx, rx, ry, ry, exp=2.04)
    elif ch == "1":
        sx = MX + 0.04 * W
        parts.append(rect_path(sx - 0.5 * vw, y0, sx + 0.5 * vw, y1))
        parts.append(roman_serif(sx - 0.5 * vw, sx + 0.5 * vw, y0, sh, W * 0.32, W * 0.28, side="bot", bracket_h=bh_br))
        pts_1 = sample_quad((sx, y1 - 0.35 * hw), (x0 + 0.28 * W, y1 - 0.14 * H), (x0 + 0.10 * W, y1 - 0.20 * H), 10)
        parts.append(clip_box(smooth_ribbon(pts_1, hw * 1.05, hw * 1.25, cap_start="flat", cap_end="horizontal"), x0, y0, sx + 0.5 * vw, y1))
    elif ch == "2":
        hw2 = hw * 1.06
        r2 = min(ball_r * 0.88, vw * 0.48, W * 0.16)
        b2_cx = x0 + 0.05 * W + r2
        b2_cy = min(y1 + ovs - 0.20 * H, y1 + ovs - r2 - 2.0)
        R = x1 - 0.50 * vw
        T = y1 + ovs - 0.50 * hw2
        x_c2 = 0.5 * (b2_cx + R) + 0.03 * W
        pts = (
            sample_cubic((b2_cx, b2_cy), (b2_cx, T - 0.03 * H), (b2_cx + 0.42 * (x_c2 - b2_cx), T), (x_c2, T), 12)[:-1]
            + sample_cubic((x_c2, T), (x_c2 + 0.58 * (R - x_c2), T), (R, T - 0.04 * H), (R, T - 0.24 * H), 12)[:-1]
            + sample_cubic((R, T - 0.24 * H), (R, MY - 0.02 * H), (x0 + 0.28 * W, y0 + 0.24 * H), (x0 + 0.32 * vw, y0), 18)
        )
        scales_2 = [0.96 if i < 4 else 1.0 for i in range(len(pts))]
        parts.append(clip_box(smooth_ribbon(pts, hw2, vw * 0.98, width_scales=scales_2, cap_start="flat", cap_end="horizontal"), x0, y0, x1 + 30, y1 + ovs))
        parts.append(_circle_poly(b2_cx, b2_cy, r2, 22))
        parts.append(rect_path(x0, y0, x1, y0 + hw * 1.15))
        parts.append(roman_beak(x1, y0, hw * 1.15, vw * 0.88, hw * 2.50, side="bot", align="right"))
    elif ch == "3":
        hw_u, hw_d = hw * 1.04, hw * 1.06
        r3u = min(ball_r * 0.84, vw * 0.45, W * 0.15)
        r3d = min(ball_r * 0.92, vw * 0.49, W * 0.16)
        b3u_cx = x0 + 0.08 * W + r3u
        b3u_cy = min(y1 + ovs - 0.165 * H, y1 + ovs - r3u - 2.0)
        b3d_cx = x0 + 0.04 * W + r3d
        b3d_cy = max(y0 - ovs + 0.175 * H, y0 - ovs + r3d + 2.0)
        R = x1 - 0.50 * vw
        T = y1 + ovs - 0.50 * hw_u
        B = y0 - ovs + 0.50 * hw_d
        mid_y = y0 + 0.53 * H
        Ru = R - 0.045 * W
        x_cu = 0.5 * (b3u_cx + Ru) + 0.03 * W
        x_cd = 0.5 * (b3d_cx + R) + 0.02 * W
        pts_u = (
            sample_cubic((b3u_cx, b3u_cy), (b3u_cx, T - 0.025 * H), (b3u_cx + 0.42 * (x_cu - b3u_cx), T), (x_cu, T), 12)[:-1]
            + sample_cubic((x_cu, T), (x_cu + 0.58 * (Ru - x_cu), T), (Ru, T - 0.03 * H), (Ru, y0 + 0.75 * H), 12)[:-1]
            + sample_cubic((Ru, y0 + 0.75 * H), (Ru, mid_y), (MX + 0.06 * W, mid_y), (MX - 0.10 * W, mid_y), 12)
        )
        pts_d = (
            sample_cubic((MX - 0.10 * W, mid_y), (R, mid_y), (R, y0 + 0.28 * H), (R, y0 + 0.25 * H), 12)[:-1]
            + sample_cubic((R, y0 + 0.25 * H), (R, B + 0.035 * H), (x_cd + 0.58 * (R - x_cd), B), (x_cd, B), 12)[:-1]
            + sample_cubic((x_cd, B), (b3d_cx + 0.42 * (x_cd - b3d_cx), B), (b3d_cx, B + 0.025 * H), (b3d_cx, b3d_cy), 12)
        )
        parts.append(clip_box(smooth_ribbon(pts_u, hw_u, vw * 0.90, cap_start="flat", cap_end="vertical"), x0 - 20, y0 - ovs, x1 + 20, y1 + ovs))
        parts.append(clip_box(smooth_ribbon(pts_d, hw_d, vw * 0.98, cap_start="vertical", cap_end="flat"), x0 - 20, y0 - ovs, x1 + 20, y1 + ovs))
        parts.append(_circle_poly(b3u_cx, b3u_cy, r3u, 20))
        parts.append(_circle_poly(b3d_cx, b3d_cy, r3d, 22))
    elif ch == "4":
        sx = x0 + 0.63 * W
        jy = y0 + 0.27 * H
        parts.append(rect_path(sx, y0, sx + vw, y1))
        parts.append(roman_serif(sx, sx + vw, y0, sh, vw * 0.62, vw * 0.56, side="bot", bracket_h=bh_br))
        d4_h = max(hw * 1.25, horiz_slice_w(sx - x0, y1 - jy, hw * 1.18, W * 0.22))
        diag = _poly_path([(sx, y1), (sx + d4_h, y1), (x0 + d4_h, jy), (x0, jy)])
        parts.append(clip_box(diag, x0, jy, sx + vw, y1))
        parts.append(rect_path(x0, jy, x1, jy + hw * 1.06))
    elif ch == "5":
        hw5 = hw * 1.06
        x_st = x0 + 0.08 * W
        mid_top = y0 + 0.58 * H
        by0 = y0 - ovs
        B = by0 + 0.50 * hw5
        R = x1 - 0.50 * vw
        r5 = min(ball_r * 0.90, vw * 0.47, W * 0.16)
        b5_cx = x0 + 0.04 * W + r5
        b5_cy = max(by0 + 0.185 * H, by0 + r5 + 2.0)
        top_y = mid_top - 0.50 * hw
        x_c5 = 0.5 * (b5_cx + R) + 0.02 * W
        pts_5 = (
            sample_cubic((x_st + 0.50 * hw, top_y - 0.02 * H), (MX - 0.06 * W, top_y + 0.04 * H), (R, top_y + 0.03 * H), (R, y0 + 0.27 * H), 14)[:-1]
            + sample_cubic((R, y0 + 0.27 * H), (R, B + 0.035 * H), (x_c5 + 0.58 * (R - x_c5), B), (x_c5, B), 12)[:-1]
            + sample_cubic((x_c5, B), (b5_cx + 0.42 * (x_c5 - b5_cx), B), (b5_cx, B + 0.025 * H), (b5_cx, b5_cy), 12)
        )
        parts.append(rect_path(x_st, y1 - hw * 1.35, x1 - 0.04 * W, y1))
        parts.append(roman_beak(x1 - 0.04 * W, y1, hw * 1.35, vw * 0.72, hw * 1.95, side="top", align="right"))
        parts.append(rect_path(x_st, top_y - 0.55 * hw, x_st + hw * 1.35, y1))
        parts.append(clip_box(smooth_ribbon(pts_5, hw5, vw * 0.98, cap_start="vertical", cap_end="flat"), x0 - 20, y0 - ovs, x1 + 20, y1 + ovs))
        parts.append(_circle_poly(b5_cx, b5_cy, r5, 22))
    elif ch == "6":
        by0 = y0 - ovs
        by1 = y0 + 0.60 * H
        rx, ry = min(W * 0.47, (by1 - by0) * 0.47), (by1 - by0) * 0.46
        parts.append(roman_ring(x0, by0, x1, by1, vw * 1.00, vw * 0.98, hw * 1.06, hw * 1.04, rx, rx, ry, ry, exp=2.08))
        parts.append(_didone_6_arch(x0, x1, by0 + ry, y1 + ovs, vw * 1.00, hw, ball_r, by1_bowl=by1))
    elif ch == "7":
        x_foot = x0 + 0.18 * W
        parts.append(rect_path(x0, y1 - hw * 1.25, x1, y1))
        parts.append(roman_beak(x0, y1, hw * 1.25, vw * 0.88, hw * 2.65, side="top", align="left"))
        d7_h = max(vw * 0.92, horiz_slice_w(x1 - x_foot, H, vw * 0.96, W * 0.34))
        diag = _poly_path([(x1 - d7_h, y1), (x1, y1), (x_foot + d7_h * 0.85, y0), (x_foot, y0)])
        parts.append(clip_box(diag, x0, y0, x1, y1))
    elif ch == "8":
        y0_o, y1_o = y0 - ovs, y1 + ovs
        mid_y = y0 + 0.525 * H
        hw_m = hw * 1.00
        ux0, ux1 = x0 + 0.055 * W, x1 - 0.055 * W
        u_y0, l_y1 = mid_y - 0.50 * hw_m, mid_y + 0.50 * hw_m
        uh, lh = y1_o - u_y0, l_y1 - y0_o
        parts.append(roman_ring(ux0, u_y0, ux1, y1_o, vw * 0.94, vw * 0.94, hw_m, hw * 1.04, min((ux1 - ux0) * 0.47, uh * 0.48), min((ux1 - ux0) * 0.47, uh * 0.48), uh * 0.48, uh * 0.48, exp=2.06))
        parts.append(roman_ring(x0, y0_o, x1, l_y1, vw * 1.00, vw * 1.00, hw * 1.06, hw_m, min(W * 0.47, lh * 0.48), min(W * 0.47, lh * 0.48), lh * 0.48, lh * 0.48, exp=2.06))
    elif ch == "9":
        # Exact 180-deg point-symmetric twin of digit 6 (ZERO lollipop seam!)
        p6 = draw_digit("6", box, weight_boost=weight_boost)
        return _mirror_path_180(p6, MX, MY)
    return union_paths(parts)


def draw_punctuation(ch: str, weight_boost: float = 1.0, cjk_mode: bool = True) -> tuple[skia.Path, int]:
    wb = weight_boost
    hw_p = 26.0 * (0.75 + 0.25 * wb)
    y_base = -38.0
    parts: list[skia.Path] = []
    if ch == ".":
        if cjk_mode:
            r = 50.0 * math.sqrt(wb)
            return _circle_poly(162, y_base + r + 2.0, r, 26), 325
        r = 45.0 * math.sqrt(wb)
        return _circle_poly(142, y_base + r + 2.0, r, 24), 285
    elif ch == ",":
        r = 46.0 * math.sqrt(wb)
        return _didone_comma_path(188, y_base + r + 8.0, r, tail_dx=92.0, tail_dy=136.0), 355
    elif ch == "!":
        cx = 225.0
        r_dot = 47.0 * math.sqrt(wb)
        parts.append(_didone_teardrop_club(cx, 774.0, 198.0, 42.0 * math.sqrt(wb), 52.0 * math.sqrt(wb), 10.5 * wb))
        parts.append(_circle_poly(cx, y_base + r_dot + 2.0, r_dot, 24))
        return union_paths(parts), 450
    elif ch == "?":
        return _didone_question_mark(wb), 520
    elif ch == "-":
        return rect_path(55, 362 - 0.5 * hw_p, 305, 362 + 0.5 * hw_p), 360
    elif ch == "\u2013":
        return rect_path(75, 362 - 0.5 * hw_p, 605, 362 + 0.5 * hw_p), 680
    elif ch == "\u2014":
        return rect_path(55, 362 - 0.5 * hw_p, 945, 362 + 0.5 * hw_p), 1000
    elif ch == "\u2026":
        r = 43.0 * math.sqrt(wb)
        for cx in (135, 395, 655):
            parts.append(_circle_poly(cx, y_base + r + 2.0, r, 22))
        return union_paths(parts), 790
    elif ch == "\u00b7":
        return _circle_poly(210, 368, 46 * math.sqrt(wb), 22), 420
    elif ch == "\u2022":
        return _circle_poly(255, 368, 78 * math.sqrt(wb), 26), 510
    elif ch == ":":
        r = 45.0 * math.sqrt(wb)
        return union_paths([_circle_poly(185, 452, r, 24), _circle_poly(185, y_base + r + 2.0, r, 24)]), 370
    elif ch == ";":
        r = 45.0 * math.sqrt(wb)
        return union_paths([_circle_poly(185, 452, r, 24), _didone_comma_path(185, y_base + r + 8.0, r, tail_dx=90.0, tail_dy=134.0)]), 370
    elif ch in ("'", "\u2019"):
        r = 37.0 * math.sqrt(wb)
        return _didone_comma_path(104, 736.0, r, tail_dx=64.0, tail_dy=138.0), 180
    elif ch == "`":
        # Sleek tilted Didone teardrop grave accent (angled down-right cleanly!)
        p_g = _didone_teardrop_club(155.0, 774.0, 586.0, 31.0 * math.sqrt(wb), 35.0 * math.sqrt(wb), 8.0 * wb)
        m = skia.Matrix()
        m.setRotate(26.0, 155.0, 680.0)
        p_g.transform(m)
        return p_g, 295
    elif ch == "\u2018":
        r = 37.0 * math.sqrt(wb)
        return _didone_comma_path(112, 736.0, r, tail_dx=64.0, tail_dy=138.0, flip=True), 215
    elif ch == '"':
        p1 = _didone_teardrop_club(142.0, 774.0, 520.0, 24.0 * math.sqrt(wb), 30.0 * math.sqrt(wb), 8.0 * wb)
        p2 = _didone_teardrop_club(282.0, 774.0, 520.0, 24.0 * math.sqrt(wb), 30.0 * math.sqrt(wb), 8.0 * wb)
        return union_paths([p1, p2]), 424
    elif ch == "\u201c":
        if cjk_mode:
            # High-contrast luxury editorial Didone CJK corner bracket `「`!
            w = 44.0 * wb
            h = 22.0 * (0.75 + 0.25 * wb)
            return union_paths([rect_path(182, 435, 182 + w, 785), rect_path(182, 785 - h, 455, 785)]), 475
        p1, _ = draw_punctuation("\u2018", wb, cjk_mode=False)
        p2 = skia.Path(p1); p2.offset(130, 0)
        return union_paths([p1, p2]), 390
    elif ch == "\u201d":
        if cjk_mode:
            # High-contrast luxury editorial Didone CJK corner bracket `」`!
            w = 44.0 * wb
            h = 22.0 * (0.75 + 0.25 * wb)
            return union_paths([rect_path(295 - w, -48, 295, 305), rect_path(20, -48, 295, -48 + h)]), 450
        p1, _ = draw_punctuation("\u2019", wb, cjk_mode=False)
        p2 = skia.Path(p1); p2.offset(130, 0)
        return union_paths([p1, p2]), 370
    elif ch == "(":
        pts = sample_cubic((332, 785), (146, 588), (146, 127), (332, -70), 22)
        n = len(pts)
        scales = [0.42 + 0.62 * math.sin(math.pi * i / (n - 1)) for i in range(n)]
        return smooth_ribbon(pts, hw_p, 62 * wb, width_scales=scales, cap_start="flat", cap_end="flat"), 430
    elif ch == ")":
        pts = sample_cubic((98, 785), (284, 588), (284, 127), (98, -70), 22)
        n = len(pts)
        scales = [0.42 + 0.62 * math.sin(math.pi * i / (n - 1)) for i in range(n)]
        return smooth_ribbon(pts, hw_p, 62 * wb, width_scales=scales, cap_start="flat", cap_end="flat"), 430
    elif ch == "[":
        return union_paths([rect_path(150, -68, 150 + 48 * wb, 775), rect_path(150, 775 - hw_p, 345, 775), rect_path(150, -68, 345, -68 + hw_p)]), 420
    elif ch == "]":
        return union_paths([rect_path(270 - 48 * wb, -68, 270, 775), rect_path(75, 775 - hw_p, 270, 775), rect_path(75, -68, 270, -68 + hw_p)]), 420
    elif ch == "{":
        pts1 = sample_cubic((340, 775), (195, 775), (218, 560), (218, 465), 14)[:-1] + sample_cubic((218, 465), (218, 385), (175, 362), (104, 355), 10)
        pts2 = sample_cubic((104, 355), (175, 348), (218, 325), (218, 245), 10)[:-1] + sample_cubic((218, 245), (218, 150), (195, -68), (340, -68), 14)
        n1, n2 = len(pts1), len(pts2)
        sc1 = [0.65 + 0.35 * math.sin(math.pi * i / (n1 - 1)) for i in range(n1)]
        sc2 = [0.65 + 0.35 * math.sin(math.pi * i / (n2 - 1)) for i in range(n2)]
        tip = _poly_path([(96, 355), (160, 372), (160, 338)])
        return union_paths([
            smooth_ribbon(pts1, hw_p * 0.92, 56 * wb, width_scales=sc1, cap_start="vertical", cap_end="flat"),
            smooth_ribbon(pts2, hw_p * 0.92, 56 * wb, width_scales=sc2, cap_start="flat", cap_end="vertical"),
            tip,
        ]), 420
    elif ch == "}":
        p, adv = draw_punctuation("{", wb, cjk_mode=cjk_mode)
        m = skia.Matrix()
        m.setAll(-1.0, 0.0, adv, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0)
        p.transform(m)
        return p, adv
    elif ch == "/":
        sh_s = horiz_slice_w(360, 855, 34 * wb, 64.0)
        return _poly_path([(455 - sh_s, 785), (455, 785), (95 + sh_s, -70), (95, -70)]), 540
    elif ch == "\\":
        sh_s = horiz_slice_w(360, 855, 58 * wb, 98.0)
        return _poly_path([(95, 785), (95 + sh_s, 785), (455, -70), (455 - sh_s, -70)]), 540
    elif ch == "|":
        return rect_path(210 - 24 * wb, -80, 210 + 24 * wb, 795), 420
    elif ch == "_":
        return rect_path(40, -65 - 0.5 * hw_p, 600, -65 + 0.5 * hw_p), 640
    elif ch == "+":
        return union_paths([rect_path(110, 370 - 0.55 * hw_p, 610, 370 + 0.55 * hw_p), rect_path(360 - 24 * wb, 120, 360 + 24 * wb, 620)]), 720
    elif ch == "=":
        return union_paths([rect_path(110, 470 - 0.55 * hw_p, 610, 470 + 0.55 * hw_p), rect_path(110, 270 - 0.55 * hw_p, 610, 270 + 0.55 * hw_p)]), 720
    elif ch == "<":
        from heiti_engine import miter_chevron
        return miter_chevron((575, 615), (145, 370), (575, 125), 34 * wb), 720
    elif ch == ">":
        from heiti_engine import miter_chevron
        return miter_chevron((145, 615), (575, 370), (145, 125), 34 * wb), 720
    elif ch == "~":
        pts = sample_cubic((90, 355), (240, 505), (460, 225), (620, 385), 20)
        n = len(pts)
        scales = [0.46 + 0.64 * math.sin(math.pi * i / (n - 1)) for i in range(n)]
        return smooth_ribbon(pts, hw_p * 0.95, 58 * wb, width_scales=scales, cap_start="vertical", cap_end="vertical"), 710
    elif ch == "^":
        from heiti_engine import miter_chevron
        return miter_chevron((130, 505), (350, 785), (570, 505), 34 * wb), 700
    elif ch == "*":
        return draw_didone_asterisk(wb), 590
    elif ch == "$":
        parts.append(draw_letter("S", (135, 38, 635, 702), weight_boost=wb))
        parts.append(rect_path(385 - 16 * wb, -68, 385 + 16 * wb, 795))
        return union_paths(parts), 770
    elif ch == "%":
        sh_p = horiz_slice_w(450, 820, 30 * wb, 56.0)
        parts.append(_poly_path([(650 - sh_p, 775), (650, 775), (200 + sh_p, -45), (200, -45)]))
        parts.append(draw_letter("O", (110, 455, 355, 765), weight_boost=wb * 0.90))
        parts.append(draw_letter("O", (495, -40, 740, 270), weight_boost=wb * 0.90))
        return union_paths(parts), 850
    elif ch == "&":
        return draw_didone_ampersand(wb), 820
    elif ch == "#":
        return union_paths([
            rect_path(255 - 24 * wb, -35, 255 + 24 * wb, 755),
            rect_path(525 - 24 * wb, -35, 525 + 24 * wb, 755),
            rect_path(100, 495 - 0.55 * hw_p, 680, 495 + 0.55 * hw_p),
            rect_path(100, 225 - 0.55 * hw_p, 680, 225 + 0.55 * hw_p),
        ]), 780
    elif ch == "@":
        return draw_didone_at(wb), 885
    return skia.Path(), 500


def draw_link_variant(style: str, weight_boost: float = 1.0) -> skia.Path:
    wb = weight_boost
    if style == "none":
        return skia.Path()
    elif style == "flick":
        pts = sample_cubic((-45, 12), (-8, 22), (22, 112), (52, 144), 14)
        n = len(pts)
        scales = [0.22 + 0.72 * math.sin(math.pi * i / (n - 1)) for i in range(n)]
        return smooth_ribbon(pts, 14 * wb, 22 * wb, width_scales=scales)
    elif style == "undertie":
        pts = sample_cubic((-150, -78), (-48, -118), (58, -118), (160, -78), 16)
        n = len(pts)
        scales = [0.18 + 0.86 * (math.sin(math.pi * i / (n - 1)) ** 0.85) for i in range(n)]
        return smooth_ribbon(pts, 14 * wb, 22 * wb, width_scales=scales)
    return skia.Path()
