"""
Tsquare Slab (词方圆衬) — Warm Rounded Woodblock Slab-Serif Engine v1.0.
Clarendon × American Typewriter × Vintage Letterpress Poster warmth inside 1:1 Chinese squares:
  - Softly rounded exterior corners & cushion-pill slab terminals (ZERO harsh razor spikes!)
  - Organic concave bracketed slab serifs smoothly flowing into sturdy stems
  - Smart slot-proportional serif inset so 5-6 letter blocks (QUICK, BROWN, JUMPS, OVER, LAZY)
    stay 100% crisp, airy, and non-colliding even at Bold 700!
  - Unified zero-seam stem + embedded bowl architecture (ZERO mid-height stem cliffs on B/D/P/R!)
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
    _super_rect_4c_pts,
    super_rect_4c,
    super_ring_4c,
    super_ring,
    horiz_slice_w,
    diag_strip,
    smooth_ribbon,
    draw_upright_S_backbone,
    draw_single_stroke_ampersand,
    draw_single_stroke_at,
)


# ---------------------------------------------------------------------------
# Warm Rounded Slab-Serif Geometric Primitives (Y-up, 1000 UPM)
# ---------------------------------------------------------------------------

def rrect(x0: float, y0: float, x1: float, y1: float, r: float) -> skia.Path:
    if x1 < x0:
        x0, x1 = x1, x0
    if y1 < y0:
        y0, y1 = y1, y0
    w, h = x1 - x0, y1 - y0
    if w <= 0.4 or h <= 0.4:
        return skia.Path()
    rr = max(0.0, min(r, 0.46 * w, 0.46 * h))
    if rr < 0.8:
        return rect_path(x0, y0, x1, y1)
    return super_rect_4c(x0, y0, x1, y1, rr, rr, rr, rr, exp=2.08)


def rrect_4c(x0: float, y0: float, x1: float, y1: float, r_tl: float, r_tr: float, r_br: float, r_bl: float) -> skia.Path:
    if x1 < x0:
        x0, x1 = x1, x0
    if y1 < y0:
        y0, y1 = y1, y0
    if (x1 - x0) <= 0.4 or (y1 - y0) <= 0.4:
        return skia.Path()
    return super_rect_4c(x0, y0, x1, y1, r_tl, r_tr, r_br, r_bl, exp=2.08)


def slab_serif(
    x_st0: float, x_st1: float, y_edge: float,
    sh: float, ext_l: float, ext_r: float,
    side: str = "bot", bracket: float = 0.42,
) -> skia.Path:
    """
    Signature Warm Rounded Bracketed Slab Serif:
    - Pill-rounded outer slab tips (r ≈ 0.40*sh)
    - Smooth concave quadratic brackets curving tangentially into stem walls [x_st0, x_st1]
    - Guaranteed flush with y_edge and zero self-intersections!
    """
    x_l = x_st0 - max(0.0, ext_l)
    x_r = x_st1 + max(0.0, ext_r)
    r = min(sh * 0.42, max(0.0, 0.46 * (x_r - x_l)))
    b_h = sh * bracket
    b_l = min(ext_l * 0.62, b_h * 1.15) if ext_l > 2.0 else 0.0
    b_r = min(ext_r * 0.62, b_h * 1.15) if ext_r > 2.0 else 0.0

    # Base rounded slab bar
    if side == "bot":
        bar = rrect(x_l, y_edge, x_r, y_edge + sh, r)
        parts = [bar]
        if b_l > 1.0:
            # Concave fillet on top-left joining stem wall x_st0
            f_pts = [(x_st0 - b_l, y_edge + sh * 0.60), (x_st0 + 1.5, y_edge + sh * 0.60), (x_st0 + 1.5, y_edge + sh + b_h)]
            f_pts.extend(sample_quad((x_st0, y_edge + sh + b_h), (x_st0, y_edge + sh), (x_st0 - b_l, y_edge + sh), 6))
            parts.append(_poly_path(f_pts))
        if b_r > 1.0:
            f_pts = [(x_st1 - 1.5, y_edge + sh + b_h), (x_st1 - 1.5, y_edge + sh * 0.60), (x_st1 + b_r, y_edge + sh * 0.60)]
            f_pts.extend(sample_quad((x_st1 + b_r, y_edge + sh), (x_st1, y_edge + sh), (x_st1, y_edge + sh + b_h), 6))
            parts.append(_poly_path(f_pts))
    else:
        bar = rrect(x_l, y_edge - sh, x_r, y_edge, r)
        parts = [bar]
        if b_l > 1.0:
            f_pts = [(x_st0 + 1.5, y_edge - sh - b_h), (x_st0 + 1.5, y_edge - sh * 0.60), (x_st0 - b_l, y_edge - sh * 0.60)]
            f_pts.extend(sample_quad((x_st0 - b_l, y_edge - sh), (x_st0, y_edge - sh), (x_st0, y_edge - sh - b_h), 6))
            parts.append(_poly_path(f_pts))
        if b_r > 1.0:
            f_pts = [(x_st1 + b_r, y_edge - sh * 0.60), (x_st1 - 1.5, y_edge - sh * 0.60), (x_st1 - 1.5, y_edge - sh - b_h)]
            f_pts.extend(sample_quad((x_st1, y_edge - sh - b_h), (x_st1, y_edge - sh), (x_st1 + b_r, y_edge - sh), 6))
            parts.append(_poly_path(f_pts))
    return union_paths(parts)


def slab_beak(x_outer: float, y_edge: float, bar_h: float, beak_w: float, drop_h: float, side: str = "top", align: str = "right") -> skia.Path:
    """
    Warm Rounded Hanging/Rising Slab Beak on arm ends (T, E, F, L, Z):
    - Drops smoothly downward (side='top') or rises smoothly upward (side='bot') with a rounded pill tip
      and soft concave inner bracket joining the horizontal arm!
    """
    r = min(beak_w * 0.42, (bar_h + drop_h) * 0.36)
    if align == "right":
        bx0, bx1 = x_outer - beak_w, x_outer
    else:
        bx0, bx1 = x_outer, x_outer + beak_w
    if side == "top":
        return rrect(bx0, y_edge - bar_h - drop_h, bx1, y_edge, r)
    else:
        return rrect(bx0, y_edge, bx1, y_edge + bar_h + drop_h, r)


def slab_bowl_attached(
    x_join: float, y0: float, x1: float, y1: float,
    vw_r: float, hw_b: float, hw_t: float,
    rx_r: float, ry_b: float, ry_t: float,
    exp: float = 2.34,
) -> skia.Path:
    """
    Seamless open right-facing rounded slab bowl rooted inside stem core at x_join.
    ZERO duplicate left vertical wall -> ZERO mid-height stem step on B, D, P, R!
    """
    w = max(1.0, x1 - x_join)
    h = max(1.0, y1 - y0)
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
    irx = max(0.0, min(rx - vw_r * 0.84, iw * 0.92)) if rx > 1.2 else 0.0
    iry_b = max(0.0, min(ry_b_c - hw_b * 0.84, ih * 0.48)) if ry_b_c > 1.2 else 0.0
    iry_t = max(0.0, min(ry_t_c - hw_t * 0.84, ih * 0.48)) if ry_t_c > 1.2 else 0.0
    if iry_b + iry_t > ih * 0.96:
        s = (ih * 0.96) / (iry_b + iry_t)
        iry_b *= s
        iry_t *= s

    in_exp = max(2.04, exp - 0.14)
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


def rounded_ribbon(
    backbone: list[tuple[float, float]],
    hw: float, vw: float,
    width_scales: list[float] | None = None,
    cap_start_round: bool = True,
    cap_end_round: bool = True,
) -> skia.Path:
    """Smooth ribbon with optional organic rounded pill end-caps (vintage letterpress warmth!)."""
    p = smooth_ribbon(backbone, hw, vw, width_scales=width_scales, cap_start="flat", cap_end="flat")
    parts = [p]
    if len(backbone) >= 2:
        if cap_start_round:
            tx, ty = backbone[1][0] - backbone[0][0], backbone[1][1] - backbone[0][1]
            L = max(1e-6, math.hypot(tx, ty))
            w0 = math.hypot(hw * (tx / L), vw * (ty / L)) * (width_scales[0] if width_scales else 1.0)
            c0 = skia.Path()
            c0.addCircle(backbone[0][0], backbone[0][1], 0.49 * w0)
            parts.append(c0)
        if cap_end_round:
            tx, ty = backbone[-1][0] - backbone[-2][0], backbone[-1][1] - backbone[-2][1]
            L = max(1e-6, math.hypot(tx, ty))
            w1 = math.hypot(hw * (tx / L), vw * (ty / L)) * (width_scales[-1] if width_scales else 1.0)
            c1 = skia.Path()
            c1.addCircle(backbone[-1][0], backbone[-1][1], 0.49 * w1)
            parts.append(c1)
    return union_paths(parts)


# ---------------------------------------------------------------------------
# Optical Stroke Weight Calculator (Warm Letterpress Vintage Slab Density!)
# ---------------------------------------------------------------------------

def calc_slab_weights(x0: float, y0: float, x1: float, y1: float, role: str = "normal") -> tuple[float, float]:
    w = max(40.0, x1 - x0)
    h = max(40.0, y1 - y0)
    min_dim = min(w, h)
    eff = 0.55 * math.sqrt(w * h) + 0.45 * min_dim

    if role == "enclosure":
        return 74.0, 82.0

    t = max(0.0, min(1.0, (eff - 190.0) / 590.0))
    vw = 44.5 + 60.5 * (t ** 0.78)
    hw = vw * 0.90

    vw = min(vw, w * 0.258)
    hw = min(hw, h * 0.210)
    hw = min(hw, vw * 0.92)
    return max(20.0, hw), max(24.0, vw)


_SLAB_MAX_ASPECT = {
    "I": 1.10, "J": 1.40, "P": 1.50, "B": 1.50, "R": 1.55, "F": 1.60,
    "O": 1.65, "Q": 1.60, "C": 1.65, "G": 1.60, "S": 1.18, "U": 1.60,
    "A": 1.80, "V": 1.80, "X": 1.80, "Y": 1.80, "Z": 1.85,
}


# ---------------------------------------------------------------------------
# 26 Tsquare Slab Rounded Serif Latin Letters
# ---------------------------------------------------------------------------

def draw_letter(ch: str, box: tuple[float, float, float, float], weight_boost: float = 1.0, bar_frac: float | None = None, join_frac: float | None = None, keystone: bool = False, ref_box: tuple[float, float, float, float] | None = None) -> skia.Path:
    ch = ch.upper()
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    max_ar = _SLAB_MAX_ASPECT.get(ch)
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
        hw, vw = calc_slab_weights(ref_box[0], ref_box[1], ref_box[2], ref_box[3])
    elif ch == "I" and (x1 - x0) < (y1 - y0) * 0.38:
        w_ref = max(x1 - x0, (y1 - y0) * 0.36)
        h_ref = y1 - y0
        hw, vw = calc_slab_weights(0.0, y0, w_ref, y1)
    else:
        w_ref = x1 - x0
        h_ref = y1 - y0
        hw, vw = calc_slab_weights(x0, y0, x1, y1)
    max_vw_r = 0.292 if weight_boost > 1.32 else (0.278 if weight_boost > 1.18 else 0.262)
    max_hw_r = 0.255 if weight_boost > 1.32 else (0.230 if weight_boost > 1.18 else 0.212)
    hw = min(hw * weight_boost, max(18.0, h_ref * max_hw_r))
    vw = min(vw * weight_boost, max(21.5, w_ref * max_vw_r))
    if ch == "I":
        vw = min(vw, (x1 - x0) * 0.56)
    hw = min(hw, vw * 0.92)

    W = max(8.0, x1 - x0)
    H = max(8.0, y1 - y0)
    MX = 0.5 * (x0 + x1)
    MY = 0.5 * (y0 + y1)
    ovs_r = min(13.0, H * 0.016)
    ovs_p = min(8.0, H * 0.010)

    # Disciplined chunky rounded slab serif metrics scaled proportionally to slot size (NEVER collides in 6-letter blocks!)
    sh = max(16.0, min(hw * 0.92, H * 0.155))
    ext = min(vw * 0.66, W * 0.155)
    ext_in = min(vw * 0.54, W * 0.125)
    rc = min(vw * 0.28, hw * 0.30, 20.0)  # Signature warm rounded exterior corner radius!
    parts: list[skia.Path] = []

    if ch == "A":
        y_top = y1 + ovs_p
        H_a = y_top - y0
        is_narrow_a = H_a > 1.35 * W
        ax0 = x0 + ext * (0.34 if is_narrow_a else 0.64)
        ax1 = x1 - ext * (0.34 if is_narrow_a else 0.64)
        aW = max(vw * 2.2, ax1 - ax0)
        apex_w = min(vw * (0.94 if is_narrow_a else 1.14), aW * 0.23)
        dx_leg = (MX - 0.5 * apex_w) - ax0
        leg_h = max(apex_w * 0.56, horiz_slice_w(dx_leg, H_a, vw * (0.82 if is_narrow_a else 0.94), aW * (0.255 if is_narrow_a else 0.33)))
        leg_l = _poly_path([(MX - 0.5 * apex_w, y_top), (MX - 0.5 * apex_w + leg_h * 0.90, y_top), (ax0 + leg_h, y0), (ax0, y0)])
        leg_r = _poly_path([(MX + 0.5 * apex_w - leg_h * 0.90, y_top), (MX + 0.5 * apex_w, y_top), (ax1, y0), (ax1 - leg_h, y0)])
        leg_l = clip_left_of(leg_l, (MX + 0.5 * apex_w, y_top), (ax1, y0), y0 - 20, y_top + 20, x0 - 80)
        leg_r = clip_right_of(leg_r, (MX - 0.5 * apex_w, y_top), (ax0, y0), y0 - 20, y_top + 20, x1 + 80)
        parts.append(clip_box(leg_l, x0, y0, x1, y_top))
        parts.append(clip_box(leg_r, x0, y0, x1, y_top))
        # Softly rounded top cap on A apex
        parts.append(rrect(MX - 0.52 * apex_w, y_top - sh * 0.88, MX + 0.52 * apex_w, y_top, rc * 0.8))
        # Warm rounded bilateral bottom foot slabs (trimmed inner feet in narrow slots or pavilion keystone mode!)
        in_gap = max(0.0, (ax1 - leg_h) - (ax0 + leg_h))
        in_e = 0.0 if keystone else min(ext_in * (0.42 if is_narrow_a else 0.72), in_gap * 0.28)
        out_e = ext * (0.54 if is_narrow_a else 0.68)
        parts.append(slab_serif(ax0, ax0 + leg_h, y0, sh, out_e, in_e, side="bot", bracket=0.0))
        parts.append(slab_serif(ax1 - leg_h, ax1, y0, sh, in_e, out_e, side="bot", bracket=0.0))
        bar_h = hw * (0.82 if is_narrow_a else 0.88)
        bar_y0 = y0 + (bar_frac if bar_frac is not None else (0.265 if is_narrow_a else 0.28)) * H
        t_bar = (bar_y0 + 0.5 * bar_h - y0) / H_a
        bx_l = ax0 + t_bar * dx_leg + leg_h * 0.22
        bx_r = ax1 - t_bar * dx_leg - leg_h * 0.22
        parts.append(rect_path(bx_l, bar_y0, bx_r, bar_y0 + bar_h))

    elif ch == "B":
        sx = x0 + ext * 0.75
        x_join = sx + 0.50 * vw
        mid_y = y0 + 0.52 * H
        hw_m = hw * 0.88
        u_y0, l_y1 = mid_y - 0.50 * hw_m, mid_y + 0.50 * hw_m
        ux1 = x1 - 0.05 * W
        uh, lh = y1 - u_y0, l_y1 - y0
        parts.append(rect_path(sx, y0, sx + vw, y1))
        parts.append(slab_serif(sx, sx + vw, y1, sh, ext * 0.75, 0.0, side="top", bracket=0.36))
        parts.append(slab_serif(sx, sx + vw, y0, sh, ext * 0.75, 0.0, side="bot", bracket=0.36))
        parts.append(slab_bowl_attached(x_join, u_y0, ux1, y1, vw * 0.94, hw_m, hw * 0.96, min((ux1 - sx) * 0.54, uh * 0.48), uh * 0.48, uh * 0.48, exp=2.34))
        parts.append(slab_bowl_attached(x_join, y0, x1, l_y1, vw * 0.98, hw * 0.98, hw_m, min((x1 - sx) * 0.54, lh * 0.48), lh * 0.48, lh * 0.48, exp=2.34))

    elif ch == "C":
        cy0, cy1 = y0 - ovs_r, y1 + ovs_r
        cH = cy1 - cy0
        rx, ry = min(W * 0.46, cH * 0.44), min(cH * 0.43, W * 0.48)
        ring = super_ring(x0, cy0, x1, cy1, vw, hw, rx, rx, ry, ry, exp=2.38)
        cut_top = cy1 - max(hw * 1.15, min(ry * 0.82, cH * 0.30))
        cut_bot = cy0 + max(hw * 1.15, min(ry * 0.82, cH * 0.30))
        if cut_top <= cut_bot + 10.0:
            cut_top, cut_bot = MY + 0.14 * cH, MY - 0.14 * cH
        ring = diff_path(ring, rect_path(MX + 0.02 * W, cut_bot, x1 + 40.0, cut_top))
        parts.append(ring)
        # Warm rounded slab beak terminals on C upper & lower ends!
        bk_w = min(vw * 0.96, W * 0.22)
        parts.append(rrect(x1 - bk_w, cut_top - sh * 0.18, x1, min(cy1 - ry * 0.35, cut_top + sh * 0.95), rc))
        parts.append(rrect(x1 - bk_w, max(cy0 + ry * 0.35, cut_bot - sh * 0.95), x1, cut_bot + sh * 0.18, rc))

    elif ch == "D":
        sx = x0 + ext * 0.75
        x_join = sx + 0.50 * vw
        rx_r, ry = min((x1 - sx) * 0.58, H * 0.46), min(H * 0.44, (x1 - sx) * 0.54)
        parts.append(rect_path(sx, y0, sx + vw, y1))
        parts.append(slab_serif(sx, sx + vw, y1, sh, ext * 0.75, 0.0, side="top", bracket=0.36))
        parts.append(slab_serif(sx, sx + vw, y0, sh, ext * 0.75, 0.0, side="bot", bracket=0.36))
        parts.append(slab_bowl_attached(x_join, y0, x1, y1, vw * 0.98, hw, hw, rx_r, ry, ry, exp=2.34))

    elif ch == "E":
        sx = x0 + ext * 0.72
        parts.append(rect_path(sx, y0, sx + vw, y1))
        parts.append(slab_serif(sx, sx + vw, y1, sh, ext * 0.72, 0.0, side="top", bracket=0.34))
        parts.append(slab_serif(sx, sx + vw, y0, sh, ext * 0.72, 0.0, side="bot", bracket=0.34))
        # Top, mid, bottom rounded bars with vintage rounded beaks!
        parts.append(rrect(sx, y1 - hw, x1, y1, rc))
        drop_e = min(hw * 0.62, H * 0.11)
        beak_w = min(vw * 0.88, W * 0.22)
        parts.append(slab_beak(x1, y1, hw, beak_w, drop_e, side="top", align="right"))
        mid_y = y0 + 0.51 * H
        mx_r = x1 - 0.11 * W
        parts.append(rrect(sx + 0.20 * vw, mid_y - 0.46 * hw, mx_r, mid_y + 0.46 * hw, rc))
        parts.append(rrect(mx_r - beak_w * 0.82, mid_y - 0.46 * hw - drop_e * 0.42, mx_r, mid_y + 0.46 * hw + drop_e * 0.42, rc))
        parts.append(rrect(sx, y0, x1, y0 + hw, rc))
        parts.append(slab_beak(x1, y0, hw, beak_w, drop_e, side="bot", align="right"))

    elif ch == "F":
        sx = x0 + ext * 0.78
        parts.append(rect_path(sx, y0, sx + vw, y1))
        parts.append(slab_serif(sx, sx + vw, y1, sh, ext * 0.78, 0.0, side="top", bracket=0.34))
        parts.append(slab_serif(sx, sx + vw, y0, sh, ext * 0.78, min(ext_in, W * 0.12), side="bot", bracket=0.40))
        parts.append(rrect(sx, y1 - hw, x1, y1, rc))
        drop_f = min(hw * 0.68, H * 0.12)
        beak_w = min(vw * 0.90, W * 0.22)
        parts.append(slab_beak(x1, y1, hw, beak_w, drop_f, side="top", align="right"))
        mid_y = y0 + 0.50 * H
        mx_r = x1 - 0.12 * W
        parts.append(rrect(sx + 0.20 * vw, mid_y - 0.46 * hw, mx_r, mid_y + 0.46 * hw, rc))
        parts.append(rrect(mx_r - beak_w * 0.80, mid_y - 0.46 * hw - drop_f * 0.42, mx_r, mid_y + 0.46 * hw + drop_f * 0.42, rc))

    elif ch == "G":
        gy0, gy1 = y0 - ovs_r, y1 + ovs_r
        gH = gy1 - gy0
        rx, ry = min(W * 0.46, gH * 0.44), min(gH * 0.43, W * 0.48)
        ring = super_ring(x0, gy0, x1, gy1, vw, hw, rx, rx, ry, ry, exp=2.38)
        mid_y = gy0 + 0.48 * gH
        cut_top = gy1 - max(hw * 1.15, min(ry * 0.80, gH * 0.29))
        cut_bot = mid_y + 0.46 * hw
        if cut_top > cut_bot + 4.0:
            ring = diff_path(ring, rect_path(MX + 0.02 * W, cut_bot, x1 + 40.0, cut_top))
        else:
            ring = diff_path(ring, rect_path(MX + 0.02 * W, mid_y + 0.25 * hw, x1 + 40.0, gy1 - hw * 1.05))
        parts.append(ring)
        # Warm rounded upper beak + rounded horizontal crossbar spur (flush top edge -> ZERO notch!)
        bk_w = min(vw * 0.94, W * 0.22)
        parts.append(rrect(x1 - bk_w, cut_top - sh * 0.16, x1, min(gy1 - ry * 0.35, cut_top + sh * 0.92), rc))
        parts.append(rrect(MX - 0.05 * W, mid_y - 0.46 * hw, x1, mid_y + 0.46 * hw, rc))

    elif ch == "H":
        sx_l = x0 + ext * 0.72
        sx_r = x1 - ext * 0.72 - vw
        in_e = min(ext_in * 0.82, max(0.0, (sx_r - (sx_l + vw)) * 0.28))
        parts.append(rect_path(sx_l, y0, sx_l + vw, y1))
        parts.append(rect_path(sx_r, y0, sx_r + vw, y1))
        parts.append(slab_serif(sx_l, sx_l + vw, y1, sh, ext * 0.72, in_e, side="top", bracket=0.38))
        parts.append(slab_serif(sx_l, sx_l + vw, y0, sh, ext * 0.72, in_e, side="bot", bracket=0.38))
        parts.append(slab_serif(sx_r, sx_r + vw, y1, sh, in_e, ext * 0.72, side="top", bracket=0.38))
        parts.append(slab_serif(sx_r, sx_r + vw, y0, sh, in_e, ext * 0.72, side="bot", bracket=0.38))
        mid_y = y0 + 0.51 * H
        parts.append(rect_path(sx_l + 0.2 * vw, mid_y - 0.46 * hw, sx_r + 0.8 * vw, mid_y + 0.46 * hw))

    elif ch == "I":
        cap_w = min(W, max(W * 0.78, vw * 2.55))
        e_i = max(0.0, 0.5 * (cap_w - vw))
        parts.append(rect_path(MX - 0.5 * vw, y0, MX + 0.5 * vw, y1))
        parts.append(slab_serif(MX - 0.5 * vw, MX + 0.5 * vw, y1, sh, e_i, e_i, side="top", bracket=0.40))
        parts.append(slab_serif(MX - 0.5 * vw, MX + 0.5 * vw, y0, sh, e_i, e_i, side="bot", bracket=0.40))

    elif ch == "J":
        # Warm rounded J with top slab serif + curved tail ending in a cozy rounded drop terminal (Image 1 JUMPS!)
        jy0 = y0 - ovs_r
        jH = y1 - jy0
        sx = x1 - ext * 0.75 - vw
        jx_c = sx + 0.50 * vw
        parts.append(slab_serif(sx, sx + vw, y1, sh, min(ext * 0.95, W * 0.20), ext * 0.75, side="top", bracket=0.38))
        pts_j = (
            [(jx_c, y1 - 0.5 * sh)]
            + sample_cubic(
                (jx_c, jy0 + 0.34 * jH),
                (jx_c, jy0 + 0.04 * jH),
                (x0 + 0.52 * vw, jy0 + 0.04 * jH),
                (x0 + 0.52 * vw, jy0 + 0.24 * jH),
                18,
            )
        )
        parts.append(rounded_ribbon(pts_j, hw * 0.98, vw * 0.98, cap_start_round=False, cap_end_round=True))

    elif ch == "K":
        sx = x0 + ext * 0.72
        rx_end = x1 - ext * 0.55
        parts.append(rect_path(sx, y0, sx + vw, y1))
        parts.append(slab_serif(sx, sx + vw, y1, sh, ext * 0.72, min(ext_in * 0.75, W * 0.09), side="top", bracket=0.36))
        parts.append(slab_serif(sx, sx + vw, y0, sh, ext * 0.72, min(ext_in * 0.85, W * 0.11), side="bot", bracket=0.36))
        # True constant-width parallel diagonal bands (ZERO wedge taper in wide-flat slots like LOOK/BOOK!)
        ky_meet = y0 + 0.36 * H
        p_u0 = (sx + 0.72 * vw, ky_meet)
        dx_est = max(12.0, rx_end - p_u0[0] - 0.55 * vw)
        dy_u = max(12.0, y1 - ky_meet)
        L_u = math.hypot(dx_est, dy_u)
        sw_u = math.hypot(hw * 0.94 * (dx_est / L_u), vw * 0.92 * (dy_u / L_u))
        u_h = min(sw_u * L_u / dy_u, (rx_end - sx - vw) * 0.42)
        p_u1 = (rx_end - 0.50 * u_h, y1)
        upper_arm = diag_strip(p_u0, p_u1, sw_u, ext=max(sw_u * 2.4, 140.0))
        parts.append(clip_box(upper_arm, sx + 0.45 * vw, y0, rx_end, y1))

        t_j = 0.32
        jx = p_u0[0] + t_j * (p_u1[0] - p_u0[0])
        jy = p_u0[1] + t_j * (p_u1[1] - p_u0[1])
        dx_l = max(12.0, rx_end - jx - 0.50 * vw)
        dy_l = max(12.0, jy - y0)
        L_l = math.hypot(dx_l, dy_l)
        sw_l = math.hypot(hw * 0.95 * (dx_l / L_l), vw * 0.94 * (dy_l / L_l))
        l_h = min(sw_l * L_l / dy_l, (rx_end - sx - vw) * 0.44)
        p_l1 = (rx_end - 0.50 * l_h, y0)
        lower_leg = diag_strip((jx, jy), p_l1, sw_l, ext=max(sw_l * 2.4, 140.0))
        # Clip cleanly below upper_arm's upper-left boundary so zero spur pokes above the arm!
        dux, duy = p_u1[0] - p_u0[0], p_u1[1] - p_u0[1]
        ul = max(1e-6, math.hypot(dux, duy))
        nx_u, ny_u = -duy / ul, dux / ul  # points up-left
        ax0, ay0 = p_u0[0] + nx_u * (0.48 * sw_u), p_u0[1] + ny_u * (0.48 * sw_u)
        ax1, ay1 = p_u1[0] + nx_u * (0.48 * sw_u), p_u1[1] + ny_u * (0.48 * sw_u)
        halfplane = _poly_path([(x0 - 80, y0 - 80), (x1 + 80, y0 - 80), (x1 + 80, y1 + 80), (ax1, ay1), (ax0, ay0), (x0 - 80, ay0)])
        leg_c = skia.Op(lower_leg, halfplane, skia.PathOp.kIntersect_PathOp)
        parts.append(clip_box(leg_c if leg_c is not None else lower_leg, sx + 0.45 * vw, y0, rx_end, y1))
        parts.append(slab_serif(rx_end - u_h, rx_end, y1, sh, min(ext_in * 0.45, W * 0.07), ext * 0.52, side="top", bracket=0.0))
        parts.append(slab_serif(rx_end - l_h, rx_end, y0, sh, min(ext_in * 0.45, W * 0.07), ext * 0.52, side="bot", bracket=0.0))

    elif ch == "L":
        sx = x0 + ext * 0.72
        parts.append(rect_path(sx, y0, sx + vw, y1))
        parts.append(slab_serif(sx, sx + vw, y1, sh, ext * 0.72, min(ext_in, W * 0.12), side="top", bracket=0.38))
        parts.append(slab_serif(sx, sx + vw, y0, sh, ext * 0.72, 0.0, side="bot", bracket=0.34))
        parts.append(rrect(sx, y0, x1, y0 + hw, rc))
        drop_l = min(hw * 0.72, H * 0.14)
        beak_w = min(vw * 0.92, W * 0.22)
        parts.append(slab_beak(x1, y0, hw, beak_w, drop_l, side="bot", align="right"))

    elif ch == "M":
        vw_m = min(vw * 0.92, W * 0.225)
        e_m = min(ext * 0.62, W * 0.085)
        sx_l = x0 + e_m
        sx_r = x1 - e_m - vw_m
        parts.append(rect_path(sx_l, y0, sx_l + vw_m, y1))
        parts.append(rect_path(sx_r, y0, sx_r + vw_m, y1))
        in_m = min(ext_in * 0.55, W * 0.065)
        parts.append(slab_serif(sx_l, sx_l + vw_m, y1, sh, e_m, 0.0, side="top", bracket=0.30))
        parts.append(slab_serif(sx_l, sx_l + vw_m, y0, sh, e_m, in_m, side="bot", bracket=0.34))
        parts.append(slab_serif(sx_r, sx_r + vw_m, y1, sh, 0.0, e_m, side="top", bracket=0.30))
        parts.append(slab_serif(sx_r, sx_r + vw_m, y0, sh, in_m, e_m, side="bot", bracket=0.34))
        vy = y0 + 0.18 * H
        apex_w = min(vw_m * 1.02, W * 0.19)
        dx_m = (MX - 0.5 * apex_w) - sx_l
        dm_top = max(apex_w * 0.56, horiz_slice_w(dx_m, y1 - vy, vw_m * 0.90, W * 0.27))
        dm_bot = max(apex_w * 0.56, dm_top * 0.92)
        dl_p = _poly_path([(sx_l + 0.06 * vw_m, y1), (sx_l + dm_top, y1), (MX - 0.5 * apex_w + dm_bot, vy), (MX - 0.5 * apex_w, vy)])
        dr_p = _poly_path([(sx_r + vw_m - dm_top, y1), (sx_r + 0.94 * vw_m, y1), (MX + 0.5 * apex_w, vy), (MX + 0.5 * apex_w - dm_bot, vy)])
        dl_p = clip_left_of(dl_p, (sx_r + 0.94 * vw_m, y1), (MX + 0.5 * apex_w, vy), vy - 20, y1 + 20, x0 - 80)
        dr_p = clip_right_of(dr_p, (sx_l + 0.06 * vw_m, y1), (MX - 0.5 * apex_w, vy), vy - 20, y1 + 20, x1 + 80)
        parts.append(clip_box(dl_p, sx_l, vy, sx_r + vw_m, y1))
        parts.append(clip_box(dr_p, sx_l, vy, sx_r + vw_m, y1))

    elif ch == "N":
        vw_n = min(vw * 0.94, W * 0.235)
        e_n = min(ext * 0.68, W * 0.095)
        sx_l = x0 + e_n
        sx_r = x1 - e_n - vw_n
        in_n = min(ext_in * 0.65, max(0.0, (sx_r - (sx_l + vw_n)) * 0.28))
        parts.append(rect_path(sx_l, y0, sx_l + vw_n, y1))
        parts.append(rect_path(sx_r, y0, sx_r + vw_n, y1))
        parts.append(slab_serif(sx_l, sx_l + vw_n, y1, sh, e_n, 0.0, side="top", bracket=0.32))
        parts.append(slab_serif(sx_l, sx_l + vw_n, y0, sh, e_n, in_n, side="bot", bracket=0.36))
        parts.append(slab_serif(sx_r, sx_r + vw_n, y1, sh, in_n, e_n, side="top", bracket=0.36))
        parts.append(rrect(sx_r, y0, sx_r + vw_n, y0 + sh * 1.2, rc * 0.7))
        dn_h = max(vw_n, horiz_slice_w(sx_r - sx_l, H, vw_n * 0.92, W * 0.34))
        parts.append(clip_box(_poly_path([(sx_l + 0.06 * vw_n, y1), (sx_l + dn_h, y1), (sx_r + 0.94 * vw_n, y0), (sx_r + vw_n - dn_h, y0)]), sx_l, y0, sx_r + vw_n, y1))

    elif ch == "O":
        oy0, oy1 = y0 - ovs_r, y1 + ovs_r
        oH = oy1 - oy0
        rx, ry = min(W * 0.47, oH * 0.46), min(oH * 0.45, W * 0.48)
        parts.append(super_ring(x0, oy0, x1, oy1, vw, hw, rx, rx, ry, ry, exp=2.36))

    elif ch == "P":
        sx = x0 + ext * 0.75
        x_join = sx + 0.50 * vw
        py0 = y0 + 0.39 * H
        bh_p = y1 - py0
        parts.append(rect_path(sx, y0, sx + vw, y1))
        parts.append(slab_serif(sx, sx + vw, y1, sh, ext * 0.75, 0.0, side="top", bracket=0.34))
        parts.append(slab_serif(sx, sx + vw, y0, sh, ext * 0.75, min(ext_in, W * 0.12), side="bot", bracket=0.38))
        parts.append(slab_bowl_attached(x_join, py0, x1, y1, vw * 0.96, hw, hw, min((x1 - sx) * 0.54, bh_p * 0.48), bh_p * 0.48, bh_p * 0.48, exp=2.34))

    elif ch == "Q":
        # Lush warm superellipse O + signature rounded curved bottom Q tail (Image 1 QUICK!)
        parts.append(draw_letter("O", (x0, y0, x1, y1), weight_boost=weight_boost))
        tw = min(vw * 0.86, hw * 0.94, W * 0.28)
        p0 = (MX + 0.02 * W, y0 + 0.10 * H)
        p1 = (MX + 0.12 * W, y0 - 0.05 * H)
        p2 = (min(x1 - 0.45 * tw, MX + 0.34 * W), y0 - 0.08 * H)
        pts_q = sample_quad(p0, p1, p2, 14)
        parts.append(rounded_ribbon(pts_q, tw, tw, cap_start_round=True, cap_end_round=True))

    elif ch == "R":
        sx = x0 + ext * 0.75
        x_join = sx + 0.50 * vw
        py0 = y0 + 0.43 * H
        bh_r = y1 - py0
        parts.append(rect_path(sx, y0, sx + vw, y1))
        parts.append(slab_serif(sx, sx + vw, y1, sh, ext * 0.75, 0.0, side="top", bracket=0.34))
        parts.append(slab_serif(sx, sx + vw, y0, sh, ext * 0.75, min(ext_in * 0.88, W * 0.10), side="bot", bracket=0.38))
        parts.append(slab_bowl_attached(x_join, py0, x1 - 0.04 * W, y1, vw * 0.95, hw, hw, min((x1 - sx) * 0.53, bh_r * 0.48), bh_r * 0.48, bh_r * 0.48, exp=2.34))
        # Curved warm R leg ending in an adorable rounded right slab foot!
        leg_x0 = sx + 0.50 * (x1 - sx)
        leg_x1 = x1 - 0.50 * vw - ext * 0.42
        leg_top = py0 + 0.52 * hw
        pts_r = sample_cubic(
            (leg_x0, leg_top),
            (min(leg_x1, leg_x0 + 0.24 * W), leg_top - 0.02 * H),
            (leg_x1, y0 + 0.28 * H),
            (leg_x1, y0 + 0.45 * sh),
            16,
        )
        parts.append(clip_box(smooth_ribbon(pts_r, hw * 0.95, vw * 0.95, cap_start="flat", cap_end="horizontal"), x0, y0, x1 + 30.0, py0 + hw))
        parts.append(slab_serif(leg_x1 - 0.48 * vw, leg_x1 + 0.48 * vw, y0, sh, min(ext_in * 0.40, W * 0.06), ext * 0.46, side="bot", bracket=0.32))

    elif ch == "S":
        sy0, sy1 = y0 - ovs_r, y1 + ovs_r
        sH = sy1 - sy0
        pts, scales = draw_upright_S_backbone(x0, sy0, x1, sy1, vw, hw)
        s_rib = clip_box(rounded_ribbon(pts, hw * 0.96, vw * 0.96, width_scales=scales, cap_start_round=True, cap_end_round=True), x0 - 40.0, sy0 - 10.0, x1 + 40.0, sy1 + 10.0)
        parts.append(s_rib)
        # Signature chunky rounded vertical slab beaks flush with S's outer curve flanks (ZERO inner dent!)
        bk_w = min(vw * 0.84, W * 0.20)
        parts.append(rrect(pts[0][0] + 0.48 * vw - bk_w, pts[0][1] - 0.12 * sh, pts[0][0] + 0.48 * vw, min(sy1 - 0.03 * sH, pts[0][1] + 0.88 * sh), rc * 0.80))
        parts.append(rrect(pts[-1][0] - 0.48 * vw, max(sy0 + 0.03 * sH, pts[-1][1] - 0.88 * sh), pts[-1][0] - 0.48 * vw + bk_w, pts[-1][1] + 0.12 * sh, rc * 0.80))

    elif ch == "T":
        # Iconic Image-1 T: thick rounded top beam + chunky rounded hanging beaks on BOTH ends + grounded bottom slab!
        parts.append(rrect(x0, y1 - hw, x1, y1, rc))
        drop_t = min(hw * 0.72, H * 0.14)
        beak_w = min(vw * 0.92, W * 0.20)
        parts.append(slab_beak(x0, y1, hw, beak_w, drop_t, side="top", align="left"))
        parts.append(slab_beak(x1, y1, hw, beak_w, drop_t, side="top", align="right"))
        parts.append(rect_path(MX - 0.50 * vw, y0, MX + 0.50 * vw, y1 - 0.2 * hw))
        if not keystone:
            e_t = min(ext * 1.12, W * 0.20)
            parts.append(slab_serif(MX - 0.50 * vw, MX + 0.50 * vw, y0, sh, e_t, e_t, side="bot", bracket=0.42))
        else:
            parts.append(rrect(MX - 0.50 * vw, y0, MX + 0.50 * vw, y0 + sh * 1.4, rc))

    elif ch == "U":
        uy0 = y0 - ovs_r
        uH = y1 - uy0
        e_u = min(ext * 0.68, W * 0.10)
        ux0, ux1 = x0 + e_u, x1 - e_u
        uW = max(vw * 2.2, ux1 - ux0)
        rx, ry = min(uW * 0.48, uH * 0.44), min(uH * 0.42, uW * 0.48)
        outer = super_rect_4c(ux0, uy0, ux1, y1, 0.0, 0.0, (rx, ry), (rx, ry), exp=2.36)
        ix0, iy0, ix1 = ux0 + vw, uy0 + hw, ux1 - vw
        if ix1 > ix0 + 1.0:
            inner = super_rect_4c(ix0, iy0, ix1, y1 + 30.0, 0.0, 0.0, (max(0.0, rx - vw * 0.86), max(0.0, ry - hw * 0.86)), (max(0.0, rx - vw * 0.86), max(0.0, ry - hw * 0.86)), exp=2.22)
            parts.append(diff_path(outer, inner))
        else:
            parts.append(outer)
        in_u = min(ext_in * 0.68, max(0.0, (ix1 - ix0) * 0.26))
        parts.append(slab_serif(ux0, ux0 + vw, y1, sh, e_u, in_u, side="top", bracket=0.36))
        parts.append(slab_serif(ux1 - vw, ux1, y1, sh, in_u, e_u, side="top", bracket=0.36))

    elif ch == "V":
        y_bot = y0 - ovs_p
        H_v = y1 - y_bot
        vx0, vx1 = x0 + ext * 0.68, x1 - ext * 0.68
        vW = max(vw * 2.2, vx1 - vx0)
        apex_w = min(vw * 1.14, vW * 0.25)
        dx_leg = (MX - 0.5 * apex_w) - vx0
        leg_h = max(apex_w * 0.56, horiz_slice_w(dx_leg, H_v, vw * 0.94, vW * 0.35))
        vl = _poly_path([(vx0, y1), (vx0 + leg_h, y1), (MX - 0.5 * apex_w + leg_h * 0.92, y_bot), (MX - 0.5 * apex_w, y_bot)])
        vr = _poly_path([(vx1 - leg_h, y1), (vx1, y1), (MX + 0.5 * apex_w, y_bot), (MX + 0.5 * apex_w - leg_h * 0.92, y_bot)])
        vl = clip_left_of(vl, (vx1, y1), (MX + 0.5 * apex_w, y_bot), y_bot - 20, y1 + 20, x0 - 80)
        vr = clip_right_of(vr, (vx0, y1), (MX - 0.5 * apex_w, y_bot), y_bot - 20, y1 + 20, x1 + 80)
        parts.append(clip_box(vl, x0, y_bot, x1, y1))
        parts.append(clip_box(vr, x0, y_bot, x1, y1))
        parts.append(rrect(MX - 0.52 * apex_w, y_bot, MX + 0.52 * apex_w, y_bot + sh * 0.95, rc * 0.8))
        in_gap = max(0.0, (vx1 - leg_h) - (vx0 + leg_h))
        in_e = min(ext_in * 0.65, in_gap * 0.32)
        parts.append(slab_serif(vx0, vx0 + leg_h, y1, sh, ext * 0.68, in_e, side="top", bracket=0.0))
        parts.append(slab_serif(vx1 - leg_h, vx1, y1, sh, in_e, ext * 0.68, side="top", bracket=0.0))

    elif ch == "W":
        y_bot = y0 - ovs_p
        H_w = y1 - y_bot
        e_w = min(ext * 0.56, W * 0.08)
        wx0, wx1 = x0 + e_w, x1 - e_w
        wW = max(vw * 3.0, wx1 - wx0)
        apex_w = min(vw * 0.92, wW * 0.16)
        xa, xb = wx0 + 0.26 * wW, wx0 + 0.74 * wW
        ym = y_bot + 0.80 * H_w
        wh_out = max(apex_w * 0.56, horiz_slice_w((xa - 0.5 * apex_w) - wx0, H_w, vw * 0.86, wW * 0.24))
        wh_in = max(apex_w * 0.56, horiz_slice_w((MX - 0.5 * apex_w) - (xa - 0.5 * apex_w), ym - y_bot, vw * 0.82, wW * 0.22))
        s1 = _poly_path([(wx0, y1), (wx0 + wh_out, y1), (xa - 0.5 * apex_w + wh_out * 0.92, y_bot), (xa - 0.5 * apex_w, y_bot)])
        s2 = _poly_path([(MX - 0.5 * apex_w, ym), (MX - 0.5 * apex_w + wh_in * 0.92, ym), (xa + 0.5 * apex_w, y_bot), (xa + 0.5 * apex_w - wh_in * 0.92, y_bot)])
        s3 = _poly_path([(MX + 0.5 * apex_w - wh_in * 0.92, ym), (MX + 0.5 * apex_w, ym), (xb - 0.5 * apex_w + wh_in * 0.92, y_bot), (xb - 0.5 * apex_w, y_bot)])
        s4 = _poly_path([(wx1 - wh_out, y1), (wx1, y1), (xb + 0.5 * apex_w, y_bot), (xb + 0.5 * apex_w - wh_out * 0.92, y_bot)])
        s1 = clip_left_of(s1, (MX + 0.5 * apex_w, ym), (xa + 0.5 * apex_w, y_bot), y_bot - 20, y1 + 20, x0 - 80)
        s2 = clip_right_of(s2, (wx0, y1), (xa - 0.5 * apex_w, y_bot), y_bot - 20, y1 + 20, x1 + 80)
        s2 = clip_left_of(s2, (MX + 0.5 * apex_w, ym), (xb + 0.5 * apex_w, y_bot), y_bot - 20, y1 + 20, x0 - 80)
        s3 = clip_left_of(s3, (wx1, y1), (xb + 0.5 * apex_w, y_bot), y_bot - 20, y1 + 20, x0 - 80)
        s3 = clip_right_of(s3, (MX - 0.5 * apex_w, ym), (xa - 0.5 * apex_w, y_bot), y_bot - 20, y1 + 20, x1 + 80)
        s4 = clip_right_of(s4, (MX - 0.5 * apex_w, ym), (xb - 0.5 * apex_w, y_bot), y_bot - 20, y1 + 20, x1 + 80)
        for s in (s1, s2, s3, s4):
            parts.append(clip_box(s, x0, y_bot, x1, y1))
        parts.append(slab_serif(wx0, wx0 + wh_out, y1, sh, e_w, min(e_w * 0.65, wW * 0.06), side="top", bracket=0.0))
        parts.append(slab_serif(wx1 - wh_out, wx1, y1, sh, min(e_w * 0.65, wW * 0.06), e_w, side="top", bracket=0.0))

    elif ch == "X":
        xx0, xx1 = x0 + ext * 0.62, x1 - ext * 0.62
        xW = max(vw * 2.2, xx1 - xx0)
        xh = horiz_slice_w(xW * 0.76, H, vw * 0.92, xW * 0.34)
        parts.append(clip_box(_poly_path([(xx0, y1), (xx0 + xh, y1), (xx1, y0), (xx1 - xh, y0)]), x0, y0, x1, y1))
        parts.append(clip_box(_poly_path([(xx1 - xh, y1), (xx1, y1), (xx0 + xh, y0), (xx0, y0)]), x0, y0, x1, y1))
        in_x = min(ext_in * 0.55, max(0.0, (xx1 - xh - (xx0 + xh)) * 0.30))
        parts.append(slab_serif(xx0, xx0 + xh, y1, sh, ext * 0.62, in_x, side="top", bracket=0.0))
        parts.append(slab_serif(xx1 - xh, xx1, y1, sh, in_x, ext * 0.62, side="top", bracket=0.0))
        parts.append(slab_serif(xx0, xx0 + xh, y0, sh, ext * 0.62, in_x, side="bot", bracket=0.0))
        parts.append(slab_serif(xx1 - xh, xx1, y0, sh, in_x, ext * 0.62, side="bot", bracket=0.0))

    elif ch == "Y":
        jy = y0 + (join_frac if join_frac is not None else 0.42) * H
        yx0, yx1 = x0 + ext * 0.62, x1 - ext * 0.62
        yW = max(vw * 2.2, yx1 - yx0)
        stem_w = vw
        yh = max(stem_w * 0.56, horiz_slice_w((MX - 0.5 * stem_w) - yx0, y1 - jy, vw * 0.92, yW * 0.34))
        al = _poly_path([(yx0, y1), (yx0 + yh, y1), (MX - 0.5 * stem_w + yh * 0.94, jy), (MX - 0.5 * stem_w, jy)])
        ar = _poly_path([(yx1 - yh, y1), (yx1, y1), (MX + 0.5 * stem_w, jy), (MX + 0.5 * stem_w - yh * 0.94, jy)])
        al = clip_left_of(al, (yx1, y1), (MX + 0.5 * stem_w, jy), jy - 20, y1 + 20, x0 - 80)
        ar = clip_right_of(ar, (yx0, y1), (MX - 0.5 * stem_w, jy), jy - 20, y1 + 20, x1 + 80)
        parts.append(clip_box(al, x0, jy, x1, y1))
        parts.append(clip_box(ar, x0, jy, x1, y1))
        parts.append(rect_path(MX - 0.5 * stem_w, y0, MX + 0.5 * stem_w, jy + 0.08 * H))
        in_y = min(ext_in * 0.55, max(0.0, (yx1 - yh - (yx0 + yh)) * 0.30))
        parts.append(slab_serif(yx0, yx0 + yh, y1, sh, ext * 0.62, in_y, side="top", bracket=0.0))
        parts.append(slab_serif(yx1 - yh, yx1, y1, sh, in_y, ext * 0.62, side="top", bracket=0.0))
        if not keystone:
            e_yb = min(ext * 1.05, W * 0.20)
            parts.append(slab_serif(MX - 0.5 * stem_w, MX + 0.5 * stem_w, y0, sh, e_yb, e_yb, side="bot", bracket=0.40))
        else:
            parts.append(rrect(MX - 0.5 * stem_w, y0, MX + 0.5 * stem_w, y0 + sh * 1.4, rc))

    elif ch == "Z":
        zh = horiz_slice_w(W * 0.80, H, vw * 0.92, W * 0.34)
        diag = _poly_path([(x1 - zh, y1), (x1, y1), (x0 + zh, y0), (x0, y0)])
        parts.append(rrect(x0, y1 - hw, x1, y1, rc))
        parts.append(rrect(x0, y0, x1, y0 + hw, rc))
        drop_z = min(hw * 0.68, H * 0.13)
        beak_w = min(vw * 0.90, W * 0.22)
        parts.append(slab_beak(x0, y1, hw, beak_w, drop_z, side="top", align="left"))
        parts.append(slab_beak(x1, y0, hw, beak_w, drop_z, side="bot", align="right"))
        parts.append(clip_box(diag, x0 + rc * 0.3, y0 + rc * 0.2, x1 - rc * 0.3, y1 - rc * 0.2))

    return union_paths(parts)


# ---------------------------------------------------------------------------
# 7 Warm Rounded Vintage Enclosures (C, F, G, L, H, M, O — Image 1 FOX/OVER/LAZY!)
# ---------------------------------------------------------------------------

def draw_enclosure(ch: str, frame: tuple[float, float, float, float] = (80, -52, 920, 788), weight_boost: float = 1.0, bar_frac: float | None = None) -> skia.Path:
    ch = ch.upper()
    x0, y0, x1, y1 = frame
    hw, vw = calc_slab_weights(x0, y0, x1, y1, role="enclosure")
    hw_cap = 102.0 if weight_boost > 1.38 else 86.0
    vw_cap = 112.0 if weight_boost > 1.38 else 96.0
    hw = min(hw * weight_boost, hw_cap)
    vw = min(vw * weight_boost, vw_cap)
    W, H = x1 - x0, y1 - y0
    MX = 0.5 * (x0 + x1)
    sh = hw * 0.92
    rc = min(vw * 0.30, hw * 0.32, 22.0)
    ext_e = min(vw * 0.42, W * 0.06)
    parts: list[skia.Path] = []

    if ch == "C":
        rx, ry = min(W * 0.25, H * 0.26), min(H * 0.25, W * 0.26)
        ring = super_ring(x0, y0, x1, y1, vw, hw, rx, 0.0, ry, ry, exp=2.48)
        ring = diff_path(ring, rect_path(x1 - vw - 4.0, y0 + hw, x1 + 20.0, y1 - hw))
        parts.append(ring)
        parts.append(slab_beak(x1, y1, hw, vw * 0.92, hw * 0.65, side="top", align="right"))
        parts.append(slab_beak(x1, y0, hw, vw * 0.92, hw * 0.65, side="bot", align="right"))

    elif ch == "F":
        # Iconic Image-1 FOX frame: thick rounded top beam + rounded downward right beak + sturdy left stem with bottom slab!
        sx = x0 + ext_e * 0.5
        parts.append(rect_path(sx, y0, sx + vw, y1))
        parts.append(slab_serif(sx, sx + vw, y0, sh, ext_e * 0.5, ext_e * 0.45, side="bot", bracket=0.36))
        parts.append(rrect(x0, y1 - hw, x1, y1, rc))
        parts.append(slab_beak(x1, y1, hw, vw * 0.92, hw * 0.72, side="top", align="right"))
        ty = y0 + 0.50 * H
        parts.append(rrect(sx + 0.25 * vw, ty - 0.45 * hw, sx + vw + 0.068 * W, ty + 0.45 * hw, rc * 0.85))

    elif ch == "G":
        rx, ry = min(W * 0.25, H * 0.26), min(H * 0.25, W * 0.26)
        ring = super_ring(x0, y0, x1, y1, vw, hw, rx, 0.0, ry, ry, exp=2.48)
        gy = y0 + 0.38 * H
        ring = diff_path(ring, rect_path(x1 - vw - 4.0, gy, x1 + 20.0, y1 - hw))
        parts.append(ring)
        parts.append(slab_beak(x1, y1, hw, vw * 0.92, hw * 0.62, side="top", align="right"))
        parts.append(rrect(x1 - vw - 0.105 * W, gy - hw * 0.94, x1, gy, rc * 0.85))

    elif ch == "L":
        # Iconic Image-1 LAZY frame: sturdy left stem + clean inward-safe top slab + rounded bottom beam + rising beak!
        sx = x0 + ext_e * 0.5
        parts.append(rect_path(sx, y0, sx + vw, y1))
        parts.append(slab_serif(sx, sx + vw, y1, sh, ext_e * 0.5, ext_e * 0.45, side="top", bracket=0.36))
        parts.append(rrect(x0, y0, x1, y0 + hw, rc))
        parts.append(slab_beak(x1, y0, hw, vw * 0.92, hw * 0.78, side="bot", align="right"))

    elif ch == "H":
        sx_l, sx_r = x0 + ext_e * 0.5, x1 - ext_e * 0.5 - vw
        beam_y = y0 + (bar_frac if bar_frac is not None else 0.76) * H
        parts.append(rect_path(sx_l, y0, sx_l + vw, y1))
        parts.append(rect_path(sx_r, y0, sx_r + vw, y1))
        parts.append(slab_serif(sx_l, sx_l + vw, y1, sh, ext_e * 0.5, ext_e * 0.65, side="top", bracket=0.36))
        parts.append(slab_serif(sx_l, sx_l + vw, y0, sh, ext_e * 0.5, ext_e * 0.65, side="bot", bracket=0.36))
        parts.append(slab_serif(sx_r, sx_r + vw, y1, sh, ext_e * 0.65, ext_e * 0.5, side="top", bracket=0.36))
        parts.append(slab_serif(sx_r, sx_r + vw, y0, sh, ext_e * 0.65, ext_e * 0.5, side="bot", bracket=0.36))
        parts.append(rect_path(sx_l + 0.2 * vw, beam_y - 0.49 * hw, sx_r + 0.8 * vw, beam_y + 0.49 * hw))

    elif ch == "M":
        sx_l, sx_r = x0 + ext_e * 0.5, x1 - ext_e * 0.5 - vw * 0.96
        vw_m = vw * 0.96
        vy = y0 + 0.71 * H
        parts.append(rect_path(sx_l, y0, sx_l + vw_m, y1))
        parts.append(rect_path(sx_r, y0, sx_r + vw_m, y1))
        parts.append(slab_serif(sx_l, sx_l + vw_m, y1, sh, ext_e * 0.5, 0.0, side="top", bracket=0.30))
        parts.append(slab_serif(sx_l, sx_l + vw_m, y0, sh, ext_e * 0.5, ext_e * 0.65, side="bot", bracket=0.36))
        parts.append(slab_serif(sx_r, sx_r + vw_m, y1, sh, 0.0, ext_e * 0.5, side="top", bracket=0.30))
        parts.append(slab_serif(sx_r, sx_r + vw_m, y0, sh, ext_e * 0.65, ext_e * 0.5, side="bot", bracket=0.36))
        apex_w = min(vw * 1.12, W * 0.16)
        dm_h = min(W * 0.20, max(vw * 1.04, horiz_slice_w((MX - 0.5 * apex_w) - sx_l, y1 - vy, hw * 0.95, W * 0.22)))
        dl_e = _poly_path([(sx_l + 0.08 * vw_m, y1), (sx_l + dm_h, y1), (MX - 0.5 * apex_w + dm_h * 0.72, vy), (MX - 0.5 * apex_w, vy)])
        dr_e = _poly_path([(sx_r + vw_m - dm_h, y1), (sx_r + 0.92 * vw_m, y1), (MX + 0.5 * apex_w, vy), (MX + 0.5 * apex_w - dm_h * 0.72, vy)])
        dl_e = clip_left_of(dl_e, (sx_r + 0.92 * vw_m, y1), (MX + 0.5 * apex_w, vy), vy - 20, y1 + 20, x0 - 80)
        dr_e = clip_right_of(dr_e, (sx_l + 0.08 * vw_m, y1), (MX - 0.5 * apex_w, vy), vy - 20, y1 + 20, x1 + 80)
        parts.append(clip_box(dl_e, sx_l, vy, sx_r + vw_m, y1))
        parts.append(clip_box(dr_e, sx_l, vy, sx_r + vw_m, y1))

    elif ch == "O":
        # Iconic Image-1 OVER rounded squircle frame!
        rx, ry = min(W * 0.26, H * 0.26), min(H * 0.26, W * 0.26)
        parts.append(super_ring(x0, y0, x1, y1, vw, hw, rx, rx, ry, ry, exp=2.55))

    elif ch == "P":
        # Warm rounded woodblock 尸 / 户 half-enclosure: sturdy stem + inward-safe bottom slab + taut 32%-height upper bowl!
        sx = x0 + ext_e * 0.5
        x_join = sx + 0.50 * vw
        py0 = y0 + 0.68 * H
        bh_p = y1 - py0
        hw_p = min(hw * 0.94, bh_p * 0.275)
        parts.append(rect_path(sx, y0, sx + vw, y1))
        parts.append(slab_serif(sx, sx + vw, y1, sh, ext_e * 0.5, 0.0, side="top", bracket=0.34))
        parts.append(slab_serif(sx, sx + vw, y0, sh, ext_e * 0.5, ext_e * 0.24, side="bot", bracket=0.34))
        parts.append(slab_bowl_attached(
            x_join, py0, x1, y1, vw * 0.96, hw_p, hw_p,
            min((x1 - sx) * 0.38, bh_p * 0.49), bh_p * 0.49, bh_p * 0.49, exp=2.34,
        ))

    elif ch == "U":
        # Warm rounded woodblock 凵 cradle with smooth concentric bottom curves & inward-safe top slab caps!
        sx_l, sx_r = x0 + ext_e * 0.5, x1 - ext_e * 0.5
        uW = sx_r - sx_l
        rx, ry = min(uW * 0.26, H * 0.26), min(H * 0.26, uW * 0.26)
        outer = super_rect_4c(sx_l, y0, sx_r, y1, 0.0, 0.0, (rx, ry), (rx, ry), exp=2.52)
        ix0, iy0, ix1 = sx_l + vw, y0 + hw, sx_r - vw
        irx, iry = max(0.0, rx - vw * 0.88), max(0.0, ry - hw * 0.88)
        inner = super_rect_4c(ix0, iy0, ix1, y1 + 36.0, 0.0, 0.0, (irx, iry), (irx, iry), exp=2.38)
        parts.append(diff_path(outer, inner))
        parts.append(slab_serif(sx_l, sx_l + vw, y1, sh, ext_e * 0.5, ext_e * 0.28, side="top", bracket=0.34))
        parts.append(slab_serif(sx_r - vw, sx_r, y1, sh, ext_e * 0.28, ext_e * 0.5, side="top", bracket=0.34))

    return union_paths(parts)


# ---------------------------------------------------------------------------
# Warm Rounded Slab Digits 0-9 & Punctuation
# ---------------------------------------------------------------------------

def draw_digit(ch: str, box: tuple[float, float, float, float] = (52, -10, 528, 742), weight_boost: float = 1.0) -> skia.Path:
    x0, y0, x1, y1 = box
    hw, vw = calc_slab_weights(x0, y0, x1, y1)
    hw *= weight_boost
    vw *= weight_boost
    W, H = x1 - x0, y1 - y0
    MX, MY = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    ovs = min(9.0, H * 0.011, W * 0.030)
    sh = hw * 0.90
    rc = min(vw * 0.30, hw * 0.32, 18.0)
    parts: list[skia.Path] = []

    if ch == "0":
        oy0, oy1 = y0 - ovs, y1 + ovs
        oH = oy1 - oy0
        rx, ry = min(W * 0.47, oH * 0.46), min(oH * 0.45, W * 0.48)
        return super_ring(x0, oy0, x1, oy1, vw, hw, rx, rx, ry, ry, exp=2.36)
    elif ch == "1":
        sx = MX + 0.03 * W
        parts.append(rrect(sx - 0.5 * vw, y0, sx + 0.5 * vw, y1, rc * 0.7))
        parts.append(slab_serif(sx - 0.5 * vw, sx + 0.5 * vw, y0, sh, W * 0.30, W * 0.26, side="bot", bracket=0.38))
        pts_1 = [(sx, y1 - 0.45 * hw), (x0 + 0.14 * W, y1 - 0.20 * H)]
        parts.append(clip_box(rounded_ribbon(pts_1, hw * 0.92, hw * 0.92, cap_start_round=False, cap_end_round=True), x0, y0, sx + 0.5 * vw, y1))
    elif ch == "2":
        L, R = x0 + 0.50 * vw, x1 - 0.50 * vw
        T = y1 + ovs - 0.50 * hw
        r2 = min(vw * 0.60, W * 0.17)
        x_ent = L + 0.06 * W
        y_ent = min(T - 0.20 * H, y1 + ovs - r2 - 2.0)
        x_c2 = 0.5 * (x_ent + R) + 0.02 * W
        pts = (
            sample_cubic((x_ent, y_ent), (x_ent, T - 0.03 * H), (x_ent + 0.42 * (x_c2 - x_ent), T), (x_c2, T), 12)[:-1]
            + sample_cubic((x_c2, T), (x_c2 + 0.58 * (R - x_c2), T), (R, T - 0.04 * H), (R, T - 0.24 * H), 12)[:-1]
            + sample_cubic((R, T - 0.24 * H), (R, MY - 0.02 * H), (L + 0.22 * W, y0 + 0.26 * H), (x0 + 0.55 * vw, y0 + 0.50 * hw), 18)
        )
        parts.append(clip_box(rounded_ribbon(pts, hw, vw * 0.96, cap_start_round=True, cap_end_round=False), x0 - 30, y0, x1 + 30, y1 + ovs + 1.0))
        b2 = skia.Path()
        b2.addCircle(x_ent + 0.015 * W, y_ent, r2)
        parts.append(b2)
        parts.append(rrect(x0, y0, x1, y0 + hw * 1.04, rc))
        parts.append(slab_beak(x1, y0, hw * 1.04, vw * 0.92, hw * 0.92, side="bot", align="right"))
    elif ch == "3":
        L, R = x0 + 0.50 * vw, x1 - 0.50 * vw
        hw_u, hw_d = hw * 0.95, hw * 0.98
        T = y1 + ovs - 0.50 * hw_u
        B = y0 - ovs + 0.50 * hw_d
        mid_y = y0 + 0.53 * H
        Ru = R - 0.04 * W
        r3u = min(vw * 0.57, W * 0.16)
        r3d = min(vw * 0.60, W * 0.17)
        x_eu = L + 0.08 * W
        y_eu = min(T - 0.15 * H, y1 + ovs - r3u - 2.0)
        x_ed = L + 0.05 * W
        y_ed = max(B + 0.15 * H, y0 - ovs + r3d + 2.0)
        x_cu = 0.5 * (x_eu + Ru) + 0.02 * W
        x_cd = 0.5 * (x_ed + R) + 0.01 * W
        pts_u = (
            sample_cubic((x_eu, y_eu), (x_eu, T - 0.025 * H), (x_eu + 0.42 * (x_cu - x_eu), T), (x_cu, T), 12)[:-1]
            + sample_cubic((x_cu, T), (x_cu + 0.58 * (Ru - x_cu), T), (Ru, T - 0.03 * H), (Ru, y0 + 0.75 * H), 12)[:-1]
            + sample_cubic((Ru, y0 + 0.75 * H), (Ru, mid_y), (MX + 0.06 * W, mid_y), (MX - 0.08 * W, mid_y), 12)
        )
        pts_d = (
            sample_cubic((MX - 0.08 * W, mid_y), (R, mid_y), (R, y0 + 0.30 * H), (R, y0 + 0.26 * H), 12)[:-1]
            + sample_cubic((R, y0 + 0.26 * H), (R, B + 0.035 * H), (x_cd + 0.58 * (R - x_cd), B), (x_cd, B), 12)[:-1]
            + sample_cubic((x_cd, B), (x_ed + 0.42 * (x_cd - x_ed), B), (x_ed, B + 0.025 * H), (x_ed, y_ed), 12)
        )
        parts.append(rounded_ribbon(pts_u, hw_u, vw * 0.94, cap_start_round=True, cap_end_round=True))
        parts.append(rounded_ribbon(pts_d, hw_d, vw * 0.98, cap_start_round=True, cap_end_round=True))
        b3u = skia.Path(); b3u.addCircle(x_eu + 0.015 * W, y_eu, r3u)
        b3d = skia.Path(); b3d.addCircle(x_ed + 0.015 * W, y_ed, r3d)
        parts.extend([b3u, b3d])
    elif ch == "4":
        sx = x0 + 0.62 * W
        jy = y0 + 0.27 * H
        parts.append(rrect(sx, y0, sx + vw, y1, rc * 0.6))
        parts.append(slab_serif(sx, sx + vw, y0, sh, vw * 0.52, vw * 0.52, side="bot", bracket=0.40))
        d4_h = horiz_slice_w(sx - x0, y1 - jy, vw * 0.92, W * 0.34)
        diag = _poly_path([(sx, y1), (sx + d4_h * 0.90, y1), (x0 + d4_h, jy), (x0, jy)])
        parts.append(clip_box(diag, x0, jy, sx + vw, y1))
        parts.append(rrect(x0, jy, x1, jy + hw, rc))
        parts.append(slab_beak(x1, jy + hw, hw, vw * 0.78, hw * 0.45, side="top", align="right"))
    elif ch == "5":
        x_st = x0 + 0.06 * W
        mid_top = y0 + 0.59 * H
        by0 = y0 - ovs
        bh = mid_top - by0
        rx, ry = min(W * 0.46, bh * 0.48), bh * 0.46
        bowl = super_ring_4c(x0, by0, x1, mid_top, vw, hw, r_tl=(0.0, 0.0), r_tr=(rx, ry), r_br=(rx, ry), r_bl=(rx, ry), exp=2.34)
        cut_y_top = mid_top - hw
        cut_y_bot = by0 + ry * 0.66
        bowl = diff_path(bowl, rect_path(x0 - 20.0, cut_y_bot, MX, cut_y_top))
        if x_st > x0 + 0.5:
            bowl = diff_path(bowl, rect_path(x0 - 20.0, cut_y_top - 2.0, x_st, mid_top + 20.0))
        parts.append(rrect(x_st, y1 - hw * 1.04, x1 - 0.04 * W, y1, rc))
        parts.append(slab_beak(x1 - 0.04 * W, y1, hw * 1.04, vw * 0.88, hw * 0.82, side="top", align="right"))
        parts.append(rrect(x_st, cut_y_top, x_st + vw * 0.96, y1, rc * 0.7))
        parts.append(bowl)
        r5 = min(0.59 * vw, cut_y_bot + 0.08 * hw - by0 - 1.0)
        c5 = skia.Path()
        c5.addCircle(x0 + 0.60 * vw, cut_y_bot + 0.08 * hw, r5)
        parts.append(c5)
    elif ch == "6":
        # Broad stadium-cap superellipse spine (matches 0 & bowl across num_d3/standalone/num_q!) + Clarendon pearl!
        by0 = y0 - ovs
        by1 = y0 + 0.60 * H
        rx, ry = min(W * 0.47, (by1 - by0) * 0.47), (by1 - by0) * 0.46
        parts.append(super_ring(x0, by0, x1, by1, vw, hw, rx, rx, ry, ry, exp=2.36))
        L, R = x0 + 0.50 * vw, x1 - 0.50 * vw
        T = y1 + ovs - 0.50 * hw
        aH_sp = max(10.0, T - (by0 + ry))
        rx_sp = min(0.46 * (R - L), aH_sp * 0.50)
        ry_sp = min(aH_sp * 0.70, 0.48 * (R - L))
        cx_l, cx_r = L + rx_sp, R - rx_sp
        cy_sp = T - ry_sp
        th_end = math.radians(28.0 if (W / H) < 0.75 else 36.0)
        p_exp = 2.0 / 2.34
        pts = [(L, by0 + ry)]
        if cy_sp > by0 + ry + 1.0:
            pts.append((L, cy_sp))
        for i in range(1, 17):
            th = math.pi + (math.pi * 0.5 - math.pi) * i / 16.0
            c, s = math.cos(th), math.sin(th)
            pts.append((cx_l + rx_sp * (1.0 if c >= 0 else -1.0) * (abs(c) ** p_exp),
                        cy_sp + ry_sp * (1.0 if s >= 0 else -1.0) * (abs(s) ** p_exp)))
        if cx_r > cx_l + 0.5:
            pts.append((cx_r, T))
        for i in range(1, 17):
            th = math.pi * 0.5 + (th_end - math.pi * 0.5) * i / 16.0
            c, s = math.cos(th), math.sin(th)
            pts.append((cx_r + rx_sp * (1.0 if c >= 0 else -1.0) * (abs(c) ** p_exp),
                        cy_sp + ry_sp * (1.0 if s >= 0 else -1.0) * (abs(s) ** p_exp)))
        parts.append(clip_box(rounded_ribbon(pts, hw, vw, cap_start_round=False, cap_end_round=True), x0 - 40.0, by0, x1 + 40.0, y1 + ovs))
        r6 = min(vw * 0.54, hw * 0.60, W * 0.145, max(2.0, (y1 + ovs) - pts[-1][1] - 0.5))
        b6 = skia.Path()
        b6.addCircle(pts[-1][0], pts[-1][1], r6)
        parts.append(b6)
    elif ch == "7":
        x_foot = x0 + 0.18 * W
        r7 = min(vw * 0.56, W * 0.18)
        parts.append(rrect(x0, y1 - hw * 1.04, x1, y1, rc))
        parts.append(slab_beak(x0, y1, hw * 1.04, vw * 0.92, hw * 0.96, side="top", align="left"))
        pts_7 = [(x1 - 0.50 * vw, y1 - 0.50 * hw), (x_foot + 0.45 * vw, y0 + r7)]
        parts.append(rounded_ribbon(pts_7, vw * 0.94, vw * 0.94, cap_start_round=False, cap_end_round=True))
        b7 = skia.Path()
        b7.addCircle(x_foot + 0.45 * vw, y0 + r7, r7)
        parts.append(b7)
    elif ch == "8":
        y0_o, y1_o = y0 - ovs, y1 + ovs
        mid_y = y0 + 0.525 * H
        hw_m = hw * 0.90
        ux0, ux1 = x0 + 0.05 * W, x1 - 0.05 * W
        u_y0, l_y1 = mid_y - 0.50 * hw_m, mid_y + 0.50 * hw_m
        uh, lh = y1_o - u_y0, l_y1 - y0_o
        parts.append(super_ring(ux0, u_y0, ux1, y1_o, vw * 0.96, hw * 0.95, min((ux1 - ux0) * 0.46, uh * 0.48), min((ux1 - ux0) * 0.46, uh * 0.48), uh * 0.48, uh * 0.48, exp=2.34))
        parts.append(super_ring(x0, y0_o, x1, l_y1, vw, hw * 0.98, min(W * 0.46, lh * 0.48), min(W * 0.46, lh * 0.48), lh * 0.48, lh * 0.48, exp=2.34))
    elif ch == "9":
        # Exact symmetric twin of 6 — broad stadium-cap superellipse matching 0 & bowl + Clarendon pearl!
        ty1 = y1 + ovs
        ty0 = y0 + 0.40 * H
        rx, ry = min(W * 0.47, (ty1 - ty0) * 0.47), (ty1 - ty0) * 0.46
        parts.append(super_ring(x0, ty0, x1, ty1, vw, hw, rx, rx, ry, ry, exp=2.36))
        L, R = x0 + 0.50 * vw, x1 - 0.50 * vw
        B = y0 - ovs + 0.50 * hw
        aH_sp = max(10.0, (ty1 - ry) - B)
        rx_sp = min(0.46 * (R - L), aH_sp * 0.50)
        ry_sp = min(aH_sp * 0.70, 0.48 * (R - L))
        cx_l, cx_r = L + rx_sp, R - rx_sp
        cy_sp = B + ry_sp
        th_end = math.radians(-152.0 if (W / H) < 0.75 else -144.0)
        p_exp = 2.0 / 2.34
        pts = [(R, ty1 - ry)]
        if cy_sp < ty1 - ry - 1.0:
            pts.append((R, cy_sp))
        for i in range(1, 17):
            th = 0.0 + (-math.pi * 0.5 - 0.0) * i / 16.0
            c, s = math.cos(th), math.sin(th)
            pts.append((cx_r + rx_sp * (1.0 if c >= 0 else -1.0) * (abs(c) ** p_exp),
                        cy_sp + ry_sp * (1.0 if s >= 0 else -1.0) * (abs(s) ** p_exp)))
        if cx_r > cx_l + 0.5:
            pts.append((cx_l, B))
        for i in range(1, 17):
            th = -math.pi * 0.5 + (th_end - (-math.pi * 0.5)) * i / 16.0
            c, s = math.cos(th), math.sin(th)
            pts.append((cx_l + rx_sp * (1.0 if c >= 0 else -1.0) * (abs(c) ** p_exp),
                        cy_sp + ry_sp * (1.0 if s >= 0 else -1.0) * (abs(s) ** p_exp)))
        parts.append(clip_box(rounded_ribbon(pts, hw, vw, cap_start_round=False, cap_end_round=True), x0 - 40.0, y0 - ovs, x1 + 40.0, ty1))
        r9 = min(vw * 0.54, hw * 0.60, W * 0.145, max(2.0, pts[-1][1] - (y0 - ovs) - 0.5))
        b9 = skia.Path()
        b9.addCircle(pts[-1][0], pts[-1][1], r9)
        parts.append(b9)
    return union_paths(parts)


def draw_punctuation(ch: str, weight_boost: float = 1.0, cjk_mode: bool = True) -> tuple[skia.Path, int]:
    wb = weight_boost
    rc = 14.0 * math.sqrt(wb)
    parts: list[skia.Path] = []
    if ch == ".":
        # Warm rounded solid English period dot!
        if cjk_mode:
            p = skia.Path()
            p.addCircle(175, 30, 66 * math.sqrt(wb))
            return p, 350
        p = skia.Path()
        p.addCircle(155, 42, 54 * math.sqrt(wb))
        return p, 310
    elif ch == ",":
        pts = sample_cubic((210, 108), (236, 36), (206, -42), (144, -96), 12)
        scales = [1.10 - 0.62 * (i / (len(pts) - 1)) for i in range(len(pts))]
        return rounded_ribbon(pts, 52 * wb, 58 * wb, width_scales=scales, cap_start_round=True, cap_end_round=True), 460
    elif ch == "!":
        parts.append(rrect(235 - 35 * wb, 200, 235 + 35 * wb, 755, rc))
        c = skia.Path(); c.addCircle(235, 42, 52 * math.sqrt(wb))
        parts.append(c)
        return union_paths(parts), 480
    elif ch == "?":
        pts = sample_cubic((130, 620), (138, 785), (400, 785), (400, 610), 14)[:-1] + sample_cubic((400, 610), (400, 480), (252, 460), (252, 220), 14)
        parts.append(rounded_ribbon(pts, 58 * wb, 64 * wb, cap_start_round=True, cap_end_round=True))
        c = skia.Path(); c.addCircle(252, 42, 52 * math.sqrt(wb))
        parts.append(c)
        return union_paths(parts), 520
    elif ch == "-":
        return rrect(55, 362 - 27 * wb, 305, 362 + 27 * wb, rc), 360
    elif ch == "\u2013":
        return rrect(75, 362 - 26 * wb, 605, 362 + 26 * wb, rc), 680
    elif ch == "\u2014":
        return rrect(55, 362 - 26 * wb, 945, 362 + 26 * wb, rc), 1000
    elif ch == "\u2026":
        for cx in (155, 425, 695):
            c = skia.Path(); c.addCircle(cx, 48, 48 * math.sqrt(wb))
            parts.append(c)
        return union_paths(parts), 850
    elif ch == "\u00b7":
        p = skia.Path(); p.addCircle(230, 368, 54 * math.sqrt(wb))
        return p, 460
    elif ch == "\u2022":
        p = skia.Path(); p.addCircle(265, 368, 84 * math.sqrt(wb))
        return p, 530
    elif ch == ":":
        c1 = skia.Path(); c1.addCircle(225, 455, 50 * math.sqrt(wb))
        c2 = skia.Path(); c2.addCircle(225, 52, 50 * math.sqrt(wb))
        return union_paths([c1, c2]), 450
    elif ch == ";":
        c1 = skia.Path(); c1.addCircle(225, 455, 50 * math.sqrt(wb))
        pts = sample_cubic((225, 74), (254, 16), (222, -56), (158, -108), 12)
        scales = [1.10 - 0.62 * (i / (len(pts) - 1)) for i in range(len(pts))]
        return union_paths([c1, rounded_ribbon(pts, 46 * wb, 52 * wb, width_scales=scales)]), 450
    elif ch in ("'", "\u2019"):
        pts = sample_cubic((96, 748), (114, 692), (88, 608), (48, 562), 10)
        scales = [1.10 - 0.62 * (i / (len(pts) - 1)) for i in range(len(pts))]
        return rounded_ribbon(pts, 40 * wb, 46 * wb, width_scales=scales), 175
    elif ch == "`":
        return rounded_ribbon([(120, 748), (200, 605)], 44 * wb, 44 * wb), 310
    elif ch == "\u2018":
        pts = sample_cubic((142, 562), (122, 618), (148, 702), (188, 748), 10)
        scales = [1.10 - 0.62 * (i / (len(pts) - 1)) for i in range(len(pts))]
        return rounded_ribbon(pts, 40 * wb, 46 * wb, width_scales=scales), 230
    elif ch == '"':
        return union_paths([rrect(145 - 26 * wb, 525, 145 + 26 * wb, 765, rc), rrect(285 - 26 * wb, 525, 285 + 26 * wb, 765, rc)]), 430
    elif ch == "\u201c":
        if cjk_mode:
            # Iconic Image 1 warm rounded 「 corner bracket!
            w, h = 56 * wb, 52 * wb
            parts.append(rrect(175, 435, 175 + w, 785, rc))
            parts.append(rrect(175, 785 - h, 455, 785, rc))
            return union_paths(parts), 475
        p1, _ = draw_punctuation("\u2018", wb, cjk_mode=False)
        p2 = skia.Path(p1); p2.offset(135, 0)
        return union_paths([p1, p2]), 400
    elif ch == "\u201d":
        if cjk_mode:
            # Iconic Image 1 warm rounded 」 corner bracket!
            w, h = 56 * wb, 52 * wb
            parts.append(rrect(300 - w, -48, 300, 305, rc))
            parts.append(rrect(20, -48, 300, -48 + h, rc))
            return union_paths(parts), 450
        p1, _ = draw_punctuation("\u2019", wb, cjk_mode=False)
        p2 = skia.Path(p1); p2.offset(135, 0)
        return union_paths([p1, p2]), 380
    elif ch == "(":
        pts = sample_cubic((325, 775), (145, 580), (145, 127), (325, -68), 22)
        return rounded_ribbon(pts, 52 * wb, 56 * wb), 420
    elif ch == ")":
        pts = sample_cubic((95, 775), (275, 580), (275, 127), (95, -68), 22)
        return rounded_ribbon(pts, 52 * wb, 56 * wb), 420
    elif ch == "[":
        w, h = 52 * wb, 48 * wb
        return union_paths([rrect(145, -68, 145 + w, 775, rc), rrect(145, 775 - h, 345, 775, rc), rrect(145, -68, 345, -68 + h, rc)]), 420
    elif ch == "]":
        w, h = 52 * wb, 48 * wb
        return union_paths([rrect(275 - w, -68, 275, 775, rc), rrect(75, 775 - h, 275, 775, rc), rrect(75, -68, 275, -68 + h, rc)]), 420
    elif ch == "{":
        hw_b, vw_b = 44 * wb, 50 * wb
        pts1 = sample_cubic((340, 775), (195, 775), (218, 560), (218, 465), 14)[:-1] + sample_cubic((218, 465), (218, 385), (175, 362), (108, 355), 10)
        pts2 = sample_cubic((108, 355), (175, 348), (218, 325), (218, 245), 10)[:-1] + sample_cubic((218, 245), (218, 150), (195, -68), (340, -68), 14)
        return union_paths([rounded_ribbon(pts1, hw_b, vw_b), rounded_ribbon(pts2, hw_b, vw_b)]), 420
    elif ch == "}":
        hw_b, vw_b = 44 * wb, 50 * wb
        pts1 = sample_cubic((80, 775), (225, 775), (202, 560), (202, 465), 14)[:-1] + sample_cubic((202, 465), (202, 385), (245, 362), (312, 355), 10)
        pts2 = sample_cubic((312, 355), (245, 348), (202, 325), (202, 245), 10)[:-1] + sample_cubic((202, 245), (202, 150), (225, -68), (80, -68), 14)
        return union_paths([rounded_ribbon(pts1, hw_b, vw_b), rounded_ribbon(pts2, hw_b, vw_b)]), 420
    elif ch == "/":
        return rounded_ribbon([(440, 775), (110, -58)], 54 * wb, 56 * wb), 540
    elif ch == "\\":
        return rounded_ribbon([(110, 775), (440, -58)], 54 * wb, 56 * wb), 540
    elif ch == "|":
        return rrect(210 - 29 * wb, -80, 210 + 29 * wb, 795, rc), 420
    elif ch == "_":
        return rrect(40, -65 - 26 * wb, 600, -65 + 26 * wb, rc), 640
    elif ch == "+":
        return union_paths([rrect(105, 362 - 28 * wb, 585, 362 + 28 * wb, rc), rrect(345 - 30 * wb, 122, 345 + 30 * wb, 602, rc)]), 690
    elif ch == "=":
        return union_paths([rrect(105, 462 - 27 * wb, 585, 462 + 27 * wb, rc), rrect(105, 262 - 27 * wb, 585, 262 + 27 * wb, rc)]), 690
    elif ch == "<":
        return union_paths([rounded_ribbon([(545, 600), (150, 362)], 52 * wb, 52 * wb), rounded_ribbon([(150, 362), (545, 124)], 52 * wb, 52 * wb)]), 690
    elif ch == ">":
        return union_paths([rounded_ribbon([(145, 600), (540, 362)], 52 * wb, 52 * wb), rounded_ribbon([(540, 362), (145, 124)], 52 * wb, 52 * wb)]), 690
    elif ch == "~":
        pts = sample_cubic((85, 348), (230, 488), (445, 228), (595, 378), 20)
        return rounded_ribbon(pts, 50 * wb, 52 * wb), 680
    elif ch == "^":
        return union_paths([rounded_ribbon([(130, 500), (340, 760)], 50 * wb, 50 * wb), rounded_ribbon([(340, 760), (550, 500)], 50 * wb, 50 * wb)]), 680
    elif ch == "*":
        cx, cy, r = 290.0, 525.0, 162.0
        for k in range(3):
            ang = math.pi / 2 + k * math.pi / 3
            parts.append(rounded_ribbon([(cx + r * math.cos(ang), cy + r * math.sin(ang)), (cx - r * math.cos(ang), cy - r * math.sin(ang))], 44 * wb, 44 * wb))
        return union_paths(parts), 580
    elif ch == "$":
        parts.append(draw_letter("S", (135, 38, 635, 702), weight_boost=wb))
        parts.append(rrect(385 - 26 * wb, -68, 385 + 26 * wb, 795, rc))
        return union_paths(parts), 770
    elif ch == "%":
        parts.append(rounded_ribbon([(640, 765), (210, -35)], 48 * wb, 50 * wb))
        parts.append(draw_letter("O", (110, 455, 355, 765), weight_boost=wb * 0.88))
        parts.append(draw_letter("O", (495, -40, 740, 270), weight_boost=wb * 0.88))
        return union_paths(parts), 850
    elif ch == "&":
        return draw_single_stroke_ampersand(wb, 54.0, 62.0, is_hei=True), 820
    elif ch == "#":
        return union_paths([
            rrect(255 - 28 * wb, -35, 255 + 28 * wb, 755, rc),
            rrect(525 - 28 * wb, -35, 525 + 28 * wb, 755, rc),
            rrect(100, 495 - 26 * wb, 680, 495 + 26 * wb, rc),
            rrect(100, 225 - 26 * wb, 680, 225 + 26 * wb, rc),
        ]), 780
    elif ch == "@":
        return draw_single_stroke_at(wb, 46.0, 50.0, is_hei=True), 875
    return skia.Path(), 480


def draw_link_variant(style: str, weight_boost: float = 1.0) -> skia.Path:
    wb = weight_boost
    if style == "none":
        return skia.Path()
    elif style == "flick":
        pts = sample_cubic((-45, 12), (-8, 22), (22, 112), (52, 144), 14)
        return rounded_ribbon(pts, 20 * wb, 22 * wb)
    elif style == "undertie":
        pts = sample_cubic((-150, -78), (-48, -118), (58, -118), (160, -78), 16)
        return rounded_ribbon(pts, 21 * wb, 23 * wb)
    return skia.Path()
