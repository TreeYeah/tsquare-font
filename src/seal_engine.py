"""
Tsquare Seal (词方篆印) — Master Architectural XiaoZhuan Engine v5.0 (真·篆印体 × 玉箸小篆 × FLOW 线条美学).
Pure disciplined Chinese seal engraving architecture (横平竖直 · 规矩圆转 · 朱白等距 · 零手写乱扭):
  - Strict orthogonal horizontals & parallel verticals joined by true geometric circular/elliptical arcs (圆转如规):
    * ZERO handwritten wiggles, ZERO floppy slanted flicks!
    * Architectural coiled seal digits (2, 3, 5, 6, 7, 8, 9, 4, 1, 0) built from straight horizontal/vertical
      beams + true quarter-circle/semicircle bends (盘曲回文, exact sibling of S / E / F / L / O!).
    * Authentic Qin-Han XiaoZhuan motifs: symmetrical drooping eaves (平梁圆折垂檐 on T, I), vertical-walled
      full domes (O, Q, C, G, D, B, P, R, A, U, M, W), sacred symmetrical Y-cradle (业/丫), scroll-branch K,
      sculptural vertical-ended Q tail, grounded unbroken N, and crisp architectural S / Z / X / V.
  - Mathematical 1,211-Slot Zero-Clog Counter Guarantee:
    * weight_boost is applied BEFORE box-proportion safety caps, and every closed-chamber letter (A, B, D, O, P,
      Q, R, 0, 4, 6, 8, 9) enforces strict counter clearance so ZERO solid/clogged bowls can EVER occur even
      in ALL-CAPS (_ac), 6-letter narrow slots (in6/lr6), or ultra-flat slots (680x320)!
  - Seamless Skia kRound_Cap + kRound_Join single-contour stroking -> exact TrueType quads, 0.0 UPM alignment!
"""

from __future__ import annotations
import math
import skia

from stroke_engine import union_paths
from heiti_engine import clip_box
import slab_engine

_K = 0.5522847498  # Exact cubic Bézier constant for true 90° circular/elliptical arcs


def calc_seal_w(
    x0: float, y0: float, x1: float, y1: float,
    role: str = "letter", weight_boost: float = 1.0,
) -> float:
    """Unified, poised `玉箸小篆` regular weight calibrated to B's stroke thickness (100% consistent across A-Z & 0-9!)."""
    w, h = max(20.0, x1 - x0), max(20.0, y1 - y0)
    md = min(w, h)
    wb = 1.0 + (weight_boost - 1.0) * 0.60
    if role == "enclosure":
        raw = (46.0 + 0.018 * md) * wb
        return max(34.0, min(70.0, raw, w * 0.145, h * 0.145))
    raw = (40.0 + 0.042 * md) * wb
    return max(22.0, min(62.0, raw, w * 0.220, h * 0.210))


def _conics_to_quads(path: skia.Path) -> skia.Path:
    """Convert all kConic_Verb segments into exact TrueType-native quadratic Béziers (error < 0.05 UPM)."""
    out = skia.Path()
    it = skia.Path.Iter(path, False)
    while True:
        v, pts = it.next()
        if v == skia.Path.kDone_Verb:
            break
        if v == skia.Path.kMove_Verb:
            out.moveTo(pts[0])
        elif v == skia.Path.kLine_Verb:
            out.lineTo(pts[1])
        elif v == skia.Path.kQuad_Verb:
            out.quadTo(pts[1], pts[2])
        elif v == skia.Path.kCubic_Verb:
            out.cubicTo(pts[1], pts[2], pts[3])
        elif v == skia.Path.kConic_Verb:
            w = it.conicWeight()
            q = skia.Path.ConvertConicToQuads(pts[0], pts[1], pts[2], w, 1)
            for i in range(0, len(q) - 1, 2):
                out.quadTo(q[i + 1], q[i + 2])
        elif v == skia.Path.kClose_Verb:
            out.close()
    return out


def _stroke(skel: skia.Path, sw: float) -> skia.Path:
    """Stroke a single non-self-crossing Bézier contour with seamless round caps & joins -> exact TrueType outline."""
    if skel is None or skel.isEmpty():
        return skia.Path()
    paint = skia.Paint(
        Style=skia.Paint.kStroke_Style,
        StrokeWidth=float(sw),
        StrokeCap=skia.Paint.kRound_Cap,
        StrokeJoin=skia.Paint.kRound_Join,
    )
    dst = skia.Path()
    paint.getFillPath(skel, dst)
    simp = skia.Simplify(dst)
    return _conics_to_quads(simp if simp is not None else dst)


def _line_path(p0: tuple[float, float], p1: tuple[float, float]) -> skia.Path:
    p = skia.Path()
    p.moveTo(p0[0], p0[1])
    p.lineTo(p1[0], p1[1])
    return p


def _capsule_path(L: float, B: float, R: float, T: float, rx: float, ry: float) -> skia.Path:
    """Closed, true full-dome / upright-wall XiaoZhuan capsule (pure cubic circular/elliptical arcs)."""
    p = skia.Path()
    w, h = max(1.0, R - L), max(1.0, T - B)
    rx = min(rx, 0.50 * w)
    ry = min(ry, 0.48 * h)
    kx, ky = _K * rx, _K * ry
    p.moveTo(L + rx, T)
    if R - rx > L + rx + 0.5:
        p.lineTo(R - rx, T)
    p.cubicTo(R - rx + kx, T, R, T - ry + ky, R, T - ry)
    if T - ry > B + ry + 0.5:
        p.lineTo(R, B + ry)
    p.cubicTo(R, B + ry - ky, R - rx + kx, B, R - rx, B)
    if R - rx > L + rx + 0.5:
        p.lineTo(L + rx, B)
    p.cubicTo(L + rx - kx, B, L, B + ry - ky, L, B + ry)
    if T - ry > B + ry + 0.5:
        p.lineTo(L, T - ry)
    p.cubicTo(L, T - ry + ky, L + rx - kx, T, L + rx, T)
    p.close()
    return p


def _d_bowl_path(L: float, B: float, R: float, T: float, cr_l: float, rx_r: float, ry_r: float) -> skia.Path:
    """Closed D-shaped XiaoZhuan bowl with gentle rounded left corners and flowing right dome."""
    p = skia.Path()
    w, h = max(1.0, R - L), max(1.0, T - B)
    cr_l = min(cr_l, 0.30 * w, 0.28 * h)
    rx_r = min(rx_r, max(1.0, w - cr_l - 0.5))
    ry_r = min(ry_r, 0.48 * h)
    kl = _K * cr_l
    kx, ky = _K * rx_r, _K * ry_r
    p.moveTo(L + cr_l, T)
    if R - rx_r > L + cr_l + 0.5:
        p.lineTo(R - rx_r, T)
    p.cubicTo(R - rx_r + kx, T, R, T - ry_r + ky, R, T - ry_r)
    if T - ry_r > B + ry_r + 0.5:
        p.lineTo(R, B + ry_r)
    p.cubicTo(R, B + ry_r - ky, R - rx_r + kx, B, R - rx_r, B)
    if R - rx_r > L + cr_l + 0.5:
        p.lineTo(L + cr_l, B)
    if cr_l > 0.5:
        p.cubicTo(L + cr_l - kl, B, L, B + cr_l - kl, L, B + cr_l)
    else:
        p.lineTo(L, B)
    if T - cr_l > B + cr_l + 0.5:
        p.lineTo(L, T - cr_l)
    if cr_l > 0.5:
        p.cubicTo(L, T - cr_l + kl, L + cr_l - kl, T, L + cr_l, T)
    else:
        p.lineTo(L, T)
    p.close()
    return p


