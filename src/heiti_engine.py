"""
Tsquare Metric (词平方·尺规) — Architectural Modern Chinese Sans-Serif Engine v5.0.
"Word², English Squared." — Precision T-Square Chisel-Bevel (18° / 14° 尺规斜切) Construction.
"""

import math
import skia

from stroke_engine import (
    _poly_path,
    sample_quad,
    sample_cubic,
    union_paths,
    skia_path_to_ttglyph,
)


# ---------------------------------------------------------------------------
# Pure Mathematical & Unified Jade-Bevel Primitives (Y-up, 1000 UPM)
# ---------------------------------------------------------------------------

def _dedup_pts(pts: list[tuple[float, float]], eps: float = 0.60) -> list[tuple[float, float]]:
    out: list[tuple[float, float]] = []
    for p in pts:
        if not out or math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > eps:
            out.append(p)
    if len(out) > 2 and math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) <= eps:
        out.pop()
    return out


def rect_path(x0: float, y0: float, x1: float, y1: float) -> skia.Path:
    if x1 < x0:
        x0, x1 = x1, x0
    if y1 < y0:
        y0, y1 = y1, y0
    p = skia.Path()
    if (x1 - x0) > 0.1 and (y1 - y0) > 0.1:
        p.addRect(skia.Rect.MakeLTRB(x0, y0, x1, y1))
    return p


def clip_box(path: skia.Path, x0: float, y0: float, x1: float, y1: float) -> skia.Path:
    if path is None or path.isEmpty():
        return skia.Path()
    r = rect_path(x0, y0, x1, y1)
    res = skia.Op(path, r, skia.PathOp.kIntersect_PathOp)
    return res if res is not None else path


def diff_path(a: skia.Path, b: skia.Path) -> skia.Path:
    if a is None or a.isEmpty():
        return skia.Path()
    if b is None or b.isEmpty():
        return a
    res = skia.Op(a, b, skia.PathOp.kDifference_PathOp)
    return res if res is not None else a


def clip_left_of(path: skia.Path, p_top: tuple[float, float], p_bot: tuple[float, float], y_lo: float, y_hi: float, x_far_l: float) -> skia.Path:
    """Keep portion of path strictly LEFT of boundary line p_top -> p_bot (clamped vertically outside segment)."""
    if path is None or path.isEmpty():
        return skia.Path()
    dy = max(1e-4, p_top[1] - p_bot[1])
    slope = (p_top[0] - p_bot[0]) / dy
    x_at_hi = p_top[0] + slope * max(0.0, y_hi - p_top[1])
    poly = _poly_path([
        (x_far_l, y_hi), (x_at_hi, y_hi), (p_top[0], p_top[1]),
        (p_bot[0], p_bot[1]), (p_bot[0], y_lo), (x_far_l, y_lo),
    ])
    res = skia.Op(path, poly, skia.PathOp.kIntersect_PathOp)
    return res if res is not None else path


def clip_right_of(path: skia.Path, p_top: tuple[float, float], p_bot: tuple[float, float], y_lo: float, y_hi: float, x_far_r: float) -> skia.Path:
    """Keep portion of path strictly RIGHT of boundary line p_top -> p_bot (clamped vertically outside segment)."""
    if path is None or path.isEmpty():
        return skia.Path()
    dy = max(1e-4, p_top[1] - p_bot[1])
    slope = (p_top[0] - p_bot[0]) / dy
    x_at_hi = p_top[0] + slope * max(0.0, y_hi - p_top[1])
    poly = _poly_path([
        (x_at_hi, y_hi), (x_far_r, y_hi), (x_far_r, y_lo),
        (p_bot[0], y_lo), (p_bot[0], p_bot[1]), (p_top[0], p_top[1]),
    ])
    res = skia.Op(path, poly, skia.PathOp.kIntersect_PathOp)
    return res if res is not None else path


def hei_vstem(x0: float, y0: float, x1: float, y1: float, flare: float = 0.030, top_bevel_deg: float = 0.0) -> skia.Path:
    """Precision T-Square vertical stem: confident 14° top chamfer scaled cleanly across all weights."""
    if x1 < x0:
        x0, x1 = x1, x0
    if y1 < y0:
        y0, y1 = y1, y0
    w = x1 - x0
    h = y1 - y0
    if w <= 0.5 or h <= 0.5:
        return skia.Path()

    b_scale = min(1.0, max(0.0, (w - 13.0) / 14.0)) if h > w * 1.35 else 0.0
    dy_top = min(h * 0.16, w * math.tan(math.radians(top_bevel_deg)) * b_scale) if top_bevel_deg > 0.1 else 0.0

    s_waist = min(1.0, max(0.0, (w - 34.0) / 34.0)) * min(1.0, max(0.0, (h / w - 3.0) / 3.0))
    dx = w * flare * s_waist if flare > 0.004 else 0.0

    if dx < 0.60 and dy_top < 0.60:
        return rect_path(x0, y0, x1, y1)
    if dx < 0.60:
        return _poly_path([(x0, y1), (x1, y1 - dy_top), (x1, y0), (x0, y0)])

    right = sample_cubic((x1, y1 - dy_top), (x1 - dx, y1 - dy_top - 0.30 * (h - dy_top)), (x1 - dx, y0 + 0.30 * (h - dy_top)), (x1, y0), 10)
    left = sample_cubic((x0, y0), (x0 + dx, y0 + 0.30 * h), (x0 + dx, y1 - 0.30 * h), (x0, y1), 10)
    return _poly_path(_dedup_pts(right + left))


def hei_hbar(x0: float, y0: float, x1: float, y1: float, flare: float = 0.026, right_cut_deg: float = 0.0, left_cut_deg: float = 0.0) -> skia.Path:
    """Precision T-Square horizontal bar: crisp unmistakable 18° chisel bevel across letters, digits & symbols."""
    if x1 < x0:
        x0, x1 = x1, x0
    if y1 < y0:
        y0, y1 = y1, y0
    w = x1 - x0
    h = y1 - y0
    if w <= 0.5 or h <= 0.5:
        return skia.Path()

    b_scale = min(1.0, max(0.0, (h - 12.0) / 14.0)) if w > h * 1.15 else 0.0
    dx_r = min(w * 0.28, h * math.tan(math.radians(right_cut_deg)) * b_scale) if right_cut_deg > 0.1 else 0.0
    dx_l = min(w * 0.24, h * math.tan(math.radians(left_cut_deg)) * b_scale) if left_cut_deg > 0.1 else 0.0

    s_waist = min(1.0, max(0.0, (h - 30.0) / 32.0)) * min(1.0, max(0.0, (w / h - 3.0) / 3.0))
    dy = h * flare * s_waist if flare > 0.004 else 0.0

    if dy < 0.60 and dx_r < 0.60 and dx_l < 0.60:
        return rect_path(x0, y0, x1, y1)
    if dy < 0.60:
        return _poly_path([(x0 + dx_l, y1), (x1, y1), (x1 - dx_r, y0), (x0, y0)])

    top = sample_cubic((x0 + dx_l, y1), (x0 + 0.30 * w, y1 - dy), (x1 - 0.30 * w, y1 - dy), (x1, y1), 10)
    bot = sample_cubic((x1 - dx_r, y0), (x1 - 0.30 * w, y0 + dy), (x0 + 0.30 * w, y0 + dy), (x0, y0), 10)
    return _poly_path(_dedup_pts(top + bot))


def _super_arc(cx: float, cy: float, rx: float, ry: float, a0: float, a1: float, exp: float = 2.40, steps: int = 16) -> list[tuple[float, float]]:
    pts = []
    inv_e = 2.0 / exp
    for i in range(steps + 1):
        t = a0 + (a1 - a0) * (i / steps)
        ct, st = math.cos(t), math.sin(t)
        pts.append((
            cx + math.copysign(abs(ct) ** inv_e, ct) * rx,
            cy + math.copysign(abs(st) ** inv_e, st) * ry,
        ))
    return pts


def _super_rect_4c_pts(x0: float, y0: float, x1: float, y1: float, r_tl, r_tr, r_br, r_bl, exp: float = 2.36) -> list[tuple[float, float]]:
    w, h = max(0.5, x1 - x0), max(0.5, y1 - y0)

    def _norm(r):
        rx, ry = r if isinstance(r, tuple) else (r, r)
        return max(0.0, min(rx, w * 0.48)), max(0.0, min(ry, h * 0.48))

    tlx, tly = _norm(r_tl); trx, try_ = _norm(r_tr)
    brx, bry = _norm(r_br); blx, bly = _norm(r_bl)

    if tlx + trx > w * 0.96:
        s = (w * 0.96) / (tlx + trx); tlx *= s; trx *= s
    if blx + brx > w * 0.96:
        s = (w * 0.96) / (blx + brx); blx *= s; brx *= s
    if tly + bly > h * 0.96:
        s = (h * 0.96) / (tly + bly); tly *= s; bly *= s
    if try_ + bry > h * 0.96:
        s = (h * 0.96) / (try_ + bry); try_ *= s; bry *= s

    pts: list[tuple[float, float]] = []
    if trx > 1.2 and try_ > 1.2:
        pts.extend(_super_arc(x1 - trx, y1 - try_, trx, try_, math.pi * 0.5, 0.0, exp, 16))
    else:
        pts.append((x1, y1))
    if brx > 1.2 and bry > 1.2:
        pts.extend(_super_arc(x1 - brx, y0 + bry, brx, bry, 0.0, -math.pi * 0.5, exp, 16))
    else:
        pts.append((x1, y0))
    if blx > 1.2 and bly > 1.2:
        pts.extend(_super_arc(x0 + blx, y0 + bly, blx, bly, -math.pi * 0.5, -math.pi, exp, 16))
    else:
        pts.append((x0, y0))
    if tlx > 1.2 and tly > 1.2:
        pts.extend(_super_arc(x0 + tlx, y1 - tly, tlx, tly, math.pi, math.pi * 0.5, exp, 16))
    else:
        pts.append((x0, y1))
    return _dedup_pts(pts)


def super_rect_4c(x0, y0, x1, y1, r_tl, r_tr, r_br, r_bl, exp=2.36) -> skia.Path:
    return _poly_path(_super_rect_4c_pts(x0, y0, x1, y1, r_tl, r_tr, r_br, r_bl, exp=exp))


def super_ring_4c(x0, y0, x1, y1, vw, hw, r_tl, r_tr, r_br, r_bl, exp=2.36, vw_right=None) -> skia.Path:
    outer_pts = _super_rect_4c_pts(x0, y0, x1, y1, r_tl, r_tr, r_br, r_bl, exp=exp)
    vr = vw if vw_right is None else vw_right
    ix0, iy0, ix1, iy1 = x0 + vw, y0 + hw, x1 - vr, y1 - hw
    if ix1 <= ix0 + 2.0 or iy1 <= iy0 + 2.0:
        return _poly_path(outer_pts)

    def _inset(r, vx):
        rx, ry = r if isinstance(r, tuple) else (r, r)
        return (max(0.0, rx - vx * 0.86) if rx > 1.2 else 0.0,
                max(0.0, ry - hw * 0.86) if ry > 1.2 else 0.0)

    inner_pts = _super_rect_4c_pts(
        ix0, iy0, ix1, iy1,
        _inset(r_tl, vw), _inset(r_tr, vr), _inset(r_br, vr), _inset(r_bl, vw),
        exp=max(2.08, exp - 0.10),
    )
    p = skia.Path()
    p.setFillType(skia.PathFillType.kWinding)
    p.addPath(_poly_path(outer_pts))
    p.addPath(_poly_path(list(reversed(inner_pts))))
    return p