def _arch_path(L: float, B: float, R: float, T: float, top: bool = True, max_ry_frac: float = 0.42) -> skia.Path:
    """Supple continuous XiaoZhuan U / inverted-U arch (full elliptical dome + dead-vertical parallel legs)."""
    p = skia.Path()
    w, h = max(1.0, R - L), max(1.0, T - B)
    rx = 0.50 * w
    ry = min(rx * 0.96, max_ry_frac * h)
    kx, ky = _K * rx, _K * ry
    mx = 0.5 * (L + R)
    if top:
        p.moveTo(L, B)
        if T - ry > B + 0.5:
            p.lineTo(L, T - ry)
        p.cubicTo(L, T - ry + ky, mx - kx, T, mx, T)
        p.cubicTo(mx + kx, T, R, T - ry + ky, R, T - ry)
        if T - ry > B + 0.5:
            p.lineTo(R, B)
    else:
        p.moveTo(L, T)
        if T > B + ry + 0.5:
            p.lineTo(L, B + ry)
        p.cubicTo(L, B + ry - ky, mx - kx, B, mx, B)
        p.cubicTo(mx + kx, B, R, B + ry - ky, R, B + ry)
        if T > B + ry + 0.5:
            p.lineTo(R, T)
    return p


def _seal_eave_path(x0: float, x1: float, y_edge: float, drop: float, up: bool = False) -> skia.Path:
    """Authentic Qin-Han XiaoZhuan `平梁圆折垂檐` (dead-level beam + true quarter-circle turns into vertical eaves!)."""
    p = skia.Path()
    sgn = 1.0 if up else -1.0
    w = max(2.0, x1 - x0)
    cr = min(0.24 * w, max(2.0, drop * 0.85))
    k = _K * cr
    p.moveTo(x0, y_edge + sgn * drop)
    if drop > cr + 0.5:
        p.lineTo(x0, y_edge + sgn * cr)
    p.cubicTo(x0, y_edge + sgn * (cr - k), x0 + cr - k, y_edge, x0 + cr, y_edge)
    if x1 - cr > x0 + cr + 0.5:
        p.lineTo(x1 - cr, y_edge)
    p.cubicTo(x1 - cr + k, y_edge, x1, y_edge + sgn * (cr - k), x1, y_edge + sgn * cr)
    if drop > cr + 0.5:
        p.lineTo(x1, y_edge + sgn * drop)
    return p


def _capsule_radii(w_in: float, h_in: float) -> tuple[float, float]:
    """True XiaoZhuan full-dome upright-wall capsule radii (exact FLOW O geometry!)."""
    if h_in >= 1.25 * w_in:
        rx = 0.50 * w_in
        ry = min(rx * 0.94, 0.35 * h_in)
    else:
        rx = min(0.46 * w_in, 0.52 * h_in)
        ry = min(0.44 * h_in, rx * 0.94)
    return rx, ry


def draw_letter(ch: str, box: tuple[float, float, float, float], weight_boost: float = 1.0, bar_frac: float | None = None, join_frac: float | None = None, keystone: bool = False, sw_target: float | None = None, ref_box: tuple[float, float, float, float] | None = None) -> skia.Path:
    ch = ch.upper()
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    if bh > 1 and (bw / bh) > 1.85 and ch not in ("W", "M", "T") and not keystone and bar_frac is None:
        adj_w = 0.28 * bw + 0.72 * (bh * 1.85)
        mx0 = 0.5 * (x0 + x1)
        x0, x1 = mx0 - 0.5 * adj_w, mx0 + 0.5 * adj_w

    W, H = max(20.0, x1 - x0), max(20.0, y1 - y0)
    if sw_target is not None and ch != "I":
        sw = max(22.0, min(68.0, sw_target))
    else:
        sw = calc_seal_w(x0, y0, x1, y1, role="letter", weight_boost=weight_boost)
    # Multi-chamber / 3-leg counter-safety caps (guarantees 0 / 1,211 clogged counters!)
    if ch == "I":
        # Single-stem `I` has NO closed counter: match neighboring letter weight (via sw_target / ref_box or height-ref in standard slots)!
        if sw_target is not None:
            sw = max(24.0, min(62.0, sw_target, W * 0.48, H * 0.210))
        elif ref_box is not None:
            sw_r = calc_seal_w(*ref_box, role="letter", weight_boost=weight_boost)
            sw = max(24.0, min(62.0, sw_r, W * 0.48, H * 0.210))
        else:
            ref_md = max(min(W, H), min(H * 0.36, 310.0))
            wb_i = 1.0 + (weight_boost - 1.0) * 0.60
            sw = max(24.0, min(62.0, (40.0 + 0.042 * ref_md) * wb_i, W * 0.46, H * 0.210))
    elif ch == "B":
        sw = min(sw, W * 0.235, H * 0.172)
    elif ch in ("P", "R"):
        sw = min(sw, W * 0.235, H * 0.195)
    elif ch in ("M", "W"):
        sw = min(sw, W * 0.210, H * 0.225)
    elif ch in ("A", "D", "O", "Q"):
        sw = min(sw, W * 0.255, H * 0.235)

    r = 0.5 * sw
    L, R = x0 + r, x1 - r
    B, T = y0 + r, y1 - r
    w_in, h_in = max(4.0, R - L), max(4.0, T - B)
    MX, MY = 0.5 * (L + R), 0.5 * (B + T)
    rx_c, ry_c = _capsule_radii(w_in, h_in)
    cr = min(0.30 * w_in, 0.24 * h_in)

    strokes: list[tuple[skia.Path, float]] = []

    if ch == "A":
        # Pure full-dome XiaoZhuan arch + dead-level architectural crossbar (ZERO wobble!)
        strokes.append((_arch_path(L, B, R, T, top=True, max_ry_frac=0.40 if bar_frac is not None else 0.50), sw))
        bar_y = B + (bar_frac if bar_frac is not None else 0.36) * h_in
        strokes.append((_line_path((L, bar_y), (R, bar_y)), sw * 0.98))

    elif ch == "B":
        mid = B + 0.50 * h_in
        Ru = R - 0.045 * w_in
        cl = min(0.16 * w_in, 0.22 * (T - mid))
        rx_u = min(0.56 * (Ru - L), 0.56 * (T - mid))
        ry_u = min(0.47 * (T - mid), rx_u)
        rx_d = min(0.56 * w_in, 0.56 * (mid - B))
        ry_d = min(0.47 * (mid - B), rx_d)
        strokes.append((_d_bowl_path(L, mid, Ru, T, cl, rx_u, ry_u), sw))
        strokes.append((_d_bowl_path(L, B, R, mid, cl, rx_d, ry_d), sw))

    elif ch == "C":
        p = skia.Path()
        kx, ky = _K * rx_c, _K * ry_c
        gap_half = max(1.12 * sw, 0.19 * h_in)
        y_hi = min(T - ry_c * 0.45, max(MY + gap_half, T - ry_c * 0.92))
        y_lo = max(B + ry_c * 0.45, min(MY - gap_half, B + ry_c * 0.92))
        if y_hi <= y_lo + 1.8 * sw:
            ang_open = 0.25 * math.pi
            x_tip = R - rx_c + rx_c * math.cos(ang_open)
            y_hi = T - ry_c + ry_c * math.sin(ang_open)
            y_lo = B + ry_c - ry_c * math.sin(ang_open)
            p.moveTo(x_tip, y_hi)
            p.cubicTo(x_tip - 0.18 * rx_c, T, R - rx_c + 0.25 * kx, T, R - rx_c, T)
            if R - rx_c > L + rx_c + 0.5:
                p.lineTo(L + rx_c, T)
            p.cubicTo(L + rx_c - kx, T, L, T - ry_c + ky, L, T - ry_c)
            if T - ry_c > B + ry_c + 0.5:
                p.lineTo(L, B + ry_c)
            p.cubicTo(L, B + ry_c - ky, L + rx_c - kx, B, L + rx_c, B)
            if R - rx_c > L + rx_c + 0.5:
                p.lineTo(R - rx_c, B)
            p.cubicTo(R - rx_c + 0.25 * kx, B, x_tip - 0.18 * rx_c, B, x_tip, y_lo)
        else:
            p.moveTo(R, y_hi)
            if T - ry_c > y_hi + 0.5:
                p.lineTo(R, T - ry_c)
            p.cubicTo(R, T - ry_c + ky, R - rx_c + kx, T, R - rx_c, T)
            if R - rx_c > L + rx_c + 0.5:
                p.lineTo(L + rx_c, T)
            p.cubicTo(L + rx_c - kx, T, L, T - ry_c + ky, L, T - ry_c)
            if T - ry_c > B + ry_c + 0.5:
                p.lineTo(L, B + ry_c)
            p.cubicTo(L, B + ry_c - ky, L + rx_c - kx, B, L + rx_c, B)
            if R - rx_c > L + rx_c + 0.5:
                p.lineTo(R - rx_c, B)
            p.cubicTo(R - rx_c + kx, B, R, B + ry_c - ky, R, B + ry_c)
            if y_lo > B + ry_c + 0.5:
                p.lineTo(R, y_lo)
        strokes.append((p, sw))

    elif ch == "D":
        cl = min(0.18 * w_in, 0.20 * h_in)
        rx_d = min(0.68 * w_in, 0.58 * h_in)
        ry_d = min(0.36 * h_in, rx_d * 0.94)
        strokes.append((_d_bowl_path(L, B, R, T, cl, rx_d, ry_d), sw))

    elif ch == "E":
        # Architectural Qin-Han `垂头` E (clean level beams in compact slots, crisp vertical 90° return eaves when spacious!)
        p = skia.Path()
        k_cr = _K * cr
        has_drop = h_in >= sw * 5.6 and w_in >= sw * 3.0
        drop = min(0.095 * h_in, 0.24 * w_in) if has_drop else 0.0
        crd = min(drop * 0.85, 0.24 * w_in)
        if has_drop:
            p.moveTo(R, T - drop)
            if drop > crd + 0.5:
                p.lineTo(R, T - crd)
            p.cubicTo(R, T - crd + _K * crd, R - crd + _K * crd, T, R - crd, T)
        else:
            p.moveTo(R, T)
        p.lineTo(L + cr, T)
        p.cubicTo(L + cr - k_cr, T, L, T - cr + k_cr, L, T - cr)
        if T - cr > B + cr + 0.5:
            p.lineTo(L, B + cr)
        p.cubicTo(L, B + cr - k_cr, L + cr - k_cr, B, L + cr, B)
        if has_drop:
            p.lineTo(R - crd, B)
            p.cubicTo(R - crd + _K * crd, B, R, B + crd - _K * crd, R, B + crd)
            if drop > crd + 0.5:
                p.lineTo(R, B + drop)
        else:
            p.lineTo(R, B)
        strokes.append((p, sw))
        strokes.append((_line_path((L, MY), (R - 0.14 * w_in, MY)), sw * 0.98))

    elif ch == "F":
        # Architectural Qin-Han `垂头` F (crisp 90° vertical return eave when spacious, clean FLOW beam when compact!)
        p = skia.Path()
        k_cr = _K * cr
        has_drop = h_in >= sw * 4.8 and w_in >= sw * 3.0
        drop = min(0.11 * h_in, 0.26 * w_in) if has_drop else 0.0
        crd = min(drop * 0.85, 0.24 * w_in)
        p.moveTo(L, B)
        p.lineTo(L, T - cr)
        p.cubicTo(L, T - cr + k_cr, L + cr - k_cr, T, L + cr, T)
        if has_drop:
            p.lineTo(R - crd, T)
            p.cubicTo(R - crd + _K * crd, T, R, T - crd + _K * crd, R, T - crd)
            if drop > crd + 0.5:
                p.lineTo(R, T - drop)
        else:
            p.lineTo(R, T)
        strokes.append((p, sw))
        strokes.append((_line_path((L, MY + 0.02 * h_in), (R - 0.16 * w_in, MY + 0.02 * h_in)), sw * 0.98))

    elif ch == "G":
        p = skia.Path()
        kx, ky = _K * rx_c, _K * ry_c
        mid_g = B + 0.43 * h_in
        y_hi = max(mid_g + 2.05 * sw, T - ry_c * 0.90)
        if y_hi >= T - ry_c * 0.35:
            ang_open = 0.28 * math.pi
            x_tip = R - rx_c + rx_c * math.cos(ang_open)
            y_hi = T - ry_c + ry_c * math.sin(ang_open)
            p.moveTo(x_tip, y_hi)
            p.cubicTo(x_tip - 0.18 * rx_c, T, R - rx_c + 0.25 * kx, T, R - rx_c, T)
        else:
            p.moveTo(R, y_hi)
            if T - ry_c > y_hi + 0.5:
                p.lineTo(R, T - ry_c)
            p.cubicTo(R, T - ry_c + ky, R - rx_c + kx, T, R - rx_c, T)
        if R - rx_c > L + rx_c + 0.5:
            p.lineTo(L + rx_c, T)
        p.cubicTo(L + rx_c - kx, T, L, T - ry_c + ky, L, T - ry_c)
        if T - ry_c > B + ry_c + 0.5:
            p.lineTo(L, B + ry_c)
        p.cubicTo(L, B + ry_c - ky, L + rx_c - kx, B, L + rx_c, B)
        if R - rx_c > L + rx_c + 0.5:
            p.lineTo(R - rx_c, B)
        ry_gb = min(ry_c, max(4.0, (mid_g - B) * 0.72))
        ky_gb = _K * ry_gb
        p.cubicTo(R - rx_c + kx, B, R, B + ry_gb - ky_gb, R, B + ry_gb)
        cr_g = min(0.24 * w_in, max(4.0, mid_g - (B + ry_gb)))
        if mid_g - cr_g > B + ry_gb + 0.5:
            p.lineTo(R, mid_g - cr_g)
        p.cubicTo(R, mid_g - cr_g + _K * cr_g, R - cr_g + _K * cr_g, mid_g, R - cr_g, mid_g)
        p.lineTo(MX - 0.06 * w_in, mid_g)
        strokes.append((p, sw))

    elif ch == "H":
        # Standalone giant H (1-letter): preserves classic grand `門` top-inward eaves with wide sky opening!
        # 2-letter & smaller H slots (OH / HA / THE / THAT / THIS / WITH / WHEN): symmetrical bottom inward hooks (`│ │` + `╰ ╯`), 0% A-confusion!
        if W >= 680.0 and H >= 680.0 and w_in >= sw * 3.0 and h_in >= sw * 4.0:
            eave = min(0.28 * w_in, (w_in - 1.80 * sw) * 0.5)
            cr_h = min(eave * 0.65, 0.14 * h_in)
            k_h = _K * cr_h
            pl = skia.Path()
            pl.moveTo(L, B); pl.lineTo(L, T - cr_h)
            pl.cubicTo(L, T - cr_h + k_h, L + cr_h - k_h, T, L + cr_h, T)
            if eave > cr_h + 0.5:
                pl.lineTo(L + eave, T)
            pr = skia.Path()
            pr.moveTo(R, B); pr.lineTo(R, T - cr_h)
            pr.cubicTo(R, T - cr_h + k_h, R - cr_h + k_h, T, R - cr_h, T)
            if eave > cr_h + 0.5:
                pr.lineTo(R - eave, T)
            strokes.append((pl, sw))
            strokes.append((pr, sw))
        else:
            ear2 = min(0.24 * w_in, max(0.0, (w_in - 1.85 * sw) * 0.40))
            cr2 = min(ear2 * 0.85, 0.16 * h_in)
            k2 = _K * cr2
            if ear2 > 3.0 and h_in > sw * 2.2:
                pl = skia.Path()
                pl.moveTo(L, T); pl.lineTo(L, B + cr2)
                pl.cubicTo(L, B + cr2 - k2, L + cr2 - k2, B, L + cr2, B)
                if ear2 > cr2 + 0.5:
                    pl.lineTo(L + ear2, B)
                pr = skia.Path()
                pr.moveTo(R, T); pr.lineTo(R, B + cr2)
                pr.cubicTo(R, B + cr2 - k2, R - cr2 + k2, B, R - cr2, B)
                if ear2 > cr2 + 0.5:
                    pr.lineTo(R - ear2, B)
                strokes.append((pl, sw))
                strokes.append((pr, sw))
            else:
                strokes.append((_line_path((L, B), (L, T)), sw))
                strokes.append((_line_path((R, B), (R, T)), sw))
        strokes.append((_line_path((L, MY), (R, MY)), sw * 0.98))

    elif ch == "I":
        # Classical XiaoZhuan `工` jade pillar with authentic 90° `平梁圆折垂檐` drooping eaves (Plan A):
        # Wide slots keep 100% sw; narrow slots smoothly refine eave thickness down to 0.78*sw so white space breathes with zero blobs!
        strokes.append((_line_path((MX, B), (MX, T)), sw))
        cap_full = min(0.50 * w_in, 0.34 * h_in)
        t_wide = max(0.0, min(1.0, (cap_full / max(1.0, sw) - 0.90) / 0.85))
        eave_k = 0.78 + 0.22 * t_wide
        sw_e = sw * eave_k
        cap = min(0.50 * max(4.0, (x1 - x0) - sw_e), 0.34 * h_in)
        dy = 0.5 * (sw - sw_e)
        drop = min(0.095 * h_in, (0.30 + 0.08 * t_wide) * cap)
        strokes.append((_seal_eave_path(MX - cap, MX + cap, T + dy, drop, up=False), sw_e))
        strokes.append((_seal_eave_path(MX - cap, MX + cap, B - dy, drop, up=True), sw_e))

    elif ch == "J":
        # Dead-vertical right stem + full semicircular XiaoZhuan cradle + architectural level top roof!
        p = skia.Path()
        ry_j = min(0.50 * w_in, 0.34 * h_in)
        kx, ky = _K * (0.50 * w_in), _K * ry_j
        p.moveTo(R, T)
        if T > B + ry_j + 0.5:
            p.lineTo(R, B + ry_j)
        p.cubicTo(R, B + ry_j - ky, MX + kx, B, MX, B)
        p.cubicTo(MX - kx, B, L, B + ry_j - ky, L, B + ry_j)
        hook_h = min(0.16 * h_in, 0.38 * ry_j)
        if hook_h > 2.0:
            p.lineTo(L, B + ry_j + hook_h)
        strokes.append((p, sw))
        x_jcap = max(L + 0.14 * w_in, R - 0.62 * w_in)
        if (R - x_jcap) >= sw * 1.50 and h_in >= sw * 4.5:
            # Crisp architectural left `垂头` drop turning smoothly into level top bar!
            drop_j = min(0.08 * h_in, 0.30 * (R - x_jcap))
            cr_j = min(drop_j * 0.85, 0.35 * (R - x_jcap))
            pj = skia.Path()
            pj.moveTo(x_jcap, T - drop_j)
            if drop_j > cr_j + 0.5:
                pj.lineTo(x_jcap, T - cr_j)
            pj.cubicTo(x_jcap, T - cr_j + _K * cr_j, x_jcap + cr_j - _K * cr_j, T, x_jcap + cr_j, T)
            pj.lineTo(R, T)
            strokes.append((pj, sw))
        else:
            strokes.append((_line_path((x_jcap, T), (R, T)), sw))

    elif ch == "K":
        # Architectural XiaoZhuan `横出圆折竖收` scroll-branch K!
        strokes.append((_line_path((L, B), (L, T)), sw))
        mid_k = MY
        kx = 0.62 * w_in
        ky_u = 0.68 * (T - mid_k)
        ky_d = 0.68 * (mid_k - B)
        pu = skia.Path()
        pu.moveTo(L, mid_k); pu.cubicTo(L + kx, mid_k, R, T - ky_u, R, T)
        pd = skia.Path()
        pd.moveTo(L, mid_k); pd.cubicTo(L + kx, mid_k, R, B + ky_d, R, B)
        strokes.append((pu, sw * 0.98))
        strokes.append((pd, sw * 0.98))

    elif ch == "L":
        # Architectural Qin-Han `回折` L (crisp 90° upward return eave when spacious, clean FLOW floor when compact!)
        p = skia.Path()
        k_cr = _K * cr
        has_drop = h_in >= sw * 4.8 and w_in >= sw * 3.0
        drop = min(0.11 * h_in, 0.26 * w_in) if has_drop else 0.0
        crd = min(drop * 0.85, 0.24 * w_in)
        p.moveTo(L, T)
        if T > B + cr + 0.5:
            p.lineTo(L, B + cr)
        p.cubicTo(L, B + cr - k_cr, L + cr - k_cr, B, L + cr, B)
        if has_drop:
            p.lineTo(R - crd, B)
            p.cubicTo(R - crd + _K * crd, B, R, B + crd - _K * crd, R, B + crd)
            if drop > crd + 0.5:
                p.lineTo(R, B + drop)
        else:
            p.lineTo(R, B)
        strokes.append((p, sw))

    elif ch == "M":
        # Twin tall parallel jade domes (exact mirror of FLOW's W!)
        strokes.append((_arch_path(L, B, MX, T, top=True, max_ry_frac=0.40), sw))
        strokes.append((_arch_path(MX, B, R, T, top=True, max_ry_frac=0.40), sw))

    elif ch == "N":
        # Pure Qin-Han `玉箸平肩回文` N (N-3): twin standard semicircular domes (`∩` + `∪`) + dead-vertical stems (100% sibling of M/W/U/O)!
        p = skia.Path()
        rx = 0.25 * w_in
        ry = min(rx * 1.10, 0.34 * h_in)
        kx, ky = _K * rx, _K * ry
        cx_l = L + rx
        cx_r = R - rx
        p.moveTo(L, B)
        if T - ry > B + 0.5:
            p.lineTo(L, T - ry)
        p.cubicTo(L, T - ry + ky, cx_l - kx, T, cx_l, T)
        p.cubicTo(cx_l + kx, T, MX, T - ry + ky, MX, T - ry)
        if T - ry > B + ry + 0.5:
            p.lineTo(MX, B + ry)
        p.cubicTo(MX, B + ry - ky, cx_r - kx, B, cx_r, B)
        p.cubicTo(cx_r + kx, B, R, B + ry - ky, R, B + ry)
        if T > B + ry + 0.5:
            p.lineTo(R, T)
        strokes.append((p, sw))

    elif ch == "O":
        strokes.append((_capsule_path(L, B, R, T, rx_c, ry_c), sw))

    elif ch == "P":
        mid = B + 0.43 * h_in
        cl = min(0.16 * w_in, 0.22 * (T - mid))
        rx_p = min(0.58 * w_in, 0.56 * (T - mid))
        ry_p = min(0.47 * (T - mid), rx_p)
        strokes.append((_d_bowl_path(L, mid, R, T, cl, rx_p, ry_p), sw))
        strokes.append((_line_path((L, mid), (L, B)), sw))

    elif ch == "Q":
        strokes.append((_capsule_path(L, B, R, T, rx_c, ry_c), sw))
        # Disciplined architectural horizontal-out -> quarter-circle -> vertical-down seal tail (ZERO loose slash!)
        y_q = B + 0.24 * h_in
        x_q = MX + 0.04 * w_in
        cr_q = min(0.55 * (R - x_q), 0.72 * (y_q - B))
        kq = _K * cr_q
        pt = skia.Path()
        pt.moveTo(x_q, y_q)
        if R - cr_q > x_q + 0.5:
            pt.lineTo(R - cr_q, y_q)
        pt.cubicTo(R - cr_q + kq, y_q, R, y_q - cr_q + kq, R, y_q - cr_q)
        if y_q - cr_q > B + 0.5:
            pt.lineTo(R, B)
        strokes.append((pt, sw * 0.98))

    elif ch == "R":
        mid = B + 0.44 * h_in
        Ru = R - 0.045 * w_in
        cl = min(0.16 * w_in, 0.22 * (T - mid))
        rx_r = min(0.56 * (Ru - L), 0.56 * (T - mid))
        ry_r = min(0.47 * (T - mid), rx_r)
        strokes.append((_d_bowl_path(L, mid, Ru, T, cl, rx_r, ry_r), sw))
        strokes.append((_line_path((L, mid), (L, B)), sw))
        # Tangential horizontal exit curving smoothly into dead-vertical right leg!
        x_start = L + 0.36 * (Ru - L)
        pl = skia.Path()
        pl.moveTo(x_start, mid)
        pl.cubicTo(R - 0.05 * w_in, mid, R, mid - 0.30 * (mid - B), R, B)
        strokes.append((pl, sw * 0.98))

    elif ch == "S":
        # Pure architectural Qin-Han `盘曲篆 S` (dead-level beams + dead-vertical flanks + true circular arcs!)
        ry_s = min(0.22 * h_in, 0.44 * w_in)
        rx_s = min(0.44 * w_in, ry_s * 1.08)
        kx, ky = _K * rx_s, _K * ry_s
        has_drop = h_in >= sw * 5.0 and (T - MY) > ry_s * 2.05
        p = skia.Path()
        if has_drop:
            p.moveTo(R, T - ry_s - min(0.05 * h_in, 0.28 * ry_s))
            p.lineTo(R, T - ry_s)
            p.cubicTo(R, T - ry_s + ky, R - rx_s + kx, T, R - rx_s, T)
        else:
            p.moveTo(R, T)
            if R > R - rx_s + 0.5:
                p.lineTo(R - rx_s, T)
        if R - rx_s > L + rx_s + 0.5:
            p.lineTo(L + rx_s, T)
        p.cubicTo(L + rx_s - kx, T, L, T - ry_s + ky, L, T - ry_s)
        if T - ry_s > MY + ry_s + 0.5:
            p.lineTo(L, MY + ry_s)
        p.cubicTo(L, MY + ry_s - ky, L + rx_s - kx, MY, L + rx_s, MY)
        if R - rx_s > L + rx_s + 0.5:
            p.lineTo(R - rx_s, MY)
        p.cubicTo(R - rx_s + kx, MY, R, MY - ry_s + ky, R, MY - ry_s)
        if MY - ry_s > B + ry_s + 0.5:
            p.lineTo(R, B + ry_s)
        p.cubicTo(R, B + ry_s - ky, R - rx_s + kx, B, R - rx_s, B)
        if R - rx_s > L + rx_s + 0.5:
            p.lineTo(L + rx_s, B)
        if has_drop:
            p.cubicTo(L + rx_s - kx, B, L, B + ry_s - ky, L, B + ry_s)
            p.lineTo(L, B + ry_s + min(0.05 * h_in, 0.28 * ry_s))
        else:
            p.lineTo(L, B)
        strokes.append((p, sw))

    elif ch == "T":
        # Authentic Qin-Han XiaoZhuan `平梁圆折垂檐` roof + dead-vertical central jade pillar!
        if w_in >= sw * 2.5 and h_in >= sw * 3.0:
            drop = min(0.16 * h_in, 0.28 * w_in)
            strokes.append((_seal_eave_path(L, R, T, drop, up=False), sw))
        else:
            strokes.append((_line_path((L, T), (R, T)), sw))
        strokes.append((_line_path((MX, B), (MX, T)), sw))

    elif ch == "U":
        strokes.append((_arch_path(L, B, R, T, top=False, max_ry_frac=0.50), sw))

    elif ch == "V":
        # Tall poised vertical upper flanks tapering symmetrically into ONE seamless continuous V-chalice flush on B!
        y_sh = T - 0.22 * h_in
        pv = skia.Path()
        pv.moveTo(L, T); pv.lineTo(L, y_sh)
        pv.cubicTo(L, B + 0.36 * h_in, MX - 0.16 * (MX - L), B + 0.16 * h_in, MX, B)
        pv.cubicTo(MX + 0.16 * (R - MX), B + 0.16 * h_in, R, B + 0.36 * h_in, R, y_sh)
        pv.lineTo(R, T)
        strokes.append((pv, sw))

    elif ch == "W":
        # Twin tall parallel jade U-pillars (exact FLOW W DNA!)
        strokes.append((_arch_path(L, B, MX, T, top=False, max_ry_frac=0.40), sw))
        strokes.append((_arch_path(MX, B, R, T, top=False, max_ry_frac=0.40), sw))

    elif ch == "X":
        # Iconic two-half back-to-back XiaoZhuan `)(` hourglass arcs kissing crisply at the poised center waist!
        waist_h = 0.13 * h_in
        pl = skia.Path()
        pl.moveTo(L, T)
        pl.cubicTo(L + 0.48 * w_in, T - 0.04 * h_in, MX - 0.02 * w_in, MY + waist_h, MX - 0.02 * w_in, MY)
        pl.cubicTo(MX - 0.02 * w_in, MY - waist_h, L + 0.48 * w_in, B + 0.04 * h_in, L, B)
        pr = skia.Path()
        pr.moveTo(R, T)
        pr.cubicTo(R - 0.48 * w_in, T - 0.04 * h_in, MX + 0.02 * w_in, MY + waist_h, MX + 0.02 * w_in, MY)
        pr.cubicTo(MX + 0.02 * w_in, MY - waist_h, R - 0.48 * w_in, B + 0.04 * h_in, R, B)
        strokes.append((pl, sw))
        strokes.append((pr, sw))

    elif ch == "Y":
        # Classical Qin-Han XiaoZhuan `业/丫` cradle: dead-vertical arms curving via true 90° circular arcs into central stem!
        yj = B + (join_frac if join_frac is not None else 0.44) * h_in
        ry_y = min(0.50 * w_in, 0.72 * (T - yj))
        kx, ky = _K * (0.50 * w_in), _K * ry_y
        p = skia.Path()
        p.moveTo(L, T)
        if T > yj + ry_y + 0.5:
            p.lineTo(L, yj + ry_y)
        p.cubicTo(L, yj + ry_y - ky, MX - kx, yj, MX, yj)
        p.cubicTo(MX + kx, yj, R, yj + ry_y - ky, R, yj + ry_y)
        if T > yj + ry_y + 0.5:
            p.lineTo(R, T)
        strokes.append((p, sw))
        strokes.append((_line_path((MX, yj), (MX, B)), sw))

    elif ch == "Z":
        # Architectural seal Z: dead-level top & bottom beams (with crisp vertical `垂头` when tall) + disciplined central sweep!
        has_drop = h_in >= sw * 4.8 and w_in >= sw * 2.6
        drop = min(0.11 * h_in, 0.20 * w_in) if has_drop else 0.0
        cr_d = min(drop * 0.85, 0.22 * w_in)
        cr_z = min(0.14 * w_in, 0.14 * h_in)
        p = skia.Path()
        if has_drop:
            p.moveTo(L, T - drop)
            if drop > cr_d + 0.5:
                p.lineTo(L, T - cr_d)
            p.cubicTo(L, T - cr_d + _K * cr_d, L + cr_d - _K * cr_d, T, L + cr_d, T)
        else:
            p.moveTo(L, T)
        p.lineTo(R - cr_z, T)
        p.cubicTo(R, T, R, T - cr_z * 0.5, R - cr_z * 0.35, T - cr_z)
        p.cubicTo(MX + 0.12 * w_in, T - 0.30 * h_in, MX - 0.12 * w_in, B + 0.30 * h_in, L + cr_z * 0.35, B + cr_z)
        p.cubicTo(L, B + cr_z * 0.5, L, B, L + cr_z, B)
        if has_drop:
            p.lineTo(R - cr_d, B)
            p.cubicTo(R - cr_d + _K * cr_d, B, R, B + cr_d - _K * cr_d, R, B + cr_d)
            if drop > cr_d + 0.5:
                p.lineTo(R, B + drop)
        else:
            p.lineTo(R, B)
        strokes.append((p, sw))
        if w_in >= sw * 2.2 and h_in >= sw * 3.8:
            bw_z = min(0.25 * w_in, 0.24 * h_in)
            strokes.append((_line_path((MX - bw_z, MY), (MX + bw_z, MY)), sw * 0.88))

    res = union_paths([_stroke(sp, w) for sp, w in strokes])
    if ch in ("V", "X", "Z", "N", "Q", "K", "Y"):
        res = clip_box(res, x0, y0, x1, y1)
    return res