def super_rect_path(x0, y0, x1, y1, rx_l, rx_r, ry_b, ry_t, exp=2.36) -> skia.Path:
    return super_rect_4c(x0, y0, x1, y1, (rx_l, ry_t), (rx_r, ry_t), (rx_r, ry_b), (rx_l, ry_b), exp=exp)


def super_ring(x0, y0, x1, y1, vw, hw, rx_l, rx_r, ry_b, ry_t, exp=2.36, vw_right=None) -> skia.Path:
    return super_ring_4c(x0, y0, x1, y1, vw, hw, (rx_l, ry_t), (rx_r, ry_t), (rx_r, ry_b), (rx_l, ry_b), exp=exp, vw_right=vw_right)


def horiz_slice_w(dx: float, dy: float, perp_w: float, max_w: float) -> float:
    dy_a = max(1e-3, abs(dy))
    return min(max_w, perp_w * (math.hypot(dx, dy_a) / dy_a))


def diag_strip(p0: tuple[float, float], p1: tuple[float, float], perp_w: float, ext: float = 0.0) -> skia.Path:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = max(1e-6, math.hypot(dx, dy))
    tx, ty = dx / L, dy / L
    nx, ny = -ty * 0.5 * perp_w, tx * 0.5 * perp_w
    a = (p0[0] - tx * ext, p0[1] - ty * ext)
    b = (p1[0] + tx * ext, p1[1] + ty * ext)
    return _poly_path([(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)])