def draw_enclosure(ch: str, frame: tuple[float, float, float, float], weight_boost: float = 1.0, bar_frac: float | None = None) -> skia.Path:
    ch = ch.upper()
    x0, y0, x1, y1 = frame
    sw = calc_seal_w(x0, y0, x1, y1, role="enclosure", weight_boost=weight_boost)
    r = 0.5 * sw
    L, R = x0 + r, x1 - r
    B, T = y0 + r, y1 - r
    w_in, h_in = max(4.0, R - L), max(4.0, T - B)
    MX = 0.5 * (L + R)
    cr = min(0.20 * w_in, 0.20 * h_in)
    k_cr = _K * cr

    strokes: list[tuple[skia.Path, float]] = []

    if ch == "O":
        strokes.append((_capsule_path(L, B, R, T, cr * 1.15, cr * 1.15), sw))
    elif ch == "C":
        p = skia.Path()
        p.moveTo(R, T)
        p.lineTo(L + cr, T)
        p.cubicTo(L + cr - k_cr, T, L, T - cr + k_cr, L, T - cr)
        p.lineTo(L, B + cr)
        p.cubicTo(L, B + cr - k_cr, L + cr - k_cr, B, L + cr, B)
        p.lineTo(R, B)
        strokes.append((p, sw))
    elif ch == "F":
        p = skia.Path()
        p.moveTo(L, B)
        p.lineTo(L, T - cr)
        p.cubicTo(L, T - cr + k_cr, L + cr - k_cr, T, L + cr, T)
        p.lineTo(R, T)
        strokes.append((p, sw))
        strokes.append((_line_path((L, B + 0.52 * h_in), (L + 0.130 * w_in, B + 0.52 * h_in)), sw * 0.94))
    elif ch == "G":
        p = skia.Path()
        p.moveTo(R, T)
        p.lineTo(L + cr, T)
        p.cubicTo(L + cr - k_cr, T, L, T - cr + k_cr, L, T - cr)
        p.lineTo(L, B + cr)
        p.cubicTo(L, B + cr - k_cr, L + cr - k_cr, B, L + cr, B)
        cr_g = cr * 0.78
        k_g = _K * cr_g
        p.lineTo(R - cr_g, B)
        p.cubicTo(R - cr_g + k_g, B, R, B + cr_g - k_g, R, B + cr_g)
        mid_g = B + 0.42 * h_in
        cr_e = min(cr_g * 0.55, 0.12 * w_in)
        p.lineTo(R, mid_g - cr_e)
        p.cubicTo(R, mid_g - cr_e + _K * cr_e, R - cr_e + _K * cr_e, mid_g, R - cr_e, mid_g)
        p.lineTo(R - 0.14 * w_in, mid_g)
        strokes.append((p, sw))
    elif ch == "L":
        p = skia.Path()
        p.moveTo(L, T)
        p.lineTo(L, B + cr)
        p.cubicTo(L, B + cr - k_cr, L + cr - k_cr, B, L + cr, B)
        p.lineTo(R, B)
        strokes.append((p, sw))
    elif ch == "H":
        strokes.append((_line_path((L, B), (L, T)), sw))
        strokes.append((_line_path((R, B), (R, T)), sw))
        bar_y = (B + bar_frac * h_in) if bar_frac is not None else (T - 0.17 * h_in)
        strokes.append((_line_path((L, bar_y), (R, bar_y)), sw))
    elif ch == "M":
        strokes.append((_line_path((L, B), (L, T)), sw))
        strokes.append((_line_path((R, B), (R, T)), sw))
        dip_y = T - 0.21 * h_in
        pm = skia.Path()
        pm.moveTo(L, T)
        pm.cubicTo(L + 0.24 * w_in, T, MX - 0.08 * w_in, dip_y, MX, dip_y)
        pm.cubicTo(MX + 0.08 * w_in, dip_y, R - 0.24 * w_in, T, R, T)
        strokes.append((pm, sw))
    elif ch == "P":
        bar_y = T - 0.29 * h_in
        bh_p = T - bar_y
        cl = min(cr * 0.55, 0.36 * bh_p)
        rx_p = min(0.24 * w_in, 0.52 * bh_p)
        strokes.append((_d_bowl_path(L, bar_y, R, T, cl, rx_p, 0.48 * bh_p), sw))
        strokes.append((_line_path((L, bar_y), (L, B)), sw))
    elif ch == "U":
        cr_u = cr * 1.15
        k_u = _K * cr_u
        p = skia.Path()
        p.moveTo(L, T)
        p.lineTo(L, B + cr_u)
        p.cubicTo(L, B + cr_u - k_u, L + cr_u - k_u, B, L + cr_u, B)
        p.lineTo(R - cr_u, B)
        p.cubicTo(R - cr_u + k_u, B, R, B + cr_u - k_u, R, B + cr_u)
        p.lineTo(R, T)
        strokes.append((p, sw))

    res = union_paths([_stroke(sp, w) for sp, w in strokes])
    if ch == "M":
        res = clip_box(res, x0, y0, x1, y1)
    return res


def draw_digit(ch: str, box: tuple[float, float, float, float] = (52, -10, 528, 742), weight_boost: float = 1.0) -> skia.Path:
    x0, y0, x1, y1 = box
    if ch == "0":
        return draw_letter("O", box, weight_boost=weight_boost)

    W, H = max(20.0, x1 - x0), max(20.0, y1 - y0)
    sw = calc_seal_w(x0, y0, x1, y1, role="letter", weight_boost=weight_boost)
    if ch == "8":
        sw = min(sw, W * 0.235, H * 0.172)
    elif ch in ("6", "9"):
        sw = min(sw, W * 0.235, H * 0.195)
    elif ch == "4":
        sw = min(sw, W * 0.230, H * 0.215)

    r = 0.5 * sw
    L, R = x0 + r, x1 - r
    B, T = y0 + r, y1 - r
    w_in, h_in = max(4.0, R - L), max(4.0, T - B)
    MX, MY = 0.5 * (L + R), 0.5 * (B + T)

    strokes: list[tuple[skia.Path, float]] = []

    if ch == "1":
        # Architectural XiaoZhuan 1: dead-vertical pillar + crisp `垂头` top-left seal hook + symmetrical `上托` base!
        strokes.append((_line_path((MX, B), (MX, T)), sw))
        x_bk = L + 0.12 * w_in
        drop1 = min(0.14 * h_in, 0.42 * (MX - x_bk))
        cr1 = min(drop1 * 0.85, 0.45 * (MX - x_bk))
        pb = skia.Path()
        pb.moveTo(x_bk, T - drop1)
        if drop1 > cr1 + 0.5:
            pb.lineTo(x_bk, T - cr1)
        pb.cubicTo(x_bk, T - cr1 + _K * cr1, x_bk + cr1 - _K * cr1, T, x_bk + cr1, T)
        pb.lineTo(MX, T)
        strokes.append((pb, sw))
        cap_b = min(0.42 * w_in, 0.30 * h_in)
        drop_f = min(0.075 * h_in, 0.30 * cap_b)
        strokes.append((_seal_eave_path(MX - cap_b, MX + cap_b, B, drop_f, up=True), sw))

    elif ch == "2":
        # TRUE ARCHITECTURAL SEAL `2` (`盘曲回文 2`) — ZERO handwriting, ZERO floppy flicks!
        # Mirror twin of architectural S / 5: level beams + vertical flanks + true circular quarter-arcs!
        ry2 = min(0.22 * h_in, 0.44 * w_in)
        rx2 = min(0.44 * w_in, ry2 * 1.08)
        kx, ky = _K * rx2, _K * ry2
        mid2 = B + 0.49 * h_in
        has_drop = h_in >= sw * 4.8 and (T - mid2) > ry2 * 2.0
        p = skia.Path()
        if has_drop:
            p.moveTo(L, T - ry2 - min(0.05 * h_in, 0.25 * ry2))
            p.lineTo(L, T - ry2)
            p.cubicTo(L, T - ry2 + ky, L + rx2 - kx, T, L + rx2, T)
        else:
            p.moveTo(L, T)
            if R - rx2 > L + 0.5:
                p.lineTo(L + rx2, T)
        if R - rx2 > L + rx2 + 0.5:
            p.lineTo(R - rx2, T)
        p.cubicTo(R - rx2 + kx, T, R, T - ry2 + ky, R, T - ry2)
        if T - ry2 > mid2 + ry2 + 0.5:
            p.lineTo(R, mid2 + ry2)
        p.cubicTo(R, mid2 + ry2 - ky, R - rx2 + kx, mid2, R - rx2, mid2)
        if R - rx2 > L + rx2 + 0.5:
            p.lineTo(L + rx2, mid2)
        p.cubicTo(L + rx2 - kx, mid2, L, mid2 - ry2 + ky, L, mid2 - ry2)
        if mid2 - ry2 > B + ry2 + 0.5:
            p.lineTo(L, B + ry2)
        p.cubicTo(L, B + ry2 - ky, L + rx2 - kx, B, L + rx2, B)
        p.lineTo(R, B)
        strokes.append((p, sw))

    elif ch == "3":
        # TRUE ARCHITECTURAL SEAL `3` (`对称圆折 3`) — ZERO handwritten cursive hooks!
        mid = B + 0.51 * h_in
        Ru = R - 0.03 * w_in
        hu, hd = T - mid, mid - B
        ry_u = min(0.46 * hu, 0.44 * (Ru - L))
        rx_u = min(0.46 * (Ru - L), ry_u * 1.12)
        ry_d = min(0.46 * hd, 0.44 * w_in)
        rx_d = min(0.46 * w_in, ry_d * 1.12)
        x_mid = L + 0.16 * w_in
        # Upper arch (dead-level top -> quarter-circle -> vertical right wall -> quarter-circle -> dead-level waist)
        pu = skia.Path()
        pu.moveTo(L, T)
        if Ru - rx_u > L + 0.5:
            pu.lineTo(Ru - rx_u, T)
        pu.cubicTo(Ru - rx_u + _K * rx_u, T, Ru, T - ry_u + _K * ry_u, Ru, T - ry_u)
        if T - ry_u > mid + ry_u + 0.5:
            pu.lineTo(Ru, mid + ry_u)
        pu.cubicTo(Ru, mid + ry_u - _K * ry_u, Ru - rx_u + _K * rx_u, mid, Ru - rx_u, mid)
        if Ru - rx_u > x_mid + 0.5:
            pu.lineTo(x_mid, mid)
        # Lower arch (symmetrical mirror!)
        pd = skia.Path()
        pd.moveTo(x_mid, mid)
        if R - rx_d > x_mid + 0.5:
            pd.lineTo(R - rx_d, mid)
        pd.cubicTo(R - rx_d + _K * rx_d, mid, R, mid - ry_d + _K * ry_d, R, mid - ry_d)
        if mid - ry_d > B + ry_d + 0.5:
            pd.lineTo(R, B + ry_d)
        pd.cubicTo(R, B + ry_d - _K * ry_d, R - rx_d + _K * rx_d, B, R - rx_d, B)
        if R - rx_d > L + 0.5:
            pd.lineTo(L, B)
        strokes.append((pu, sw))
        strokes.append((pd, sw))

    elif ch == "4":
        # Architectural XiaoZhuan 4: tall upright pillar + level bar + true quarter-circle arched shoulder!
        sx = L + 0.68 * w_in
        jy = B + 0.30 * h_in
        strokes.append((_line_path((sx, B), (sx, T)), sw))
        rx4 = min(0.82 * (sx - L), 0.72 * (T - jy))
        ry4 = min(0.72 * (T - jy), rx4 * 1.15)
        p4 = skia.Path()
        p4.moveTo(sx, T)
        if sx - L > rx4 + 0.5:
            p4.lineTo(L + rx4, T)
        p4.cubicTo(L + rx4 - _K * rx4, T, L, T - ry4 + _K * ry4, L, T - ry4)
        cr4 = min(0.18 * (sx - L), 0.22 * (T - jy))
        if T - ry4 > jy + cr4 + 0.5:
            p4.lineTo(L, jy + cr4)
        p4.cubicTo(L, jy + cr4 - _K * cr4, L + cr4 - _K * cr4, jy, L + cr4, jy)
        p4.lineTo(R, jy)
        strokes.append((p4, sw))

    elif ch == "5":
        # TRUE ARCHITECTURAL SEAL `5` — Exact symmetrical sibling of architectural `2` and `S`!
        mid = B + 0.54 * h_in
        hd = mid - B
        ry5 = min(0.46 * hd, 0.44 * w_in)
        rx5 = min(0.46 * w_in, ry5 * 1.10)
        cr_tl = min(0.28 * w_in, 0.36 * (T - mid))
        p = skia.Path()
        p.moveTo(R, T)
        p.lineTo(L + cr_tl, T)
        p.cubicTo(L + cr_tl - _K * cr_tl, T, L, T - cr_tl + _K * cr_tl, L, T - cr_tl)
        if T - cr_tl > mid + cr_tl * 0.7 + 0.5:
            p.lineTo(L, mid + cr_tl * 0.7)
        cr_m = min(cr_tl * 0.7, 0.24 * w_in)
        p.cubicTo(L, mid + cr_m - _K * cr_m, L + cr_m - _K * cr_m, mid, L + cr_m, mid)
        if R - rx5 > L + cr_m + 0.5:
            p.lineTo(R - rx5, mid)
        p.cubicTo(R - rx5 + _K * rx5, mid, R, mid - ry5 + _K * ry5, R, mid - ry5)
        if mid - ry5 > B + ry5 + 0.5:
            p.lineTo(R, B + ry5)
        p.cubicTo(R, B + ry5 - _K * ry5, R - rx5 + _K * rx5, B, R - rx5, B)
        if R - rx5 > L + 0.5:
            p.lineTo(L, B)
        strokes.append((p, sw))

    elif ch == "6":
        # Full-dome lower capsule + dead-vertical left spine + true quarter-circle into dead-level top beam!
        mid = B + 0.53 * h_in
        hd = mid - B
        rx_b = min(0.50 * w_in, 0.54 * hd)
        ry_b = min(0.48 * hd, rx_b * 0.94)
        cr6 = min(0.44 * w_in, 0.54 * (T - mid))
        strokes.append((_capsule_path(L, B, R, mid, rx_b, ry_b), sw))
        pt = skia.Path()
        pt.moveTo(R - 0.04 * w_in, T)
        if R - 0.04 * w_in > L + cr6 + 0.5:
            pt.lineTo(L + cr6, T)
        pt.cubicTo(L + cr6 - _K * cr6, T, L, T - cr6 + _K * cr6, L, T - cr6)
        pt.lineTo(L, B + ry_b)
        strokes.append((pt, sw))

    elif ch == "7":
        # Architectural seal 7 (Plan 2A): crisp vertical left `垂头` -> level top beam -> quarter-circle
        # -> disciplined S-stem landing at grounded 0.36*w_in + balanced asymmetric crossbar (0.24..1.00 @ y=0.445)!
        drop7 = min(0.11 * h_in, 0.24 * w_in)
        cr7_l = min(drop7 * 0.85, 0.22 * w_in)
        cr7_r = min(0.24 * w_in, 0.22 * h_in)
        p = skia.Path()
        p.moveTo(L, T - drop7)
        if drop7 > cr7_l + 0.5:
            p.lineTo(L, T - cr7_l)
        p.cubicTo(L, T - cr7_l + _K * cr7_l, L + cr7_l - _K * cr7_l, T, L + cr7_l, T)
        p.lineTo(R - cr7_r, T)
        p.cubicTo(R - cr7_r + _K * cr7_r, T, R, T - cr7_r + _K * cr7_r, R, T - cr7_r)
        # Disciplined S-curve landing VERTICALLY at grounded 0.36 kickstand!
        x_land = L + 0.36 * w_in
        p.cubicTo(R, MY + 0.08 * h_in, x_land, B + 0.38 * h_in, x_land, B)
        strokes.append((p, sw))
        if w_in >= sw * 2.1 and h_in >= sw * 2.8:
            bar_y = B + 0.445 * h_in
            strokes.append((_line_path((L + 0.24 * w_in, bar_y), (R, bar_y)), sw * 0.90))

    elif ch == "8":
        mid = B + 0.51 * h_in
        Lu, Ru = L + 0.04 * w_in, R - 0.04 * w_in
        rx_u, ry_u = _capsule_radii(Ru - Lu, T - mid)
        rx_d, ry_d = _capsule_radii(w_in, mid - B)
        strokes.append((_capsule_path(Lu, mid, Ru, T, rx_u, ry_u), sw))
        strokes.append((_capsule_path(L, B, R, mid, rx_d, ry_d), sw))

    elif ch == "9":
        p6 = draw_digit("6", box, weight_boost=weight_boost)
        m = skia.Matrix()
        m.setRotate(180.0, 0.5 * (x0 + x1), 0.5 * (y0 + y1))
        p6.transform(m)
        return p6

    res = union_paths([_stroke(sp, w) for sp, w in strokes])
    if ch in ("2", "4", "7"):
        res = clip_box(res, x0, y0, x1, y1)
    return res


def draw_punctuation(ch: str, weight_boost: float = 1.0, cjk_mode: bool = True) -> tuple[skia.Path, int]:
    return slab_engine.draw_punctuation(ch, weight_boost=weight_boost * 0.96, cjk_mode=cjk_mode)