def miter_chevron(p0: tuple[float, float], pv: tuple[float, float], p1: tuple[float, float], stroke_w: float) -> skia.Path:
    def _unit(a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = max(1e-6, math.hypot(dx, dy))
        return dx / L, dy / L

    def _intersect(a, da, b, db):
        det = da[0] * db[1] - da[1] * db[0]
        if abs(det) < 1e-6:
            return (0.5 * (a[0] + b[0]), 0.5 * (a[1] + b[1]))
        t = ((b[0] - a[0]) * db[1] - (b[1] - a[1]) * db[0]) / det
        return (a[0] + t * da[0], a[1] + t * da[1])

    t1, t2 = _unit(p0, pv), _unit(pv, p1)
    n1, n2 = (-t1[1], t1[0]), (-t2[1], t2[0])
    hw = 0.5 * stroke_w
    l0 = (p0[0] + n1[0] * hw, p0[1] + n1[1] * hw)
    r0 = (p0[0] - n1[0] * hw, p0[1] - n1[1] * hw)
    l1 = (p1[0] + n2[0] * hw, p1[1] + n2[1] * hw)
    r1 = (p1[0] - n2[0] * hw, p1[1] - n2[1] * hw)
    return _poly_path([l0, _intersect(l0, t1, l1, t2), l1, r1, _intersect(r0, t1, r1, t2), r0])


def smooth_ribbon(
    backbone: list[tuple[float, float]],
    hw: float,
    vw: float,
    width_scales: list[float] | None = None,
    cap_start: str = "flat",
    cap_end: str = "flat",
) -> skia.Path:
    n = len(backbone)
    if n < 2:
        return skia.Path()
    left_pts, right_pts = [], []
    for i in range(n):
        if i == 0:
            tx, ty = backbone[1][0] - backbone[0][0], backbone[1][1] - backbone[0][1]
        elif i == n - 1:
            tx, ty = backbone[-1][0] - backbone[-2][0], backbone[-1][1] - backbone[-2][1]
        else:
            tx, ty = backbone[i + 1][0] - backbone[i - 1][0], backbone[i + 1][1] - backbone[i - 1][1]
        L = max(1e-6, math.hypot(tx, ty))
        tx /= L; ty /= L
        nx, ny = -ty, tx
        w = math.hypot(hw * tx, vw * ty)
        if width_scales is not None:
            w *= width_scales[i]
        hw_i = 0.5 * w
        px, py = backbone[i]
        left_pts.append((px + nx * hw_i, py + ny * hw_i))
        right_pts.append((px - nx * hw_i, py - ny * hw_i))

    if cap_start == "horizontal":
        y_s = backbone[0][1]
        left_pts[0] = (left_pts[0][0], y_s); right_pts[0] = (right_pts[0][0], y_s)
    elif cap_start == "vertical":
        x_s = backbone[0][0]
        left_pts[0] = (x_s, left_pts[0][1]); right_pts[0] = (x_s, right_pts[0][1])
    elif cap_start == "point":
        left_pts[0] = backbone[0]; right_pts[0] = backbone[0]

    if cap_end == "horizontal":
        y_e = backbone[-1][1]
        left_pts[-1] = (left_pts[-1][0], y_e); right_pts[-1] = (right_pts[-1][0], y_e)
    elif cap_end == "vertical":
        x_e = backbone[-1][0]
        left_pts[-1] = (x_e, left_pts[-1][1]); right_pts[-1] = (x_e, right_pts[-1][1])
    elif cap_end == "point":
        left_pts[-1] = backbone[-1]; right_pts[-1] = backbone[-1]

    return _poly_path(_dedup_pts(left_pts + list(reversed(right_pts))))


def draw_upright_S_backbone(x0: float, y0: float, x1: float, y1: float, vw: float, hw: float) -> tuple[list[tuple[float, float]], list[float]]:
    """
    Rock-solid upright Neo-Grotesque S spine (ZERO drunk/leaning tilt!):
    - Upper loop is optically narrower than lower loop (authentic Helvetica/PingFang stability!)
    - True vertical outer flanks at upper-left (y=0.73H) and lower-right (y=0.26H)
    - Poised compact center spine curving smoothly through (MX, MY + 0.02*H)
    - Clean horizontal top/bottom apertures
    """
    L = x0 + 0.50 * vw
    R = x1 - 0.50 * vw
    B = y0 + 0.50 * hw
    T = y1 - 0.50 * hw
    W = max(6.0, R - L)
    H = max(6.0, T - B)
    MX = 0.5 * (L + R)
    MY = 0.5 * (B + T)
    # Narrower upper loop (+4% inset left & right) creates instant upright vertical balance!
    Lu = L + 0.045 * W
    Ru = R - 0.035 * W
    mid_y = B + 0.52 * H
    pts = (
        # Upper-right opening up over top crown to upper-left vertical flank
        sample_cubic((Ru, T - 0.17 * H), (Ru, T), (MX + 0.24 * W, T), (MX - 0.01 * W, T), 12)[:-1]
        + sample_cubic((MX - 0.01 * W, T), (Lu + 0.14 * W, T), (Lu, T - 0.06 * H), (Lu, B + 0.74 * H), 14)[:-1]
        # Poised center transition (vertical tangent at upper-left -> centered inflection -> vertical tangent at lower-right!)
        + sample_cubic((Lu, B + 0.74 * H), (Lu, B + 0.57 * H), (MX - 0.14 * W, mid_y + 0.03 * H), (MX, mid_y), 14)[:-1]
        + sample_cubic((MX, mid_y), (MX + 0.16 * W, mid_y - 0.03 * H), (R, B + 0.44 * H), (R, B + 0.26 * H), 14)[:-1]
        # Lower-right vertical flank curving smoothly around grounded bottom crown to lower-left opening
        + sample_cubic((R, B + 0.26 * H), (R, B + 0.05 * H), (R - 0.16 * W, B), (MX + 0.01 * W, B), 14)[:-1]
        + sample_cubic((MX + 0.01 * W, B), (L + 0.22 * W, B), (L, B + 0.02 * H), (L, B + 0.18 * H), 12)
    )
    n = len(pts)
    scales = [1.0 - 0.06 * math.exp(-((i / (n - 1) - 0.5) / 0.16) ** 2) for i in range(n)]
    return pts, scales


def draw_single_stroke_ampersand(wb: float, hw_val: float, vw_val: float, is_hei: bool = True) -> skia.Path:
    """
    TRUE ONE-SINGLE-CONTINUOUS-STROKE Ampersand (&) — ZERO disconnected pieces, ZERO dead-end stubs!
    Traces in ONE unbroken fluid curve:
    bottom-right foot -> up-left crossing -> upper bowl loop -> down-left crossing -> wide lower belly -> right middle arm!
    """
    pts = (
        # 1. Start bottom-right tail -> sweep up-left through crossing into upper-left climb
        sample_cubic((705, -24), (565, 130), (395, 315), (265, 515), 18)[:-1]
        # 2. Curve smoothly around the top bowl (left -> top -> right)
        + sample_cubic((265, 515), (212, 600), (222, 765), (378, 765), 16)[:-1]
        + sample_cubic((378, 765), (512, 765), (532, 635), (475, 535), 16)[:-1]
        # 3. Sweep down-left from upper bowl right flank into the lower-left waist & belly!
        + sample_cubic((475, 535), (415, 435), (140, 368), (140, 178), 20)[:-1]
        # 4. Wrap smoothly around the wide bottom belly
        + sample_cubic((140, 178), (140, -18), (345, -48), (485, 48), 18)[:-1]
        # 5. Sweep gracefully up-right across the tail to the right middle arm!
        + sample_cubic((485, 48), (575, 112), (630, 225), (675, 348), 16)
    )
    n = len(pts)
    # Slight optical thinning right where the upper loop closes into the waist for crisp counter breathing
    scales = [1.0 - 0.10 * math.exp(-((i / (n - 1) - 0.50) / 0.12) ** 2) for i in range(n)]
    if is_hei:
        return smooth_ribbon(pts, hw_val * wb, vw_val * wb, width_scales=scales, cap_start="horizontal", cap_end="horizontal")
    from stroke_engine import stroke_ribbon
    return stroke_ribbon(pts, hw=hw_val * wb, vw=vw_val * wb, width_scales=scales, cap_start="flat", cap_end="flat")


def draw_single_stroke_at(wb: float, hw_val: float, vw_val: float, is_hei: bool = True) -> skia.Path:
    """Cohesive modern @ where the inner lowercase `a` bowl flows directly into the outer spiral!"""
    # Inner `a` bowl + stem
    inner = (
        sample_cubic((592, 468), (545, 575), (345, 580), (292, 435), 16)[:-1]
        + sample_cubic((292, 435), (255, 330), (305, 195), (435, 195), 16)[:-1]
        + sample_cubic((435, 195), (535, 195), (578, 285), (595, 365), 12)
    )
    # Stem descending from right of `a` then sweeping UP and AROUND the full outer spiral!
    outer = (
        sample_cubic((602, 545), (596, 420), (578, 275), (595, 225), 14)[:-1]
        + sample_cubic((595, 225), (622, 165), (758, 195), (775, 375), 16)[:-1]
        + sample_cubic((775, 375), (795, 650), (635, 780), (455, 780), 18)[:-1]
        + sample_cubic((455, 780), (225, 780), (108, 610), (108, 375), 18)[:-1]
        + sample_cubic((108, 375), (108, 115), (275, -45), (495, -45), 18)[:-1]
        + sample_cubic((495, -45), (610, -45), (685, -12), (735, 24), 10)
    )
    if is_hei:
        return union_paths([
            smooth_ribbon(inner, hw_val * wb, vw_val * wb, cap_start="flat", cap_end="flat"),
            smooth_ribbon(outer, hw_val * wb * 0.94, vw_val * wb * 0.94, cap_start="horizontal", cap_end="vertical"),
        ])
    from stroke_engine import stroke_ribbon
    return union_paths([
        stroke_ribbon(inner, hw=hw_val * wb, vw=vw_val * wb, cap_start="flat", cap_end="flat"),
        stroke_ribbon(outer, hw=hw_val * wb * 0.94, vw=vw_val * wb * 0.94, cap_start="flat", cap_end="flat"),
    ])


# ---------------------------------------------------------------------------
# Optical Stroke Weight Calculator (Harmonized With Noto Sans SC / PingFang)
# ---------------------------------------------------------------------------

def calc_hei_weights(x0: float, y0: float, x1: float, y1: float, role: str = "normal") -> tuple[float, float]:
    w = max(40.0, x1 - x0)
    h = max(40.0, y1 - y0)
    min_dim = min(w, h)
    eff = 0.55 * math.sqrt(w * h) + 0.45 * min_dim

    if role == "enclosure":
        vw = 64.0
        hw = 58.0
        return hw, vw

    t = max(0.0, min(1.0, (eff - 190.0) / 590.0))
    vw = 33.5 + 47.5 * (t ** 0.80)
    hw = vw / 1.10

    vw = min(vw, w * 0.235)
    hw = min(hw, h * 0.198)
    hw = min(hw, vw * 0.94)
    return max(17.5, hw), max(20.5, vw)


_HEI_MAX_ASPECT = {
    "I": 1.10, "J": 1.40, "P": 1.50, "B": 1.50, "R": 1.55, "F": 1.60,
    "O": 1.65, "Q": 1.60, "C": 1.65, "G": 1.60, "S": 1.18, "U": 1.60,
    "A": 1.80, "V": 1.80, "X": 1.80, "Y": 1.80, "Z": 1.85,
}


# ---------------------------------------------------------------------------
# 26 TSquare Edge Letters
# ---------------------------------------------------------------------------

def draw_letter(ch: str, box: tuple[float, float, float, float], weight_boost: float = 1.0, bar_frac: float | None = None, join_frac: float | None = None, keystone: bool = False, ref_box: tuple[float, float, float, float] | None = None) -> skia.Path:
    ch = ch.upper()
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    max_ar = _HEI_MAX_ASPECT.get(ch)
    if max_ar is not None and bh > 1 and (bw / bh) > max_ar:
        adj_w = 0.22 * bw + 0.78 * (bh * max_ar)
        mid_x = 0.5 * (x0 + x1)
        x0, x1 = mid_x - 0.5 * adj_w, mid_x + 0.5 * adj_w

    # Special upright optical proportion for S in full-height near-square solo slots ONLY (never shrink half-height quadrant S!)
    if ch == "S" and bh > 540 and 0.86 < (x1 - x0) / bh < 1.25:
        target_w = bh * 0.84
        mid_x = 0.5 * (x0 + x1)
        x0, x1 = mid_x - 0.5 * target_w, mid_x + 0.5 * target_w

    if ch == "I" and ref_box is not None:
        w_ref = max(40.0, ref_box[2] - ref_box[0])
        h_ref = max(40.0, ref_box[3] - ref_box[1])
        hw, vw = calc_hei_weights(ref_box[0], ref_box[1], ref_box[2], ref_box[3])
    elif ch == "I" and (x1 - x0) < (y1 - y0) * 0.38:
        w_ref = max(x1 - x0, (y1 - y0) * 0.36)
        h_ref = y1 - y0
        hw, vw = calc_hei_weights(0.0, y0, w_ref, y1)
    else:
        w_ref = x1 - x0
        h_ref = y1 - y0
        hw, vw = calc_hei_weights(x0, y0, x1, y1)
    max_vw_r = 0.355 if weight_boost > 1.38 else (0.300 if weight_boost > 1.20 else 0.270)
    max_hw_r = 0.285 if weight_boost > 1.38 else (0.242 if weight_boost > 1.20 else 0.218)
    hw = min(hw * weight_boost, max(17.5, h_ref * max_hw_r))
    vw = min(vw * weight_boost, max(20.5, w_ref * max_vw_r))
    if ch == "I":
        vw = min(vw, (x1 - x0) * 0.56)
    hw = min(hw, vw * 0.94)

    W = max(8.0, x1 - x0)
    H = max(8.0, y1 - y0)
    MX = 0.5 * (x0 + x1)
    MY = 0.5 * (y0 + y1)
    ovs_r = min(13.0, H * 0.016)
    ovs_p = min(8.5, H * 0.010)
    parts: list[skia.Path] = []

    if ch == "A":
        y_top = y1 + ovs_p
        H_a = y_top - y0
        apex_w = min(vw * 1.12, W * 0.24)
        dx_leg = (MX - 0.5 * apex_w) - x0
        leg_h_bot = max(apex_w * 0.56, horiz_slice_w(dx_leg, H_a, vw * 0.95, W * 0.35))
        leg_h_top = max(apex_w * 0.56, leg_h_bot * 0.92)
        leg_l = _poly_path([(MX - 0.5 * apex_w, y_top), (MX - 0.5 * apex_w + leg_h_top, y_top), (x0 + leg_h_bot, y0), (x0, y0)])
        leg_r = _poly_path([(MX + 0.5 * apex_w - leg_h_top, y_top), (MX + 0.5 * apex_w, y_top), (x1, y0), (x1 - leg_h_bot, y0)])
        leg_l = clip_left_of(leg_l, (MX + 0.5 * apex_w, y_top), (x1, y0), y0 - 20, y_top + 20, x0 - 80)
        leg_r = clip_right_of(leg_r, (MX - 0.5 * apex_w, y_top), (x0, y0), y0 - 20, y_top + 20, x1 + 80)
        parts.append(clip_box(leg_l, x0, y0, x1, y_top))
        parts.append(clip_box(leg_r, x0, y0, x1, y_top))
        bar_h = hw * 0.88
        bar_y0 = y0 + (bar_frac if bar_frac is not None else 0.27) * H
        t_bar = (bar_y0 + 0.5 * bar_h - y0) / H_a
        bx_l = x0 + t_bar * dx_leg + leg_h_bot * 0.22
        bx_r = x1 - t_bar * dx_leg - leg_h_bot * 0.22
        parts.append(rect_path(bx_l, bar_y0, bx_r, bar_y0 + bar_h))

    elif ch == "B":
        mid_y = y0 + 0.525 * H
        hw_m = hw * 0.89
        u_y0, l_y1 = mid_y - 0.50 * hw_m, mid_y + 0.50 * hw_m
        ux1 = x1 - 0.055 * W
        uh, lh = y1 - u_y0, l_y1 - y0
        parts.append(super_ring(x0, u_y0, ux1, y1, vw * 0.96, hw * 0.95, 0.0, min((ux1 - x0) * 0.55, uh * 0.49), uh * 0.49, uh * 0.49, exp=2.28, vw_right=vw * 0.94))
        parts.append(super_ring(x0, y0, x1, l_y1, vw, hw * 0.98, 0.0, min(W * 0.55, lh * 0.49), lh * 0.49, lh * 0.49, exp=2.28, vw_right=vw * 0.98))

    elif ch == "C":
        cy0, cy1 = y0 - ovs_r, y1 + ovs_r
        cH = cy1 - cy0
        rx, ry = min(W * 0.46, cH * 0.44), min(cH * 0.43, W * 0.48)
        ring = super_ring(x0, cy0, x1, cy1, vw, hw, rx, rx, ry, ry, exp=2.36)
        cut_top = cy1 - max(hw * 1.15, min(ry * 0.80, cH * 0.30))
        cut_bot = cy0 + max(hw * 1.15, min(ry * 0.80, cH * 0.30))
        if cut_top <= cut_bot + 10.0:
            cut_top, cut_bot = MY + 0.14 * cH, MY - 0.14 * cH
        # Matching subtle 14° architectural bevel cut on C aperture
        dy_c = hw * 0.26
        parts.append(diff_path(ring, _poly_path([(MX + 0.02 * W, cut_bot - dy_c), (x1 + 40.0, cut_bot + dy_c), (x1 + 40.0, cut_top - dy_c), (MX + 0.02 * W, cut_top + dy_c)])))

    elif ch == "D":
        rx_r, ry = min(W * 0.58, H * 0.47), min(H * 0.45, W * 0.54)
        parts.append(super_ring(x0, y0, x1, y1, vw, hw, 0.0, rx_r, ry, ry, exp=2.32, vw_right=vw * 0.98))

    elif ch == "E":
        parts.append(hei_vstem(x0, y0, x0 + vw, y1, flare=0.028, top_bevel_deg=0.0))
        parts.append(hei_hbar(x0, y1 - hw, x1, y1, flare=0.024, right_cut_deg=18.0))
        mid_y = y0 + 0.51 * H
        parts.append(hei_hbar(x0 + 0.25 * vw, mid_y - 0.46 * hw, x1 - 0.11 * W, mid_y + 0.46 * hw, flare=0.020, right_cut_deg=18.0))
        parts.append(hei_hbar(x0, y0, x1, y0 + hw, flare=0.024, right_cut_deg=18.0))

    elif ch == "F":
        parts.append(hei_vstem(x0, y0, x0 + vw, y1, flare=0.030, top_bevel_deg=0.0))
        parts.append(hei_hbar(x0, y1 - hw, x1, y1, flare=0.024, right_cut_deg=18.0))
        mid_y = y0 + 0.50 * H
        parts.append(hei_hbar(x0 + 0.25 * vw, mid_y - 0.46 * hw, x1 - 0.13 * W, mid_y + 0.46 * hw, flare=0.020, right_cut_deg=18.0))

    elif ch == "G":
        gy0, gy1 = y0 - ovs_r, y1 + ovs_r
        gH = gy1 - gy0
        rx, ry = min(W * 0.46, gH * 0.44), min(gH * 0.43, W * 0.48)
        ring = super_ring(x0, gy0, x1, gy1, vw, hw, rx, rx, ry, ry, exp=2.36)
        mid_y = gy0 + 0.48 * gH
        cut_top = gy1 - max(hw * 1.15, min(ry * 0.78, gH * 0.29))
        cut_bot = mid_y + 0.46 * hw
        dy_g = hw * 0.24
        if cut_top > cut_bot + 4.0:
            ring = diff_path(ring, _poly_path([(MX + 0.02 * W, cut_bot), (x1 + 40.0, cut_bot), (x1 + 40.0, cut_top - dy_g), (MX + 0.02 * W, cut_top + dy_g)]))
        else:
            ring = diff_path(ring, rect_path(MX + 0.02 * W, mid_y + 0.25 * hw, x1 + 40.0, gy1 - hw * 1.05))
        parts.append(ring)
        parts.append(rect_path(MX - 0.03 * W, mid_y - 0.46 * hw, x1 - 0.15 * vw, mid_y + 0.46 * hw))

    elif ch == "H":
        parts.append(hei_vstem(x0, y0, x0 + vw, y1, flare=0.030, top_bevel_deg=14.0))
        parts.append(hei_vstem(x1 - vw, y0, x1, y1, flare=0.030, top_bevel_deg=14.0))
        mid_y = y0 + 0.515 * H
        parts.append(rect_path(x0 + 0.15 * vw, mid_y - 0.46 * hw, x1 - 0.15 * vw, mid_y + 0.46 * hw))

    elif ch == "I":
        cap_w = min(W, max(W * 0.72, vw * 2.35))
        cx0, cx1 = MX - 0.5 * cap_w, MX + 0.5 * cap_w
        parts.append(hei_vstem(MX - 0.51 * vw, y0, MX + 0.51 * vw, y1, flare=0.030, top_bevel_deg=0.0))
        parts.append(hei_hbar(cx0, y1 - hw * 0.94, cx1, y1, flare=0.020, right_cut_deg=18.0))
        parts.append(hei_hbar(cx0, y0, cx1, y0 + hw * 0.94, flare=0.020, right_cut_deg=18.0))

    elif ch == "J":
        jy0 = y0 - ovs_r
        jH = y1 - jy0
        rx, ry = min(W * 0.48, jH * 0.42), min(jH * 0.38, W * 0.46)
        jx1 = x0 + 0.88 * W
        ring = super_ring(x0, jy0, jx1, y1, vw, hw, rx, rx, ry, 0.0, exp=2.34)
        cut_bot = jy0 + max(hw * 1.18, min(ry * 0.90, jH * 0.31))
        ring = diff_path(ring, rect_path(x0 - 20.0, cut_bot, jx1 - vw, y1 + 20.0))
        parts.append(ring)
        parts.append(hei_hbar(x0 + 0.16 * W, y1 - hw * 0.94, x1, y1, flare=0.018, right_cut_deg=18.0))

    elif ch == "K":
        parts.append(hei_vstem(x0, y0, x0 + vw, y1, flare=0.028, top_bevel_deg=14.0))
        # Exact constant-thickness parallel diagonal bands (eliminates wide-flat wedge distortion in LOOK/BOOK!)
        ky_meet = y0 + 0.36 * H
        p_u0 = (x0 + 0.72 * vw, ky_meet)
        dx_est = max(12.0, x1 - p_u0[0] - 0.55 * vw)
        dy_u = max(12.0, y1 - ky_meet)
        L_u = math.hypot(dx_est, dy_u)
        sw_u = math.hypot(hw * 0.96 * (dx_est / L_u), vw * 0.94 * (dy_u / L_u))
        u_h = min(sw_u * L_u / dy_u, (x1 - x0 - vw) * 0.44)
        p_u1 = (x1 - 0.50 * u_h, y1)
        upper_arm = diag_strip(p_u0, p_u1, sw_u, ext=max(sw_u * 2.5, 160.0))
        parts.append(clip_box(upper_arm, x0 + 0.45 * vw, y0, x1, y1))

        t_j = 0.33
        jx = p_u0[0] + t_j * (p_u1[0] - p_u0[0])
        jy = p_u0[1] + t_j * (p_u1[1] - p_u0[1])
        dx_l = max(12.0, x1 - jx - 0.50 * vw)
        dy_l = max(12.0, jy - y0)
        L_l = math.hypot(dx_l, dy_l)
        sw_l = math.hypot(hw * 0.98 * (dx_l / L_l), vw * 0.96 * (dy_l / L_l))
        l_h = min(sw_l * L_l / dy_l, (x1 - x0 - vw) * 0.45)
        p_l1 = (x1 - 0.50 * l_h, y0)
        lower_leg = diag_strip((jx, jy), p_l1, sw_l, ext=max(sw_l * 2.5, 160.0))
        dux, duy = p_u1[0] - p_u0[0], p_u1[1] - p_u0[1]
        ul = max(1e-6, math.hypot(dux, duy))
        nx_u, ny_u = -duy / ul, dux / ul
        ax0, ay0 = p_u0[0] + nx_u * (0.48 * sw_u), p_u0[1] + ny_u * (0.48 * sw_u)
        ax1, ay1 = p_u1[0] + nx_u * (0.48 * sw_u), p_u1[1] + ny_u * (0.48 * sw_u)
        halfplane = _poly_path([(x0 - 80, y0 - 80), (x1 + 80, y0 - 80), (x1 + 80, y1 + 80), (ax1, ay1), (ax0, ay0), (x0 - 80, ay0)])
        leg_clipped = skia.Op(lower_leg, halfplane, skia.PathOp.kIntersect_PathOp)
        parts.append(clip_box(leg_clipped if leg_clipped is not None else lower_leg, x0 + 0.45 * vw, y0, x1, y1))

    elif ch == "L":
        parts.append(hei_vstem(x0, y0, x0 + vw, y1, flare=0.030, top_bevel_deg=14.0))
        parts.append(hei_hbar(x0, y0, x1, y0 + hw, flare=0.024, right_cut_deg=18.0))

    elif ch == "M":
        vw_m = min(vw * 0.94, W * 0.24)
        parts.append(hei_vstem(x0, y0, x0 + vw_m, y1, flare=0.024, top_bevel_deg=0.0))
        parts.append(hei_vstem(x1 - vw_m, y0, x1, y1, flare=0.024, top_bevel_deg=0.0))
        vy = y0 + 0.17 * H
        apex_w = min(vw_m * 1.06, W * 0.21)
        dx_m = (MX - 0.5 * apex_w) - x0
        dm_top = max(apex_w * 0.56, horiz_slice_w(dx_m, y1 - vy, vw_m * 0.92, W * 0.29))
        dm_bot = max(apex_w * 0.56, dm_top * 0.92)
        dl_p = _poly_path([(x0 + 0.06 * vw_m, y1), (x0 + dm_top, y1), (MX - 0.5 * apex_w + dm_bot, vy), (MX - 0.5 * apex_w, vy)])
        dr_p = _poly_path([(x1 - dm_top, y1), (x1 - 0.06 * vw_m, y1), (MX + 0.5 * apex_w, vy), (MX + 0.5 * apex_w - dm_bot, vy)])
        dl_p = clip_left_of(dl_p, (x1 - 0.06 * vw_m, y1), (MX + 0.5 * apex_w, vy), vy - 20, y1 + 20, x0 - 80)
        dr_p = clip_right_of(dr_p, (x0 + 0.06 * vw_m, y1), (MX - 0.5 * apex_w, vy), vy - 20, y1 + 20, x1 + 80)
        parts.append(clip_box(dl_p, x0, vy, x1, y1))
        parts.append(clip_box(dr_p, x0, vy, x1, y1))

    elif ch == "N":
        vw_n = min(vw * 0.94, W * 0.25)
        parts.append(hei_vstem(x0, y0, x0 + vw_n, y1, flare=0.024, top_bevel_deg=0.0))
        parts.append(hei_vstem(x1 - vw_n, y0, x1, y1, flare=0.024, top_bevel_deg=14.0))
        dn_h = max(vw_n, horiz_slice_w((x1 - vw_n) - x0, H, vw_n * 0.94, W * 0.36))
        parts.append(clip_box(_poly_path([(x0 + 0.06 * vw_n, y1), (x0 + dn_h, y1), (x1 - 0.06 * vw_n, y0), (x1 - dn_h, y0)]), x0, y0, x1, y1))

    elif ch == "O":
        oy0, oy1 = y0 - ovs_r, y1 + ovs_r
        oH = oy1 - oy0
        rx, ry = min(W * 0.47, oH * 0.46), min(oH * 0.45, W * 0.48)
        parts.append(super_ring(x0, oy0, x1, oy1, vw, hw, rx, rx, ry, ry, exp=2.36))

    elif ch == "P":
        parts.append(hei_vstem(x0, y0, x0 + vw, y1, flare=0.0, top_bevel_deg=0.0))
        py0 = y0 + 0.39 * H
        bh_p = y1 - py0
        parts.append(super_ring(x0, py0, x1, y1, vw, hw, 0.0, min(W * 0.55, bh_p * 0.49), bh_p * 0.49, bh_p * 0.49, exp=2.30, vw_right=vw * 0.98))

    elif ch == "Q":
        parts.append(draw_letter("O", (x0, y0, x1, y1), weight_boost=weight_boost))
        # Clean Swiss architectural straight Q-tail with crisp perpendicular flat ends & ZERO x1 clipping!
        tw = min(vw * 0.86, hw * 0.94, W * 0.28)
        p0 = (MX + 0.04 * W, y0 + 0.24 * H)
        y_end = y0 - 0.065 * H
        # Keep entire diagonal bar strictly inside x1 so right boundary never slices the tail!
        x_end = min(x1 - 0.56 * tw, MX + 0.44 * W)
        p1 = (max(p0[0] + 0.14 * W, x_end), y_end)
        parts.append(diag_strip(p0, p1, tw, ext=0.0))

    elif ch == "R":
        parts.append(hei_vstem(x0, y0, x0 + vw, y1, flare=0.0, top_bevel_deg=0.0))
        py0 = y0 + 0.43 * H
        bh_r = y1 - py0
        parts.append(super_ring(x0, py0, x1 - 0.025 * W, y1, vw, hw, 0.0, min(W * 0.54, bh_r * 0.49), bh_r * 0.49, bh_r * 0.49, exp=2.30, vw_right=vw * 0.96))
        # Clean curved R leg staying strictly within [x0, x1] (ZERO right-edge flat slicing!)
        leg_x0 = x0 + 0.55 * W
        leg_x1 = x1 - 0.50 * vw
        leg_top = py0 + 0.52 * hw
        pts_r = sample_cubic(
            (leg_x0, leg_top),
            (min(leg_x1, leg_x0 + 0.26 * W), leg_top - 0.03 * H),
            (leg_x1, y0 + 0.28 * H),
            (leg_x1, y0),
            16,
        )
        n_r = len(pts_r)
        scales_r = [0.90 + 0.10 * min(1.0, i / (0.35 * n_r)) for i in range(n_r)]
        parts.append(clip_box(smooth_ribbon(pts_r, hw * 0.96, vw * 0.96, width_scales=scales_r, cap_start="flat", cap_end="horizontal"), x0, y0, x1 + 40.0, py0 + hw))

    elif ch == "S":
        # Rock-solid upright Neo-Grotesque S (ZERO tilt, ZERO horizontal side clipping!)
        sy0, sy1 = y0 - ovs_r, y1 + ovs_r
        pts, scales = draw_upright_S_backbone(x0, sy0, x1, sy1, vw, hw)
        s_path = smooth_ribbon(pts, hw * 0.98, vw * 0.98, width_scales=scales, cap_start="horizontal", cap_end="horizontal")
        parts.append(clip_box(s_path, x0 - 40.0, sy0, x1 + 40.0, sy1))

    elif ch == "T":
        parts.append(hei_hbar(x0, y1 - hw, x1, y1, flare=0.024, right_cut_deg=18.0))
        parts.append(hei_vstem(MX - 0.51 * vw, y0, MX + 0.51 * vw, y1, flare=0.030, top_bevel_deg=0.0))

    elif ch == "U":
        uy0 = y0 - ovs_r
        uH = y1 - uy0
        rx, ry = min(W * 0.48, uH * 0.44), min(uH * 0.42, W * 0.48)
        outer = super_rect_4c(x0, uy0, x1, y1, 0.0, 0.0, (rx, ry), (rx, ry), exp=2.36)
        ix0, iy0, ix1 = x0 + vw, uy0 + hw, x1 - vw
        if ix1 > ix0 + 1.0:
            inner = super_rect_4c(ix0, iy0, ix1, y1 + 30.0, 0.0, 0.0, (max(0.0, rx - vw * 0.86), max(0.0, ry - hw * 0.86)), (max(0.0, rx - vw * 0.86), max(0.0, ry - hw * 0.86)), exp=2.24)
            u_p = diff_path(outer, inner)
        else:
            u_p = outer
        b_s = min(1.0, max(0.0, (vw - 13.0) / 14.0))
        dy_u = vw * math.tan(math.radians(14.0)) * b_s
        if dy_u > 0.65:
            u_p = diff_path(u_p, _poly_path([(x0 - 2, y1 + 4), (x0 + vw + 2, y1 + 4), (x0 + vw + 2, y1 - dy_u), (x0 - 2, y1)]))
            u_p = diff_path(u_p, _poly_path([(x1 - vw - 2, y1 + 4), (x1 + 2, y1 + 4), (x1 + 2, y1 - dy_u), (x1 - vw - 2, y1)]))
        parts.append(u_p)

    elif ch == "V":
        y_bot = y0 - ovs_p
        H_v = y1 - y_bot
        apex_w = min(vw * 1.12, W * 0.24)
        dx_leg = (MX - 0.5 * apex_w) - x0
        leg_h_top = max(apex_w * 0.56, horiz_slice_w(dx_leg, H_v, vw * 0.95, W * 0.35))
        leg_h_bot = max(apex_w * 0.56, leg_h_top * 0.92)
        vl = _poly_path([(x0, y1), (x0 + leg_h_top, y1), (MX - 0.5 * apex_w + leg_h_bot, y_bot), (MX - 0.5 * apex_w, y_bot)])
        vr = _poly_path([(x1 - leg_h_top, y1), (x1, y1), (MX + 0.5 * apex_w, y_bot), (MX + 0.5 * apex_w - leg_h_bot, y_bot)])
        vl = clip_left_of(vl, (x1, y1), (MX + 0.5 * apex_w, y_bot), y_bot - 20, y1 + 20, x0 - 80)
        vr = clip_right_of(vr, (x0, y1), (MX - 0.5 * apex_w, y_bot), y_bot - 20, y1 + 20, x1 + 80)
        parts.append(clip_box(vl, x0, y_bot, x1, y1))
        parts.append(clip_box(vr, x0, y_bot, x1, y1))

    elif ch == "W":
        y_bot = y0 - ovs_p
        H_w = y1 - y_bot
        apex_w = min(vw * 0.94, W * 0.16)
        xa, xb = x0 + 0.26 * W, x0 + 0.74 * W
        ym = y_bot + 0.80 * H_w
        wh_out = max(apex_w * 0.56, horiz_slice_w((xa - 0.5 * apex_w) - x0, H_w, vw * 0.88, W * 0.24))
        wh_in = max(apex_w * 0.56, horiz_slice_w((MX - 0.5 * apex_w) - (xa - 0.5 * apex_w), ym - y_bot, vw * 0.83, W * 0.22))
        wh_out_v = max(apex_w * 0.56, wh_out * 0.92)
        wh_in_v = max(apex_w * 0.56, wh_in * 0.92)
        s1 = _poly_path([(x0, y1), (x0 + wh_out, y1), (xa - 0.5 * apex_w + wh_out_v, y_bot), (xa - 0.5 * apex_w, y_bot)])
        s2 = _poly_path([(MX - 0.5 * apex_w, ym), (MX - 0.5 * apex_w + wh_in_v, ym), (xa + 0.5 * apex_w, y_bot), (xa + 0.5 * apex_w - wh_in_v, y_bot)])
        s3 = _poly_path([(MX + 0.5 * apex_w - wh_in_v, ym), (MX + 0.5 * apex_w, ym), (xb - 0.5 * apex_w + wh_in_v, y_bot), (xb - 0.5 * apex_w, y_bot)])
        s4 = _poly_path([(x1 - wh_out, y1), (x1, y1), (xb + 0.5 * apex_w, y_bot), (xb + 0.5 * apex_w - wh_out_v, y_bot)])
        s1 = clip_left_of(s1, (MX + 0.5 * apex_w, ym), (xa + 0.5 * apex_w, y_bot), y_bot - 20, y1 + 20, x0 - 80)
        s2 = clip_right_of(s2, (x0, y1), (xa - 0.5 * apex_w, y_bot), y_bot - 20, y1 + 20, x1 + 80)
        s2 = clip_left_of(s2, (MX + 0.5 * apex_w, ym), (xb + 0.5 * apex_w, y_bot), y_bot - 20, y1 + 20, x0 - 80)
        s3 = clip_left_of(s3, (x1, y1), (xb + 0.5 * apex_w, y_bot), y_bot - 20, y1 + 20, x0 - 80)
        s3 = clip_right_of(s3, (MX - 0.5 * apex_w, ym), (xa - 0.5 * apex_w, y_bot), y_bot - 20, y1 + 20, x1 + 80)
        s4 = clip_right_of(s4, (MX - 0.5 * apex_w, ym), (xb - 0.5 * apex_w, y_bot), y_bot - 20, y1 + 20, x1 + 80)
        for s in (s1, s2, s3, s4):
            parts.append(clip_box(s, x0, y_bot, x1, y1))

    elif ch == "X":
        xh = horiz_slice_w(W * 0.76, H, vw * 0.93, W * 0.35)
        parts.append(clip_box(_poly_path([(x0, y1), (x0 + xh, y1), (x1, y0), (x1 - xh, y0)]), x0, y0, x1, y1))
        parts.append(clip_box(_poly_path([(x1 - xh, y1), (x1, y1), (x0 + xh, y0), (x0, y0)]), x0, y0, x1, y1))

    elif ch == "Y":
        # 100% spike-free Metric Y fork across ALL aspect ratios!
        jy = y0 + (join_frac if join_frac is not None else 0.42) * H
        stem_w = vw
        yh = max(stem_w * 0.56, horiz_slice_w((MX - 0.5 * stem_w) - x0, y1 - jy, vw * 0.94, W * 0.35))
        al = _poly_path([(x0, y1), (x0 + yh, y1), (MX - 0.5 * stem_w + yh * 0.94, jy), (MX - 0.5 * stem_w, jy)])
        ar = _poly_path([(x1 - yh, y1), (x1, y1), (MX + 0.5 * stem_w, jy), (MX + 0.5 * stem_w - yh * 0.94, jy)])
        al = clip_left_of(al, (x1, y1), (MX + 0.5 * stem_w, jy), jy - 20, y1 + 20, x0 - 80)
        ar = clip_right_of(ar, (x0, y1), (MX - 0.5 * stem_w, jy), jy - 20, y1 + 20, x1 + 80)
        parts.append(clip_box(al, x0, jy, x1, y1))
        parts.append(clip_box(ar, x0, jy, x1, y1))
        parts.append(hei_vstem(MX - 0.5 * stem_w, y0, MX + 0.5 * stem_w, jy + 0.08 * H, flare=0.026, top_bevel_deg=0.0))

    elif ch == "Z":
        # Exact analytical flush top-right & bottom-left corners + crisp 18° bevel!
        zh = horiz_slice_w(W * 0.80, H, vw * 0.93, W * 0.35)
        diag = _poly_path([(x1 - zh, y1), (x1, y1), (x0 + zh, y0), (x0, y0)])
        x_top_br = x1 - (x1 - (x0 + zh)) * (hw / max(1.0, H))
        x_bot_tl = x0 + ((x1 - zh) - x0) * (hw / max(1.0, H))
        b_s = min(1.0, max(0.0, (hw - 12.0) / 14.0))
        dx18 = hw * math.tan(math.radians(18.0)) * b_s
        top_bar = _poly_path([(x0 + dx18, y1), (x1, y1), (x_top_br, y1 - hw), (x0, y1 - hw)])
        bot_bar = _poly_path([(x_bot_tl, y0 + hw), (x1, y0 + hw), (x1 - dx18, y0), (x0, y0)])
        parts.extend([top_bar, bot_bar, clip_box(diag, x0, y0, x1, y1)])

    return union_paths(parts)


# ---------------------------------------------------------------------------
# TSquare Edge Enclosures (C, F, G, L, H, M, O)
# ---------------------------------------------------------------------------

def draw_enclosure(ch: str, frame: tuple[float, float, float, float] = (80, -52, 920, 788), weight_boost: float = 1.0, bar_frac: float | None = None) -> skia.Path:
    ch = ch.upper()
    x0, y0, x1, y1 = frame
    hw, vw = calc_hei_weights(x0, y0, x1, y1, role="enclosure")
    hw_cap = 102.0 if weight_boost > 1.38 else 84.0
    vw_cap = 112.0 if weight_boost > 1.38 else 94.0
    hw = min(hw * weight_boost, hw_cap)
    vw = min(vw * weight_boost, vw_cap)
    W, H = x1 - x0, y1 - y0
    MX = 0.5 * (x0 + x1)
    dx18 = hw * math.tan(math.radians(18.0))
    dy14 = vw * math.tan(math.radians(14.0))
    parts: list[skia.Path] = []

    if ch == "C":
        rx, ry = min(W * 0.24, H * 0.26), min(H * 0.25, W * 0.26)
        ring = super_ring(x0, y0, x1, y1, vw, hw, rx, 0.0, ry, ry, exp=2.42)
        ring = diff_path(ring, rect_path(x1 - vw - 4.0, y0 + hw, x1 + 20.0, y1 - hw))
        trim_t = _poly_path([(x1 - dx18, y1 - hw - 2), (x1 + 5, y1 - hw - 2), (x1 + 5, y1 + 2), (x1, y1 + 2)])
        trim_b = _poly_path([(x1 - dx18, y0 - 2), (x1 + 5, y0 - 2), (x1 + 5, y0 + hw + 2), (x1, y0 + hw + 2)])
        parts.append(diff_path(diff_path(ring, trim_t), trim_b))

    elif ch == "F":
        parts.append(hei_hbar(x0, y1 - hw, x1, y1, flare=0.022, right_cut_deg=18.0))
        parts.append(hei_vstem(x0, y0, x0 + vw, y1, flare=0.024, top_bevel_deg=0.0))
        ty = y0 + 0.50 * H
        parts.append(hei_hbar(x0 + 0.20 * vw, ty - 0.45 * hw, x0 + vw + 0.095 * W, ty + 0.45 * hw, flare=0.0, right_cut_deg=18.0))

    elif ch == "G":
        rx, ry = min(W * 0.24, H * 0.26), min(H * 0.25, W * 0.26)
        ring = super_ring(x0, y0, x1, y1, vw, hw, rx, 0.0, ry, ry, exp=2.42)
        gy = y0 + 0.38 * H
        ring = diff_path(ring, rect_path(x1 - vw - 4.0, gy, x1 + 20.0, y1 - hw))
        trim_t = _poly_path([(x1 - dx18, y1 - hw - 2), (x1 + 5, y1 - hw - 2), (x1 + 5, y1 + 2), (x1, y1 + 2)])
        parts.append(diff_path(ring, trim_t))
        parts.append(rect_path(x1 - vw - 0.105 * W, gy - hw * 0.94, x1, gy))

    elif ch == "L":
        r_out = vw * 0.22
        outer = super_rect_4c(x0, y0, x1, y1, 0.0, 0.0, 0.0, r_out, exp=2.30)
        p = diff_path(outer, rect_path(x0 + vw, y0 + hw, x1 + 20.0, y1 + 20.0))
        trim_r = _poly_path([(x1 - dx18, y0 - 2), (x1 + 5, y0 - 2), (x1 + 5, y0 + hw + 2), (x1, y0 + hw + 2)])
        trim_t = _poly_path([(x0 - 2, y1 + 5), (x0 + vw + 2, y1 + 5), (x0 + vw + 2, y1 - dy14), (x0 - 2, y1)])
        parts.append(diff_path(diff_path(p, trim_r), trim_t))

    elif ch == "H":
        beam_y = y0 + (bar_frac if bar_frac is not None else 0.76) * H
        parts.append(hei_vstem(x0, y0, x0 + vw, y1, flare=0.022, top_bevel_deg=14.0))
        parts.append(hei_vstem(x1 - vw, y0, x1, y1, flare=0.022, top_bevel_deg=14.0))
        parts.append(rect_path(x0 + 0.1 * vw, beam_y - 0.49 * hw, x1 - 0.1 * vw, beam_y + 0.49 * hw))

    elif ch == "M":
        vy = y0 + 0.71 * H
        vw_m = vw * 0.96
        parts.append(hei_vstem(x0, y0, x0 + vw_m, y1, flare=0.022, top_bevel_deg=0.0))
        parts.append(hei_vstem(x1 - vw_m, y0, x1, y1, flare=0.022, top_bevel_deg=0.0))
        apex_w = min(vw * 1.12, W * 0.16)
        dm_h = min(W * 0.20, max(vw * 1.04, horiz_slice_w((MX - 0.5 * apex_w) - x0, y1 - vy, hw * 0.95, W * 0.22)))
        dl_e = _poly_path([(x0 + 0.08 * vw, y1), (x0 + dm_h, y1), (MX - 0.5 * apex_w + dm_h * 0.72, vy), (MX - 0.5 * apex_w, vy)])
        dr_e = _poly_path([(x1 - dm_h, y1), (x1 - 0.08 * vw, y1), (MX + 0.5 * apex_w, vy), (MX + 0.5 * apex_w - dm_h * 0.72, vy)])
        dl_e = clip_left_of(dl_e, (x1 - 0.08 * vw, y1), (MX + 0.5 * apex_w, vy), vy - 20, y1 + 20, x0 - 80)
        dr_e = clip_right_of(dr_e, (x0 + 0.08 * vw, y1), (MX - 0.5 * apex_w, vy), vy - 20, y1 + 20, x1 + 80)
        parts.append(clip_box(dl_e, x0, vy, x1, y1))
        parts.append(clip_box(dr_e, x0, vy, x1, y1))

    elif ch == "O":
        rx, ry = min(W * 0.24, H * 0.25), min(H * 0.24, W * 0.25)
        parts.append(super_ring(x0, y0, x1, y1, vw, hw, rx, rx, ry, ry, exp=2.48))

    elif ch == "P":
        # Architectural 尸 / 户 half-enclosure: taut 32%-height upper stadium bowl (anti-clog counter) + clean vertical stem!
        py0 = y0 + 0.68 * H
        bh_p = y1 - py0
        hw_p = min(hw * 0.94, bh_p * 0.275)
        parts.append(hei_vstem(x0, y0, x0 + vw, y1, flare=0.024, top_bevel_deg=0.0))
        parts.append(super_ring(
            x0, py0, x1, y1, vw, hw_p,
            0.0, min(W * 0.38, bh_p * 0.49), bh_p * 0.49, bh_p * 0.49,
            exp=2.34, vw_right=vw * 0.96,
        ))

    elif ch == "U":
        # Full-height 凵 architectural cradle with smooth concentric bottom curves & signature 14° top chisel bevels!
        rx, ry = min(W * 0.25, H * 0.26), min(H * 0.26, W * 0.26)
        outer = super_rect_4c(x0, y0, x1, y1, 0.0, 0.0, (rx, ry), (rx, ry), exp=2.46)
        ix0, iy0, ix1 = x0 + vw, y0 + hw, x1 - vw
        irx, iry = max(0.0, rx - vw * 0.88), max(0.0, ry - hw * 0.88)
        inner = super_rect_4c(ix0, iy0, ix1, y1 + 36.0, 0.0, 0.0, (irx, iry), (irx, iry), exp=2.34)
        cup = diff_path(outer, inner)
        trim_tl = _poly_path([(x0 - 2, y1 + 5), (x0 + vw + 2, y1 + 5), (x0 + vw + 2, y1 - dy14), (x0 - 2, y1)])
        trim_tr = _poly_path([(x1 - vw - 2, y1 + 5), (x1 + 2, y1 + 5), (x1 + 2, y1 - dy14), (x1 - vw - 2, y1)])
        parts.append(diff_path(diff_path(cup, trim_tl), trim_tr))

    return union_paths(parts)


# ---------------------------------------------------------------------------
# 800%-Clean Digits 0-9 (Consistent 12° Jade-Bevel, ZERO Spikes, ZERO Noses!)
# ---------------------------------------------------------------------------

def draw_digit(ch: str, box: tuple[float, float, float, float] = (52, -10, 528, 742), weight_boost: float = 1.0) -> skia.Path:
    x0, y0, x1, y1 = box
    hw, vw = calc_hei_weights(x0, y0, x1, y1)
    hw *= weight_boost
    vw *= weight_boost
    W, H = x1 - x0, y1 - y0
    MX, MY = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    ovs = min(9.0, H * 0.011, W * 0.030)
    parts: list[skia.Path] = []

    if ch == "0":
        oy0, oy1 = y0 - ovs, y1 + ovs
        oH = oy1 - oy0
        rx, ry = min(W * 0.47, oH * 0.46), min(oH * 0.45, W * 0.48)
        return super_ring(x0, oy0, x1, oy1, vw, hw, rx, rx, ry, ry, exp=2.36)

    elif ch == "1":
        sx = MX + 0.04 * W
        parts.append(hei_vstem(sx - 0.5 * vw, y0, sx + 0.5 * vw, y1, flare=0.026, top_bevel_deg=0.0))
        flag = diag_strip((sx, y1 - 0.35 * hw), (x0 + 0.08 * W, y1 - 0.22 * H), hw * 0.94, ext=vw * 0.6)
        parts.append(clip_box(flag, x0 + 0.04 * W, y1 - 0.26 * H, sx + 0.5 * vw, y1))
        parts.append(hei_hbar(x0 + 0.06 * W, y0, x1 - 0.04 * W, y0 + hw * 0.96, flare=0.018, right_cut_deg=18.0))

    elif ch == "2":
        # 100% FLUSH continuous outer-left curve-to-bar join + exact horizontal crown at y1 + ovs!
        L, R = x0 + 0.50 * vw, x1 - 0.50 * vw
        T = y1 + ovs - 0.50 * hw
        x_ent = L + 0.04 * W
        x_c = 0.5 * (x_ent + R) + 0.02 * W
        y_rf = T - 0.24 * H
        p_end = (x0 + 0.50 * vw, y0)
        p_ctrl = (x0 + 0.50 * vw + 0.24 * W, y0 + 0.28 * H)
        d_probe = sample_cubic((R, y_rf), (R, MY - 0.02 * H), p_ctrl, p_end, 18)
        tx2 = d_probe[-1][0] - d_probe[-2][0]
        ty2 = d_probe[-1][1] - d_probe[-2][1]
        L2 = max(1e-6, math.hypot(tx2, ty2))
        w2 = math.hypot(hw * (tx2 / L2), vw * 0.96 * (ty2 / L2))
        nx2, ny2 = -(ty2 / L2), (tx2 / L2)
        x_ol_bot = p_end[0] - nx2 * (0.5 * w2) - (tx2 / ty2) * (y0 - (p_end[1] - ny2 * (0.5 * w2)))
        shift_end = x0 - x_ol_bot
        p_end_adj = (p_end[0] + shift_end, y0)
        p_ctrl_adj = (p_ctrl[0] + shift_end * 0.65, p_ctrl[1])
        pts = (
            sample_cubic((x_ent, T - 0.20 * H), (x_ent, T - 0.03 * H), (x_ent + 0.42 * (x_c - x_ent), T), (x_c, T), 12)[:-1]
            + sample_cubic((x_c, T), (x_c + 0.58 * (R - x_c), T), (R, T - 0.04 * H), (R, y_rf), 12)[:-1]
            + sample_cubic((R, y_rf), (R, MY - 0.02 * H), p_ctrl_adj, p_end_adj, 18)
        )
        tx_f = pts[-1][0] - pts[-2][0]
        ty_f = pts[-1][1] - pts[-2][1]
        slope_dx_dy = abs(tx_f / min(-1e-3, ty_f))
        rib2 = smooth_ribbon(pts, hw, vw * 0.96, cap_start="horizontal", cap_end="horizontal")
        parts.append(clip_box(rib2, x0, y0, x1 + 40.0, y1 + ovs))
        x_bar_tl = x0 + slope_dx_dy * hw
        dx18 = hw * math.tan(math.radians(18.0))
        parts.append(_poly_path([(x_bar_tl, y0 + hw), (x1, y0 + hw), (x1 - dx18, y0), (x0, y0)]))

    elif ch == "3":
        # Exact horizontal upper & lower crowns hitting y1 + ovs and y0 - ovs to 0.0 UPM!
        L, R = x0 + 0.50 * vw, x1 - 0.50 * vw
        hw_u, hw_d = hw * 0.95, hw * 0.98
        T = y1 + ovs - 0.50 * hw_u
        B = y0 - ovs + 0.50 * hw_d
        mid_y = y0 + 0.53 * H
        Ru = R - 0.045 * W
        x_eu = L + 0.06 * W
        x_cu = 0.5 * (x_eu + Ru) + 0.02 * W
        x_ed = L + 0.03 * W
        x_cd = 0.5 * (x_ed + R) + 0.01 * W
        pts_u = (
            sample_cubic((x_eu, T - 0.16 * H), (x_eu, T - 0.025 * H), (x_eu + 0.42 * (x_cu - x_eu), T), (x_cu, T), 12)[:-1]
            + sample_cubic((x_cu, T), (x_cu + 0.58 * (Ru - x_cu), T), (Ru, T - 0.03 * H), (Ru, y0 + 0.75 * H), 12)[:-1]
            + sample_cubic((Ru, y0 + 0.75 * H), (Ru, mid_y), (MX + 0.08 * W, mid_y), (MX - 0.10 * W, mid_y), 12)
        )
        pts_d = (
            sample_cubic((MX - 0.10 * W, mid_y), (R, mid_y), (R, y0 + 0.30 * H), (R, y0 + 0.26 * H), 12)[:-1]
            + sample_cubic((R, y0 + 0.26 * H), (R, B + 0.035 * H), (x_cd + 0.58 * (R - x_cd), B), (x_cd, B), 12)[:-1]
            + sample_cubic((x_cd, B), (x_ed + 0.42 * (x_cd - x_ed), B), (x_ed, B + 0.025 * H), (x_ed, B + 0.16 * H), 12)
        )
        parts.append(clip_box(smooth_ribbon(pts_u, hw_u, vw * 0.94, cap_start="horizontal", cap_end="vertical"), x0 - 40.0, y0 - ovs - 1.0, x1 + 40.0, y1 + ovs + 1.0))
        parts.append(clip_box(smooth_ribbon(pts_d, hw_d, vw * 0.98, cap_start="vertical", cap_end="horizontal"), x0 - 40.0, y0 - ovs - 1.0, x1 + 40.0, y1 + ovs + 1.0))

    elif ch == "4":
        # 100% FLUSH continuous outer-left diagonal down to (x0, jy) + crisp 18° bevel on right end of crossbar!
        sx = x0 + 0.64 * W
        jy = y0 + 0.26 * H
        parts.append(hei_vstem(sx, y0, sx + vw, y1, flare=0.024, top_bevel_deg=0.0))
        d4_h = horiz_slice_w(sx - x0, y1 - jy, vw * 0.94, W * 0.34)
        diag = _poly_path([(sx, y1), (sx + d4_h * 0.92, y1), (x0 + d4_h, jy), (x0, jy)])
        parts.append(clip_box(diag, x0, jy, sx + vw, y1))
        x_bar_tl = x0 + (sx - x0) * (hw / max(1.0, y1 - jy))
        dx18 = hw * math.tan(math.radians(18.0))
        hbar = _poly_path([(x_bar_tl, jy + hw), (x1, jy + hw), (x1 - dx18, jy), (x0, jy)])
        parts.append(hbar)

    elif ch == "5":
        # 100% SPIKE-FREE 5 + crisp 18° bevel on top-right bar!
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
        parts.append(hei_hbar(x_st, y1 - hw, x1 - 0.04 * W, y1, flare=0.018, right_cut_deg=18.0))
        parts.append(rect_path(x_st, cut_y_top, x_st + vw * 0.96, y1))
        parts.append(bowl)

    elif ch == "6":
        # Broad stadium-cap superellipse spine (matches 0 & bowl across num_d3/standalone/num_q!)
        by0 = y0 - ovs
        by1 = y0 + 0.60 * H
        rx, ry = min(W * 0.47, (by1 - by0) * 0.47), (by1 - by0) * 0.46
        parts.append(super_ring(x0, by0, x1, by1, vw, hw, rx, rx, ry, ry, exp=2.36))
        L, R = x0 + 0.50 * vw, x1 - 0.50 * vw
        T = y1 + ovs - 0.50 * hw
        aH_sp = max(10.0, T - (by0 + ry))
        rx_sp = min(0.46 * (R - L), aH_sp * 0.50)
        ry_sp = min(aH_sp * 0.72, 0.48 * (R - L))
        cx_l, cx_r = L + rx_sp, R - rx_sp
        cy_sp = T - ry_sp
        th_end = math.radians(32.0 if (W / H) < 0.75 else 38.0)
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
        sp = clip_box(smooth_ribbon(pts, hw, vw, cap_start="flat", cap_end="vertical"), x0 - 40.0, by0, x1 + 40.0, y1 + ovs)
        parts.append(sp)

    elif ch == "7":
        # 100% FLUSH outer-right diagonal + crisp 18° entry bevel on top-left!
        x_foot = x0 + 0.16 * W
        d7_h = horiz_slice_w(x1 - x_foot, H, vw * 0.96, W * 0.36)
        diag = _poly_path([(x1 - d7_h, y1), (x1, y1), (x_foot + d7_h, y0), (x_foot, y0)])
        x_bar_br = x1 - (x1 - (x_foot + d7_h)) * (hw / max(1.0, H))
        dx18 = hw * math.tan(math.radians(18.0))
        hbar = _poly_path([(x0 + dx18, y1), (x1, y1), (x_bar_br, y1 - hw), (x0, y1 - hw)])
        parts.append(hbar)
        parts.append(clip_box(diag, x0, y0, x1, y1))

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
        # Exact symmetric twin of 6 — broad stadium-cap superellipse matching 0 & bowl!
        ty1 = y1 + ovs
        ty0 = y0 + 0.40 * H
        rx, ry = min(W * 0.47, (ty1 - ty0) * 0.47), (ty1 - ty0) * 0.46
        parts.append(super_ring(x0, ty0, x1, ty1, vw, hw, rx, rx, ry, ry, exp=2.36))
        L, R = x0 + 0.50 * vw, x1 - 0.50 * vw
        B = y0 - ovs + 0.50 * hw
        aH_sp = max(10.0, (ty1 - ry) - B)
        rx_sp = min(0.46 * (R - L), aH_sp * 0.50)
        ry_sp = min(aH_sp * 0.72, 0.48 * (R - L))
        cx_l, cx_r = L + rx_sp, R - rx_sp
        cy_sp = B + ry_sp
        th_end = math.radians(-148.0 if (W / H) < 0.75 else -142.0)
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
        sp = clip_box(smooth_ribbon(pts, hw, vw, cap_start="flat", cap_end="vertical"), x0 - 40.0, y0 - ovs, x1 + 40.0, ty1)
        parts.append(sp)

    return union_paths(parts)


# ---------------------------------------------------------------------------
# Unified Architectural Rectilinear Punctuation & Full ASCII Symbols
# ---------------------------------------------------------------------------

def hei_dot(cx: float, cy: float, size: float) -> skia.Path:
    """Crisp pure rectilinear architectural square dot (0° flat top & bottom, rock-solid baseline)."""
    return rect_path(cx - 0.5 * size, cy - 0.5 * size, cx + 0.5 * size, cy + 0.5 * size)


def hei_comma_wedge(cx: float, y_bot: float, head_sz: float, tail_drop: float, tail_shift: float, flip: bool = False) -> skia.Path:
    """Clean rectilinear architectural comma/apostrophe: crisp square head (0° flat top) + straight tapered tail."""
    x0 = cx - 0.5 * head_sz
    x1 = cx + 0.5 * head_sz
    y1 = y_bot + head_sz
    tip_w = max(20.0, head_sz * 0.34)
    tx_r = x1 - tail_shift
    tx_l = tx_r - tip_w
    ty = y_bot - tail_drop
    ix_join = x0 + head_sz * 0.42
    pts = [
        (x0, y1),
        (x1, y1),
        (x1, y_bot - head_sz * 0.04),
        (tx_r, ty),
        (tx_l, ty),
        (ix_join, y_bot),
        (x0, y_bot),
    ]
    p = _poly_path(pts)
    if flip:
        m = skia.Matrix()
        my = 0.5 * (y1 + ty)
        m.setAll(-1.0, 0.0, 2.0 * cx, 0.0, -1.0, 2.0 * my, 0.0, 0.0, 1.0)
        p.transform(m)
    return p


def draw_punctuation(ch: str, weight_boost: float = 1.0, cjk_mode: bool = True) -> tuple[skia.Path, int]:
    wb = weight_boost
    parts: list[skia.Path] = []
    ds = 76.0 * math.sqrt(wb)
    y_base = -38.0

    if ch == ".":
        if cjk_mode:
            s = 82.0 * math.sqrt(wb)
            return hei_dot(150.0, y_base + 0.5 * s, s), 300
        s = 76.0 * math.sqrt(wb)
        return hei_dot(132.0, y_base + 0.5 * s, s), 264
    elif ch == ",":
        s = 80.0 * math.sqrt(wb)
        return hei_comma_wedge(175.0, y_base + 2.0, s, tail_drop=84.0, tail_shift=64.0), 330
    elif ch == "!":
        # Pure uniform-width architectural Metric exclamation stem (matches letter stroke weight, ZERO taper!)
        cx = 205.0
        half_w = 24.5 * wb
        stem = rect_path(cx - half_w, 178.0, cx + half_w, 772.0)
        parts.append(stem)
        parts.append(hei_dot(cx, y_base + 0.5 * ds, ds))
        return union_paths(parts), 410
    elif ch == "?":
        # Sleek architectural superelliptical Question Mark (exp=2.40) calibrated to Metric letter stroke weight!
        hw_q = 44.0 * wb
        vw_q = 49.0 * wb
        x_l, x_r = 96.0, 424.0
        y_top = 776.0
        cx_st = 248.0
        L = x_l + 0.5 * vw_q
        R = x_r - 0.5 * vw_q
        T = y_top - 0.5 * hw_q
        rx_u = 0.5 * (R - L)
        ry_u = 162.0
        cy_u = T - ry_u
        arch_left = _super_arc(L + rx_u, cy_u, rx_u, ry_u, math.pi * 1.00, math.pi * 0.5, 2.40, 14)[:-1]
        arch_right = _super_arc(R - rx_u, cy_u, rx_u, ry_u, math.pi * 0.5, 0.0, 2.40, 14)[:-1]
        turn_s = sample_cubic((R, cy_u), (R, 466.0), (cx_st, 470.0), (cx_st, 318.0), 18)
        pts_q = [(L, cy_u - 10.0)] + arch_left + arch_right + turn_s + [(cx_st, 178.0)]
        parts.append(smooth_ribbon(pts_q, hw_q, vw_q, cap_start="horizontal", cap_end="horizontal"))
        parts.append(hei_dot(cx_st, y_base + 0.5 * ds, ds))
        return union_paths(parts), 500
    elif ch == "-":
        return hei_hbar(55, 362 - 22 * wb, 305, 362 + 22 * wb, flare=0.0, right_cut_deg=18.0), 360
    elif ch == "\u2013":
        return hei_hbar(75, 362 - 22 * wb, 605, 362 + 22 * wb, flare=0.0, right_cut_deg=18.0), 680
    elif ch == "\u2014":
        return hei_hbar(55, 362 - 22 * wb, 945, 362 + 22 * wb, flare=0.0, right_cut_deg=18.0), 1000
    elif ch == "\u2026":
        s = 76.0 * math.sqrt(wb)
        for cx in (135.0, 395.0, 655.0):
            parts.append(hei_dot(cx, y_base + 0.5 * s, s))
        return union_paths(parts), 790
    elif ch == "\u00b7":
        s = 78.0 * math.sqrt(wb)
        return hei_dot(210.0, 368.0, s), 420
    elif ch == "\u2022":
        s = 132.0 * math.sqrt(wb)
        return hei_dot(250.0, 368.0, s), 500
    elif ch == ":":
        cx = 175.0
        s = 78.0 * math.sqrt(wb)
        return union_paths([hei_dot(cx, 468.0, s), hei_dot(cx, y_base + 0.5 * s, s)]), 350
    elif ch == ";":
        cx = 175.0
        s = 78.0 * math.sqrt(wb)
        return union_paths([hei_dot(cx, 468.0, s), hei_comma_wedge(cx, y_base + 2.0, s, tail_drop=84.0, tail_shift=62.0)]), 350
    elif ch in ("'", "\u2019"):
        s = 68.0 * math.sqrt(wb)
        return hei_comma_wedge(102.0, 696.0, s, tail_drop=108.0, tail_shift=46.0), 185
    elif ch == "`":
        sh = horiz_slice_w(100, 165, 40 * wb, 70.0)
        return _poly_path([(105, 758), (105 + sh, 758), (215, 593), (215 - sh, 593)]), 310
    elif ch == "\u2018":
        s = 68.0 * math.sqrt(wb)
        return hei_comma_wedge(108.0, 696.0, s, tail_drop=108.0, tail_shift=46.0, flip=True), 215
    elif ch == '"':
        half_w = 21.0 * wb
        for cx in (140.0, 272.0):
            parts.append(rect_path(cx - half_w, 530.0, cx + half_w, 772.0))
        return union_paths(parts), 412
    elif ch == "\u201c":
        if cjk_mode:
            w = 46 * wb; h = 44 * wb
            outer = super_rect_4c(175, 430, 455, 785, 12.0, 0.0, 0.0, 0.0, exp=2.3)
            p = diff_path(outer, rect_path(175 + w, 420, 465, 785 - h))
            dx18 = h * math.tan(math.radians(18.0))
            return diff_path(p, _poly_path([(455 - dx18, 785 - h - 2), (465, 785 - h - 2), (465, 790), (455, 790)])), 475
        p1, _ = draw_punctuation("\u2018", wb, cjk_mode=False)
        p2 = skia.Path(p1); p2.offset(135, 0)
        return union_paths([p1, p2]), 400
    elif ch == "\u201d":
        if cjk_mode:
            w = 46 * wb; h = 44 * wb
            outer = super_rect_4c(20, -48, 300, 305, 0.0, 0.0, 12.0, 0.0, exp=2.3)
            p = diff_path(outer, rect_path(10, -48 + h, 300 - w, 315))
            dy14 = w * math.tan(math.radians(14.0))
            return diff_path(p, _poly_path([(300 - w - 2, 310), (305, 310), (305, 305 - dy14), (300 - w - 2, 305)])), 450
        p1, _ = draw_punctuation("\u2019", wb, cjk_mode=False)
        p2 = skia.Path(p1); p2.offset(135, 0)
        return union_paths([p1, p2]), 380
    elif ch == "(":
        pts = sample_cubic((312, 775), (144, 582), (144, 128), (312, -68), 24)
        n = len(pts)
        scales = [0.74 + 0.28 * math.sin(math.pi * i / (n - 1)) for i in range(n)]
        return smooth_ribbon(pts, 46 * wb, 52 * wb, width_scales=scales, cap_start="flat", cap_end="flat"), 400
    elif ch == ")":
        p, adv = draw_punctuation("(", wb, cjk_mode=cjk_mode)
        m = skia.Matrix()
        m.setAll(-1.0, 0.0, adv, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0)
        p.transform(m)
        return p, adv
    elif ch == "[":
        w = 50 * wb; h = 46 * wb
        parts += [rect_path(145, -68, 145 + w, 775), hei_hbar(145, 775 - h, 345, 775, flare=0.0, right_cut_deg=18.0), hei_hbar(145, -68, 345, -68 + h, flare=0.0, right_cut_deg=18.0)]
        return union_paths(parts), 420
    elif ch == "]":
        w = 50 * wb; h = 46 * wb
        parts += [rect_path(275 - w, -68, 275, 775), hei_hbar(75, 775 - h, 275, 775, flare=0.0, left_cut_deg=18.0), hei_hbar(75, -68, 275, -68 + h, flare=0.0, left_cut_deg=18.0)]
        return union_paths(parts), 420
    elif ch == "{":
        # Crisp single-cusp curly brace (ZERO flat middle step!)
        hw_b, vw_b = 42 * wb, 48 * wb
        pts1 = sample_cubic((340, 775), (195, 775), (218, 560), (218, 465), 14)[:-1] + sample_cubic((218, 465), (218, 385), (175, 362), (105, 355), 10)
        pts2 = sample_cubic((105, 355), (175, 348), (218, 325), (218, 245), 10)[:-1] + sample_cubic((218, 245), (218, 150), (195, -68), (340, -68), 14)
        p1 = smooth_ribbon(pts1, hw_b, vw_b, cap_start="vertical", cap_end="flat")
        p2 = smooth_ribbon(pts2, hw_b, vw_b, cap_start="flat", cap_end="vertical")
        tip = _poly_path([(100, 355), (155, 378), (155, 332)])
        return union_paths([p1, p2, tip]), 420
    elif ch == "}":
        hw_b, vw_b = 42 * wb, 48 * wb
        pts1 = sample_cubic((80, 775), (225, 775), (202, 560), (202, 465), 14)[:-1] + sample_cubic((202, 465), (202, 385), (245, 362), (315, 355), 10)
        pts2 = sample_cubic((315, 355), (245, 348), (202, 325), (202, 245), 10)[:-1] + sample_cubic((202, 245), (202, 150), (225, -68), (80, -68), 14)
        p1 = smooth_ribbon(pts1, hw_b, vw_b, cap_start="vertical", cap_end="flat")
        p2 = smooth_ribbon(pts2, hw_b, vw_b, cap_start="flat", cap_end="vertical")
        tip = _poly_path([(320, 355), (265, 378), (265, 332)])
        return union_paths([p1, p2, tip]), 420
    elif ch == "/":
        sh = horiz_slice_w(360, 855, 54 * wb, 98.0)
        return _poly_path([(455 - sh, 785), (455, 785), (95 + sh, -70), (95, -70)]), 540
    elif ch == "\\":
        sh = horiz_slice_w(360, 855, 54 * wb, 98.0)
        return _poly_path([(95, 785), (95 + sh, 785), (455, -70), (455 - sh, -70)]), 540
    elif ch == "|":
        return hei_vstem(210 - 27 * wb, -80, 210 + 27 * wb, 795, flare=0.0, top_bevel_deg=14.0), 420
    elif ch == "_":
        return hei_hbar(40, -65 - 24 * wb, 600, -65 + 24 * wb, flare=0.0, right_cut_deg=18.0), 640
    elif ch == "+":
        parts += [hei_hbar(105, 362 - 26 * wb, 585, 362 + 26 * wb, flare=0.0, right_cut_deg=18.0), hei_vstem(345 - 29 * wb, 122, 345 + 29 * wb, 602, flare=0.0, top_bevel_deg=14.0)]
        return union_paths(parts), 690
    elif ch == "=":
        parts += [hei_hbar(105, 462 - 25 * wb, 585, 462 + 25 * wb, flare=0.0, right_cut_deg=18.0), hei_hbar(105, 262 - 25 * wb, 585, 262 + 25 * wb, flare=0.0, right_cut_deg=18.0)]
        return union_paths(parts), 690
    elif ch == "<":
        return miter_chevron((555, 605), (140, 362), (555, 118), 50 * wb), 690
    elif ch == ">":
        return miter_chevron((135, 605), (550, 362), (135, 118), 50 * wb), 690
    elif ch == "~":
        pts = sample_cubic((85, 348), (230, 488), (445, 228), (595, 378), 20)
        return smooth_ribbon(pts, 48 * wb, 50 * wb, cap_start="vertical", cap_end="vertical"), 680
    elif ch == "^":
        return miter_chevron((125, 495), (340, 765), (555, 495), 48 * wb), 680
    elif ch == "*":
        cx, cy, r = 290.0, 560.0, 164.0
        for k in range(3):
            ang = math.pi / 2 + k * math.pi / 3
            parts.append(diag_strip((cx + r * math.cos(ang), cy + r * math.sin(ang)), (cx - r * math.cos(ang), cy - r * math.sin(ang)), 42 * wb))
        return union_paths(parts), 580
    elif ch == "$":
        parts.append(draw_letter("S", (135, 38, 635, 702), weight_boost=wb))
        parts.append(hei_vstem(385 - 24 * wb, -68, 385 + 24 * wb, 795, flare=0.0, top_bevel_deg=14.0))
        return union_paths(parts), 770
    elif ch == "%":
        sh = horiz_slice_w(450, 820, 48 * wb, 86.0)
        parts.append(_poly_path([(650 - sh, 775), (650, 775), (200 + sh, -45), (200, -45)]))
        parts.append(draw_letter("O", (110, 455, 355, 765), weight_boost=wb * 0.88))
        parts.append(draw_letter("O", (495, -40, 740, 270), weight_boost=wb * 0.88))
        return union_paths(parts), 850
    elif ch == "&":
        return draw_single_stroke_ampersand(wb, 45.0, 51.0, is_hei=True), 820
    elif ch == "#":
        parts += [
            hei_vstem(255 - 26 * wb, -35, 255 + 26 * wb, 755, flare=0.0, top_bevel_deg=14.0),
            hei_vstem(525 - 26 * wb, -35, 525 + 26 * wb, 755, flare=0.0, top_bevel_deg=14.0),
            hei_hbar(100, 495 - 24 * wb, 680, 495 + 24 * wb, flare=0.0, right_cut_deg=18.0),
            hei_hbar(100, 225 - 24 * wb, 680, 225 + 24 * wb, flare=0.0, right_cut_deg=18.0),
        ]
        return union_paths(parts), 780
    elif ch == "@":
        w_adj = 1.0 + 0.78 * (wb - 1.0)
        hw_a, vw_a = 44.0 * w_adj, 49.0 * w_adj
        inner = (
            sample_cubic((598, 488), (552, 588), (342, 592), (288, 442), 16)[:-1]
            + sample_cubic((288, 442), (248, 330), (298, 192), (432, 192), 16)[:-1]
            + sample_cubic((432, 192), (538, 192), (582, 282), (598, 365), 12)
        )
        outer = (
            sample_cubic((604, 562), (598, 425), (582, 275), (602, 224), 14)[:-1]
            + sample_cubic((602, 224), (634, 162), (776, 194), (788, 385), 16)[:-1]
            + sample_cubic((788, 385), (804, 655), (642, 776), (455, 776), 18)[:-1]
            + sample_cubic((455, 776), (220, 776), (104, 610), (104, 372), 18)[:-1]
            + sample_cubic((104, 372), (104, 108), (272, -40), (498, -40), 18)[:-1]
            + sample_cubic((498, -40), (618, -40), (695, -8), (748, 28), 10)
        )
        return union_paths([
            smooth_ribbon(inner, hw_a, vw_a, cap_start="flat", cap_end="flat"),
            smooth_ribbon(outer, hw_a * 0.96, vw_a * 0.96, cap_start="horizontal", cap_end="vertical"),
        ]), 880
    return skia.Path(), 480


def draw_link_variant(style: str, weight_boost: float = 1.0) -> skia.Path:
    wb = weight_boost
    if style == "none":
        return skia.Path()
    elif style == "flick":
        pts = sample_cubic((-45, 12), (-8, 22), (22, 112), (52, 144), 14)
        n = len(pts)
        scales = [0.28 + 0.68 * math.sin(math.pi * i / (n - 1)) for i in range(n)]
        return smooth_ribbon(pts, 18 * wb, 20 * wb, width_scales=scales)
    elif style == "undertie":
        pts = sample_cubic((-150, -78), (-48, -118), (58, -118), (160, -78), 16)
        n = len(pts)
        scales = [0.22 + 0.84 * (math.sin(math.pi * i / (n - 1)) ** 0.85) for i in range(n)]
        return smooth_ribbon(pts, 19 * wb, 21 * wb, width_scales=scales)
    return skia.Path()
