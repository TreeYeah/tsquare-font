"""
Tsquare v8.2 — Master Architectural Bespoke Function & Common Words (高频词大师构字引擎).

Curated & finalized bespoke compositions across all 5 families (Press / Metric / Slab / Roman / Seal, Regular & Bold):
  1. 「高亭门框族 & 大檐 THE」THE (Plan B: grand full-width T roof + H|E), WHO, WHY, WHOM (Seal-only), HE, HI, SHE, ME, MY (parallel chevron!)
  2. 「共顶连梁 E‾T 族」LET, GET, YET (zero-bump continuous shared-roof E‾T across all 5 families!)
  3. 「篆印穹殿 DO」DO (V1 full-chamber Han-seal D[O], Seal-only!)
  4. 「双L族 & 单排 ALL」WILL, WELL, TILL, TELL, TALL, WALL (side-by-side L|L base) & ALL (single-row A|L|L)
  5. 「承托族」UPON, UNTO, USED, USER, UNIT (Plan-B airy U[X/YZ], ss04/ss06-aware!) & ELSE (E|L[S/E])
  6. 「悬铃 / 晶面 / 亼盖」TO, VIA, AT, AS, AN (zero-touch generous clearance!)
  7. 「对称三庭 / 统一代词 / 单人旁」DID, EYE, WE, HIM, HIS, ITS, INTO, IDEA, ITEM, IN, IS, IT, IF

Also provides clean non-enclosed expansions for:
  - `ss04` (Non-Enclosed O & U): UPON, UNTO, USED, USER, UNIT
  - `ss06` (Non-Enclosed >=3-Sided O/U/C/G/H/M, preserving 2-sided P/F/L):
    HE, HI, ME, MY, SHE, HIM, HIS, GET (+ UPON/UNTO/USED/USER/UNIT via ss04),
    plus Seal-only WHO, WHY, WHOM, DO, AS, AN!
"""

from __future__ import annotations
import skia
import stroke_engine as shu_eng
import heiti_engine as hei_eng
import slab_engine as slab_eng
import roman_engine as rom_eng
from stroke_engine import union_paths

_K = 0.5522847498

_DNA = {
    "shu":   {"S_CJK": 0.934, "sx_fam": 1.000, "enc_boost": 0.86},
    "hei":   {"S_CJK": 0.962, "sx_fam": 1.000, "enc_boost": 0.84},
    "slab":  {"S_CJK": 0.950, "sx_fam": 1.000, "enc_boost": 0.84},
    "roman": {"S_CJK": 0.946, "sx_fam": 0.974, "enc_boost": 0.85},
    "pixel": {"S_CJK": 0.944, "sx_fam": 1.000, "enc_boost": 1.00},
    "seal":  {"S_CJK": 0.972, "sx_fam": 1.000, "enc_boost": 0.85},
}

_CY_CJK = 368.0

# Final Locked Bespoke Master Words (40 Latin + 4 Seal-exclusive = 44 total in Seal)
BESPOKE_WORDS_4 = [
    "WHOM",
    "WILL", "WELL", "TILL", "TELL", "TALL", "WALL",
    "ELSE", "UPON", "UNTO", "USED", "USER", "UNIT",
    "INTO", "IDEA", "ITEM",
]
BESPOKE_WORDS_3 = [
    "THE", "SHE", "WHO", "WHY", "ALL",
    "LET", "GET", "YET",
    "DID", "EYE", "VIA",
    "HIM", "HIS", "ITS",
]
BESPOKE_WORDS_2 = [
    "HE", "HI", "ME", "MY",
    "DO",
    "TO", "WE",
    "AT", "AS", "AN",
    "IN", "IS", "IT", "IF",
]
ALL_BESPOKE_WORDS = BESPOKE_WORDS_4 + BESPOKE_WORDS_3 + BESPOKE_WORDS_2

# Words using U-cradle enclosure that cleanly expand when `ss04` (or `ss06`) is enabled!
SS04_EXPAND_WORDS = {"UPON", "UNTO", "USED", "USER", "UNIT"}

# Additional bespoke words using >=3-sided enclosures (G/H/M, plus Seal D/A) that expand when `ss06` is enabled!
SS06_EXPAND_LATIN = {"HE", "HI", "ME", "MY", "SHE", "HIM", "HIS", "GET"}
SS06_EXPAND_SEAL = SS06_EXPAND_LATIN | {"WHO", "WHY", "WHOM", "DO", "AS", "AN"}

# Words reserved exclusively for Tsquare Seal
SEAL_ONLY_BESPOKE = {"WHO", "WHY", "WHOM", "DO"}


def get_bespoke_words(engine_mode: str = "shu") -> tuple[list[str], list[str], list[str]]:
    if engine_mode == "seal":
        return list(BESPOKE_WORDS_4), list(BESPOKE_WORDS_3), list(BESPOKE_WORDS_2)
    return (
        [w for w in BESPOKE_WORDS_4 if w not in SEAL_ONLY_BESPOKE],
        [w for w in BESPOKE_WORDS_3 if w not in SEAL_ONLY_BESPOKE],
        [w for w in BESPOKE_WORDS_2 if w not in SEAL_ONLY_BESPOKE],
    )


def get_ss06_expand_words(engine_mode: str = "shu") -> set[str]:
    return set(SS06_EXPAND_SEAL if engine_mode == "seal" else SS06_EXPAND_LATIN)


def _tx_box(box: tuple[float, float, float, float], engine_mode: str, sx: float) -> tuple[float, float, float, float]:
    d = _DNA[engine_mode]
    s_cjk = d["S_CJK"]
    sx_fam = d["sx_fam"]
    x0, y0, x1, y1 = box
    y0 = _CY_CJK + (y0 - 400.0) * s_cjk
    y1 = _CY_CJK + (y1 - 400.0) * s_cjk
    if sx != 1.0:
        x0 = 80.0 + (x0 - 55.0) * (sx * s_cjk * sx_fam)
        x1 = 80.0 + (x1 - 55.0) * (sx * s_cjk * sx_fam)
    else:
        x0 = 500.0 + (x0 - 500.0) * (s_cjk * sx_fam)
        x1 = 500.0 + (x1 - 500.0) * (s_cjk * sx_fam)
    return (x0, y0, x1, y1)


def _get_curve(engine_mode: str, role: str, weight_boost: float) -> dict:
    is_hei = engine_mode in ("hei", "slab", "pixel", "seal")
    caps_damp = (1.0 / (weight_boost ** 0.58)) if weight_boost > 1.08 else 1.0
    if engine_mode == "slab" and weight_boost > 1.08:
        caps_damp *= 0.94
    if is_hei:
        curves = {
            "uni":  {"2a": 0.96, "2b": 0.96, 1: 0.97, 2: 0.97, 3: 0.97, 4: 0.97, "nest_l": 0.92},
            "std":  {"2a": 1.00, "2b": 0.75, 1: 1.38, 2: 1.15, 3: 0.94, 4: 0.75, "nest_l": 1.08},
            "lead": {"2a": 1.10, "2b": 0.84, 1: 1.38, 2: 1.16, 3: 0.96, 4: 0.84, "nest_l": 1.08},
            "cont": {"2a": 0.86, "2b": 0.73, 1: 0.86, 2: 0.79, 3: 0.73, 4: 0.68, "nest_l": 0.78},
            "caps": {k: v * caps_damp for k, v in {"2a": 1.50, "2b": 1.50, 1: 1.46, 2: 1.42, 3: 1.40, 4: 1.38, "nest_l": 1.36}.items()},
        }
    else:
        curves = {
            "uni":  {"2a": 0.96, "2b": 0.96, 1: 0.97, 2: 0.97, 3: 0.97, 4: 0.97, "nest_l": 0.92},
            "std":  {"2a": 1.00, "2b": 0.76, 1: 1.36, 2: 1.15, 3: 0.94, 4: 0.76, "nest_l": 1.08},
            "lead": {"2a": 1.10, "2b": 0.85, 1: 1.36, 2: 1.15, 3: 0.96, 4: 0.84, "nest_l": 1.08},
            "cont": {"2a": 0.86, "2b": 0.74, 1: 0.86, 2: 0.80, 3: 0.74, 4: 0.69, "nest_l": 0.78},
            "caps": {k: v * caps_damp for k, v in {"2a": 1.54, "2b": 1.54, 1: 1.48, 2: 1.44, 3: 1.42, 4: 1.40, "nest_l": 1.38}.items()},
        }
    return curves[role]


def _lat_weights(em: str, box: tuple[float, float, float, float], wb: float) -> tuple[float, float]:
    """Compute exact (hw, vw) matching each Latin family's internal stroke engine."""
    x0, y0, x1, y1 = box
    w, h = max(40.0, x1 - x0), max(40.0, y1 - y0)
    if em == "shu":
        hw, vw = shu_eng.calc_stroke_weights(x0, y0, x1, y1)
        mvr = 0.305 if wb > 1.22 else 0.275
        mhr = 0.195 if wb > 1.22 else 0.175
        return min(hw * wb, max(16.0, h * mhr)), min(vw * wb, max(26.0, w * mvr))
    elif em == "hei":
        hw, vw = hei_eng.calc_hei_weights(x0, y0, x1, y1)
        mvr = 0.300 if wb > 1.20 else 0.270
        mhr = 0.242 if wb > 1.20 else 0.218
        vw = min(vw * wb, max(20.5, w * mvr))
        hw = min(hw * wb, max(17.5, h * mhr), vw * 0.94)
        return hw, vw
    elif em == "slab":
        hw, vw = slab_eng.calc_slab_weights(x0, y0, x1, y1)
        mvr = 0.278 if wb > 1.18 else 0.262
        mhr = 0.230 if wb > 1.18 else 0.212
        vw = min(vw * wb, max(21.5, w * mvr))
        hw = min(hw * wb, max(18.0, h * mhr), vw * 0.92)
        return hw, vw
    else:  # roman
        hw, vw = rom_eng.calc_roman_weights(x0, y0, x1, y1)
        mvr = 0.305 if wb > 1.20 else 0.275
        mhr = 0.165 if wb > 1.20 else 0.145
        hs = 0.75 + 0.25 * wb
        vw = min(vw * wb, max(28.0, w * mvr))
        hw = min(hw * hs, max(15.5, h * mhr), vw / 1.95)
        return hw, vw


def _draw_exact_shared_ET(em: str, eng, box: tuple[float, float, float, float], wb_e: float, wb_t: float) -> skia.Path:
    """0.00 UPM zero-bump continuous shared-roof E‾T ligature across all 5 families (Press / Metric / Slab / Roman / Seal)."""
    x0, y0, x1, y1 = box
    W, H = x1 - x0, y1 - y0
    xm = x0 + 0.50 * W
    if em == "seal":
        wb_m = 0.5 * (wb_e + wb_t)
        sw = eng.calc_seal_w(*(x0, y0, xm, y1), role="letter", weight_boost=wb_m)
        r = 0.5 * sw
        L, R, B, T = x0 + r, x1 - r, y0 + r, y1 - r
        h_in = T - B
        my = 0.5 * (B + T)
        cr = min(0.14 * h_in, 0.14 * (R - L))
        t_sx = xm + 0.52 * (R - xm)
        frame = skia.Path()
        frame.moveTo(R, T - cr - 0.04 * h_in)
        frame.lineTo(R, T - cr)
        frame.cubicTo(R, T - cr + _K * cr, R - cr + _K * cr, T, R - cr, T)
        frame.lineTo(L + cr, T)
        frame.cubicTo(L + cr - _K * cr, T, L, T - cr + _K * cr, L, T - cr)
        frame.lineTo(L, B + cr)
        frame.cubicTo(L, B + cr - _K * cr, L + cr - _K * cr, B, L + cr, B)
        frame.lineTo(xm - 0.04 * W, B)
        mid_e = skia.Path()
        mid_e.moveTo(L, my)
        mid_e.lineTo(xm - 0.07 * W, my)
        t_st = skia.Path()
        t_st.moveTo(t_sx, T)
        t_st.lineTo(t_sx, B)
        return union_paths([eng._stroke(p, sw) for p in (frame, mid_e, t_st)])

    p_e = eng.draw_letter("E", (x0, y0, xm - 0.03 * W, y1), weight_boost=wb_e)
    p_t = eng.draw_letter("T", (xm + 0.01 * W, y0, x1, y1), weight_boost=wb_t)
    hw, _vw = _lat_weights(em, (x0, y0, xm, y1), wb_e)
    if em == "shu":
        # Subtract inner top-bar zone (including E's right crest) & replace with ONE continuous silky Ming beam!
        top_cut = hei_eng.rect_path(x0 + 0.12 * W, y1 - hw * 1.45, x1 - 0.08 * W, y1 + hw * 1.60)
        p_e_c = skia.Op(p_e, top_cut, skia.PathOp.kDifference_PathOp)
        p_t_c = skia.Op(p_t, top_cut, skia.PathOp.kDifference_PathOp)
        bridge = shu_eng.stroke_h(x0 + 0.04 * W, y1 - 0.52 * hw, x1, hw=hw * 1.05, serif_right=True, serif_left=False, slope=0.004)
        t_mx = 0.5 * (xm + 0.01 * W + x1)
        t_vw = _lat_weights(em, (xm + 0.01 * W, y0, x1, y1), wb_t)[1]
        t_top_cap = shu_eng.stroke_v(t_mx, y1 - 0.30 * hw, y1 - hw * 1.8, vw=t_vw * 1.02, top_serif=False, bot_style="flat")
        return union_paths([p_e_c, p_t_c, t_top_cap, bridge])
    elif em == "hei":
        bridge = hei_eng.rect_path(x0 + 0.08 * W, y1 - hw, x1 - 0.08 * W, y1)
        return union_paths([p_e, p_t, bridge])
    elif em == "slab":
        mid_cut = hei_eng.rect_path(xm - 0.12 * W, y1 - hw - 0.22 * H, xm + 0.14 * W, y1 - hw * 0.90)
        p_e_c = skia.Op(p_e, mid_cut, skia.PathOp.kDifference_PathOp)
        p_t_c = skia.Op(p_t, mid_cut, skia.PathOp.kDifference_PathOp)
        bridge = hei_eng.rect_path(x0 + 0.12 * W, y1 - hw, x1 - 0.12 * W, y1)
        return union_paths([p_e_c, p_t_c, bridge])
    else:  # roman
        mid_cut = hei_eng.rect_path(xm - 0.15 * W, y1 - 0.26 * H, xm + 0.17 * W, y1 - hw * 0.94)
        p_e_c = skia.Op(p_e, mid_cut, skia.PathOp.kDifference_PathOp)
        p_t_c = skia.Op(p_t, mid_cut, skia.PathOp.kDifference_PathOp)
        bridge = hei_eng.rect_path(x0 + 0.12 * W, y1 - hw * 1.04, x1 - 0.12 * W, y1)
        return union_paths([p_e_c, p_t_c, bridge])


def _draw_seal_monumental_D(eng, full_box: tuple[float, float, float, float], wb: float) -> skia.Path:
    """Straight-spined Han-seal architectural D enclosure for Seal-only DO (V1) — never confuses with O!"""
    x0, y0, x1, y1 = full_box
    sw = eng.calc_seal_w(*full_box, role="enc", weight_boost=wb)
    r = 0.5 * sw
    L, R, B, T = x0 + r, x1 - r, y0 + r, y1 - r
    w_in, h_in = R - L, T - B
    rl = min(0.08 * h_in, 48.0)
    rr = min(0.45 * h_in, 0.48 * w_in)
    p = skia.Path()
    p.moveTo(L, B + rl)
    p.lineTo(L, T - rl)
    p.cubicTo(L, T - rl + _K * rl, L + rl - _K * rl, T, L + rl, T)
    p.lineTo(R - rr, T)
    p.cubicTo(R - rr + _K * rr, T, R, T - rr + _K * rr, R, T - rr)
    if T - rr > B + rr + 0.5:
        p.lineTo(R, B + rr)
    p.cubicTo(R, B + rr - _K * rr, R - rr + _K * rr, B, R - rr, B)
    p.lineTo(L + rl, B)
    p.cubicTo(L + rl - _K * rl, B, L, B + rl - _K * rl, L, B + rl)
    p.close()
    return eng._stroke(p, sw)


def draw_bespoke_word(
    word: str,
    engine_mode: str,
    eng,
    weight_boost: float = 1.0,
    role: str = "uni",
    sx: float = 1.0,
    ss04: bool = False,
    ss06: bool = False,
) -> skia.Path:
    """Compose a true architectural whole-word bespoke glyph in the exact stroke DNA of `eng`."""
    w = word.upper()
    curve = _get_curve(engine_mode, role, weight_boost)
    eb = _DNA[engine_mode]["enc_boost"]
    is_seal = (engine_mode == "seal")
    is_roman = (engine_mode == "roman")
    is_slab = (engine_mode == "slab")
    is_bold = (weight_boost > 1.08)
    is_sym = role in ("caps", "uni")
    in_m = 1.05 if not is_bold else 1.01

    parts: list[skia.Path] = []

    def L(ch: str, box, stage=2, mult=1.0, bar_frac=None, join_frac=None, keystone=False, sw_target=None, ref_boxes=None):
        wm = weight_boost * curve[stage] * mult
        rect = _tx_box(box, engine_mode, sx)
        if ch.upper() == "I" and ref_boxes is not None:
            rbs = [_tx_box(rb, engine_mode, sx) for rb in ref_boxes]
            if is_seal:
                sw_t = sum(eng.calc_seal_w(*rb, role="letter", weight_boost=wm) for rb in rbs) / len(rbs)
                parts.append(eng.draw_letter("I", rect, weight_boost=wm, bar_frac=bar_frac, join_frac=join_frac, keystone=keystone, sw_target=sw_t))
            else:
                aw = sum(rb[2] - rb[0] for rb in rbs) / len(rbs)
                ah = sum(rb[3] - rb[1] for rb in rbs) / len(rbs)
                parts.append(eng.draw_letter("I", rect, weight_boost=wm, bar_frac=bar_frac, join_frac=join_frac, keystone=keystone, ref_box=(0.0, 0.0, aw, ah)))
        elif is_seal and sw_target is not None:
            parts.append(eng.draw_letter(ch, rect, weight_boost=wm, bar_frac=bar_frac, join_frac=join_frac, keystone=keystone, sw_target=sw_target))
        else:
            parts.append(eng.draw_letter(ch, rect, weight_boost=wm, bar_frac=bar_frac, join_frac=join_frac, keystone=keystone))

    def E(ch: str, box, stage=1, mult=1.0, bar_frac=None):
        wm = weight_boost * curve[stage] * eb * mult
        rect = _tx_box(box, engine_mode, sx)
        parts.append(eng.draw_enclosure(ch, frame=rect, weight_boost=wm, bar_frac=bar_frac))

    # =========================================================================
    # 1. 「大檐 THE & 高亭门框族」THE, WHO/WHY/WHOM (Seal), HE, HI, SHE, ME, MY
    # =========================================================================
    if w == "THE":
        L("T", (55, 510, 945, 845), stage=1)
        L("H", (84, -45, 480, 468), stage=2)
        L("E", (520, -45, 916, 468), stage=3)

    elif w in ("WHO", "WHY"):
        if ss06:
            # Non-enclosed W over H | O / H | Y
            L("W", (55, 468, 945, 845), stage=1)
            L("H", (55, -45, 480, 422), stage=2)
            L(w[2], (520, -45, 945, 422), stage=3)
        else:
            # Mathematically calibrated 0.0u equal vertical gaps (W_bot <-> Hbar_top == Hbar_bot <-> O/Y_top == 87.6u!)
            L("W", (82, 548, 918, 845), stage=1)
            E("H", (64, -45, 936, 514), stage=2, bar_frac=0.888)
            hi_x = 248 if (is_roman or is_slab) else 228
            hi_top = 310 if is_seal else (284 if (is_slab and is_bold) else (294 if (is_roman or is_slab) else 302))
            L(w[2], (hi_x, -42, 1000 - hi_x, hi_top), stage=3, mult=(1.04 if is_seal else in_m))

    elif w == "WHOM":
        if ss06:
            L("W", (55, 468, 945, 845), stage=1)
            L("H", (55, -45, 326, 422), stage=2)
            L("O", (364, -45, 636, 422), stage=3)
            L("M", (674, -45, 945, 422), stage=4)
        else:
            # Mathematically calibrated 0.0u equal vertical gaps (87.6u == 87.6u!)
            L("W", (82, 548, 918, 845), stage=1)
            E("H", (64, -45, 936, 514), stage=2, bar_frac=0.888)
            hi_top = 310 if is_seal else (284 if (is_slab and is_bold) else (294 if (is_roman or is_slab) else 302))
            hi_x = 236 if (is_roman or is_slab) else 220
            L("O", (hi_x, -42, 484, hi_top), stage=3, mult=(1.04 if is_seal else in_m))
            L("M", (516, -42, 1000 - hi_x, hi_top), stage=4, mult=(1.04 if is_seal else in_m))

    elif w in ("HE", "HI"):
        if ss06:
            if w == "HI":
                if is_seal:
                    h_box = (55, -45, 652, 845)
                    L("H", h_box, stage="2a")
                    L("I", (706, -45, 945, 845), stage="2b", ref_boxes=[h_box])
                else:
                    h_box = (55, -45, 668, 845)
                    L("H", h_box, stage="2a")
                    L("I", (732, -45, 938, 845), stage="2b", ref_boxes=[h_box])
            else:
                mid_x2 = 480 if is_sym else 508
                L("H", (55, -45, mid_x2, 845), stage="2a")
                L("E", (mid_x2 + 44, -45, 945, 845), stage="2b")
        else:
            E("H", (55, -45, 945, 845), stage="2a")
            if is_seal and w == "HI":
                wb_i = 1.0 + (weight_boost * curve["2b"] - 1.0) * 0.60
                L("I", (325, -38, 675, 560), stage="2b", sw_target=56.0 * wb_i)
            else:
                hi_x = 345 if w == "HI" else (246 if (is_roman or is_slab) else 228)
                hi_top = 560 if is_seal else (512 if (is_slab and is_bold) else (528 if (is_roman or is_slab) else 544))
                L(w[1], (hi_x, -38, 1000 - hi_x, hi_top), stage="2b")

    elif w == "SHE":
        if ss06:
            lx1 = 386 if is_seal else (380 if is_roman else (390 if engine_mode == "hei" else 384))
            rx0 = lx1 + 42
            L("S", (55, -45, lx1, 845), stage=1)
            L("H", (rx0, 420, 945, 845), stage=2)
            L("E", (rx0, -45, 945, 376), stage=3)
        else:
            L("S", (55, -45, 386, 845), stage=1)
            E("H", (432, -45, 945, 845), stage=2)
            inset = 138 if (is_slab and is_bold) else (128 if (is_roman or is_slab) else 118)
            top_e = 560 if is_seal else (510 if (is_slab and is_bold) else (524 if (is_roman or is_slab) else 542))
            L("E", (432 + inset, -40, 945 - inset, top_e), stage=3)

    elif w == "ME":
        if ss06:
            mid_x2 = 480 if is_sym else 508
            L("M", (55, -45, mid_x2, 845), stage="2a")
            L("E", (mid_x2 + 44, -45, 945, 845), stage="2b")
        else:
            E("M", (55, -45, 945, 845), stage="2a")
            mi_x = 246 if (is_roman or is_slab) else 228
            mi_top = 492 if is_seal else (518 if (is_slab and is_bold) else (532 if (is_roman or is_slab) else 546))
            L("E", (mi_x, -38, 1000 - mi_x, mi_top), stage="2b")

    elif w == "MY":
        if ss06:
            mid_x2 = 480 if is_sym else 508
            L("M", (55, -45, mid_x2, 845), stage="2a")
            L("Y", (mid_x2 + 44, -45, 945, 845), stage="2b")
        else:
            E("M", (55, -45, 945, 845), stage="2a")
            if is_seal:
                L("Y", (228, -38, 772, 492), stage="2b")
            elif is_slab or is_roman:
                yt_my = 564 if (is_slab and is_bold) else 586
                L("Y", (224, -38, 776, yt_my), stage="2b", join_frac=0.775)
            else:
                L("Y", (228, -38, 772, 586), stage="2b", join_frac=0.758)

    # =========================================================================
    # 2. 「共顶连梁 E‾T 族」LET, GET, YET (Zero-Bump Continuous Shared-Roof!)
    # =========================================================================
    elif w == "LET":
        # 2-sided L enclosure -> kept in BOTH default & ss06!
        E("L", (55, -45, 945, 845), stage=1)
        lx = 228 if (is_slab and is_bold) else (218 if is_roman else (206 if is_seal else 214))
        by = 148 if (is_slab and is_bold) else (128 if is_seal else 132)
        et_rect = _tx_box((lx, by, 938, 845), engine_mode, sx)
        parts.append(_draw_exact_shared_ET(engine_mode, eng, et_rect, weight_boost * curve[2] * 0.96 * in_m, weight_boost * curve[3] * 0.96 * in_m))

    elif w == "GET":
        if ss06:
            # Non-enclosed G | (E‾T): preserves the signature shared-roof E‾T with zero G enclosure!
            g_x1 = 338 if (is_slab and is_bold) else 348
            et_x0 = g_x1 + (42 if (is_slab and is_bold) else 38)
            L("G", (55, -45, g_x1, 845), stage=1)
            et_rect = _tx_box((et_x0, -45, 945, 845), engine_mode, sx)
            parts.append(_draw_exact_shared_ET(engine_mode, eng, et_rect, weight_boost * curve[2] * 0.97, weight_boost * curve[3] * 0.97))
        else:
            E("G", (55, -45, 945, 845), stage=1)
            lx = 230 if (is_slab and is_bold) else (218 if is_roman else (208 if is_seal else 214))
            rx = 774 if (is_slab and is_bold) else (784 if is_roman else (794 if is_seal else 788))
            by = 144 if (is_slab and is_bold) else (126 if is_seal else 130)
            et_rect = _tx_box((lx, by, rx, 800 - by), engine_mode, sx)
            parts.append(_draw_exact_shared_ET(engine_mode, eng, et_rect, weight_boost * curve[2] * 0.94 * in_m, weight_boost * curve[3] * 0.94 * in_m))

    elif w == "YET":
        L("Y", (90, 460, 910, 845), stage=1, mult=0.98)
        et_rect = _tx_box((55, -45, 945, 418), engine_mode, sx)
        parts.append(_draw_exact_shared_ET(engine_mode, eng, et_rect, weight_boost * curve[2], weight_boost * curve[3]))

    # =========================================================================
    # 3. 「篆印穹殿 DO」DO (V1, Seal-only — expands to D|O under ss06!)
    # =========================================================================
    elif w == "DO":
        if ss06 or not is_seal:
            mid_x2 = 480 if is_sym else 508
            L("D", (55, -45, mid_x2, 845), stage="2a")
            L("O", (mid_x2 + 44, -45, 945, 845), stage="2b")
        else:
            full = _tx_box((55, -45, 945, 845), engine_mode, sx)
            parts.append(_draw_seal_monumental_D(eng, full, weight_boost * curve["2a"] * eb))
            L("O", (230, 106, 756, 694), stage="2b", mult=1.02)

    # =========================================================================
    # 4. 「双L族 & 单排 ALL」WILL, WELL, TILL, TELL, TALL, WALL & ALL
    # =========================================================================
    elif w in ("WILL", "TILL"):
        if is_seal:
            w_box = (55, 446, 636, 845)
            L(w[0], w_box, stage=1)
            L("I",  (688, 446, 945, 845), stage=2, ref_boxes=[w_box])
        else:
            w_box = (55, 446, 646, 845)
            L(w[0], w_box, stage=1)
            L("I",  (702, 446, 945, 845), stage=2, ref_boxes=[w_box])
        L("L",  (55, -45, 480, 400), stage=3)
        L("L",  (520, -45, 945, 400), stage=4)

    elif w in ("WELL", "TELL", "TALL", "WALL"):
        split_x = 550 if w[0] == "W" else 486
        L(w[0], (55, 446, split_x, 845), stage=1)
        L(w[1], (split_x + 42, 446, 945, 845), stage=2)
        L("L",  (55, -45, 480, 400), stage=3)
        L("L",  (520, -45, 945, 400), stage=4)

    elif w == "ALL":
        if is_seal:
            # Lock A, L1, L2 to exact identical sw_target (0.0u parity in BOTH lowercase & ALL-CAPS!)
            ba = _tx_box((55, -45, 342, 845), engine_mode, sx)
            bl = _tx_box((400, -45, 650, 845), engine_mode, sx)
            sw_eq = min(
                eng.calc_seal_w(*ba, role="letter", weight_boost=weight_boost * curve[1]),
                eng.calc_seal_w(*bl, role="letter", weight_boost=weight_boost * curve[2]),
            )
            L("A", (55, -45, 342, 845), stage=1, sw_target=sw_eq)
            L("L", (400, -45, 650, 845), stage=2, sw_target=sw_eq)
            L("L", (695, -45, 945, 845), stage=3, sw_target=sw_eq)
        else:
            a_m = {"shu": 1.15, "hei": 1.01, "slab": 1.08, "roman": 0.96}.get(engine_mode, 1.00)
            l_m = {"shu": 0.92, "hei": 0.99, "slab": 0.94, "roman": 0.96}.get(engine_mode, 1.00)
            L("A", (55, -45, 342, 845), stage=1, mult=a_m)
            L("L", (400, -45, 650, 845), stage=2, mult=l_m)
            L("L", (695, -45, 945, 845), stage=3, mult=l_m)

    # =========================================================================
    # 5. 「承托族」ELSE & U-First-Letter Plan B (UPON, UNTO, USED, USER, UNIT)
    # =========================================================================
    elif w == "ELSE":
        L("E", (55, -45, 368, 845), stage=1)
        E("L", (416, -45, 945, 845), stage=2, mult=1.06)
        lx0 = 576 if (is_slab and is_bold) else (566 if (is_roman or is_slab) else 552)
        ly0 = 118 if (is_slab and is_bold) else 98
        L("S", (lx0, 466, 938, 845), stage=3, mult=in_m)
        L("E", (lx0, ly0, 938, 424), stage=4, mult=in_m)

    elif w in ("UPON", "UNTO", "USED", "USER", "UNIT"):
        c2, c3, c4 = w[1], w[2], w[3]
        if ss04 or ss06:
            L("U", (55, 423, 480, 845), stage=1)
            L(c2,  (520, 423, 945, 845), stage=2)
            L(c3,  (55, -45, 480, 377), stage=3)
            L(c4,  (520, -45, 945, 377), stage=4)
        else:
            E("U", (55, -45, 945, 845), stage=1)
            ux = 232 if (is_slab and is_bold) else (226 if (is_roman or is_slab) else 214)
            uy = 134 if (is_slab and is_bold) else 114
            L(c2, (ux, 482, 1000 - ux, 825), stage=2, mult=in_m)
            if c3 == "I":
                if is_seal:
                    t_box = (ux + 208, uy, 1000 - ux, 440)
                    L("I", (ux, uy, ux + 170, 440), stage=3, mult=in_m, ref_boxes=[t_box])
                    L(c4,  t_box, stage=4, mult=in_m)
                else:
                    t_box = (ux + 186, uy, 1000 - ux, 440)
                    L("I", (ux, uy, ux + 148, 440), stage=3, mult=in_m, ref_boxes=[t_box])
                    L(c4,  t_box, stage=4, mult=in_m)
            else:
                L(c3, (ux, uy, 482, 440), stage=3, mult=in_m)
                L(c4, (518, uy, 1000 - ux, 440), stage=4, mult=in_m)

    # =========================================================================
    # 6. 「悬铃 / 晶面 / 亼盖」TO, VIA, AT, AS, AN (ZERO touching!)
    # =========================================================================
    elif w == "TO":
        t_m = 1.00 if is_seal else 1.06
        L("T", (55, 514, 945, 845), stage="2a", mult=t_m, keystone=False)
        L("O", (175, -45, 825, 466), stage="2b")

    elif w == "VIA":
        if is_seal:
            v_box = (95, 492, 875, 845)
            a_box = (385, -45, 932, 482)
            L("V", v_box, stage=1)
            L("I", (64, -45, 294, 512), stage=2, ref_boxes=[v_box, a_box])
            L("A", a_box, stage=3)
        else:
            v_box = (92, 502, 868, 845)
            a_box = (426, -45, 942, 492)
            L("V", v_box, stage=1)
            L("I", (74, -45, 268, 496), stage=2, ref_boxes=[v_box, a_box])
            L("A", a_box, stage=3)

    elif w in ("AT", "AS", "AN"):
        ch2 = w[1]
        if is_seal:
            if w == "AT" or ss06:
                L("A", (85, 492, 915, 845), stage="2a", bar_frac=0.40)
                L(ch2, (135, -45, 865, 412), stage="2b")
            else:
                L("A", (55, -45, 945, 845), stage="2a", bar_frac=0.68)
                L(ch2, (218, -45, 782, 424), stage="2b")
        else:
            L("A", (55, 378, 945, 845), stage="2a", bar_frac=0.45, keystone=True)
            if w == "AT":
                pad = 40 if (is_slab and is_bold) else 26
                top_c = 368 if (is_slab and is_bold) else 380
                L("T", (252 + pad, -45, 748 - pad, top_c), stage="2b")
            else:
                pad = 36 if (is_slab and is_bold) else 20
                top_c = 374 if (is_slab and is_bold) else 390
                L(ch2, (246 + pad, -45, 754 - pad, top_c), stage="2b")

    # =========================================================================
    # 7. 「对称三栏 / 统一代词 / 单人旁」DID, EYE, WE, HIM, HIS, ITS, INTO, IDEA, ITEM, IN/IS/IT/IF
    # =========================================================================
    elif w == "DID":
        if is_seal:
            d1_box = (55, -45, 358, 845)
            L("D", d1_box, stage=1)
            L("I", (400, -45, 600, 845), stage=2, ref_boxes=[d1_box])
            L("D", (642, -45, 945, 845), stage=3)
        else:
            d1_box = (55, -45, 366, 845)
            L("D", d1_box, stage=1)
            L("I", (412, -45, 588, 845), stage=2, ref_boxes=[d1_box])
            L("D", (634, -45, 945, 845), stage=3)

    elif w == "EYE":
        L("E", (55, -45, 322, 845), stage=1)
        L("Y", (360, -45, 628, 845), stage=2)
        L("E", (678, -45, 945, 845), stage=3)

    elif w == "WE":
        w_m = 1.00 if is_seal else 0.96
        e_m = 1.00 if is_seal else 1.04
        L("W", (55, -45, 534, 845), stage="2a", mult=w_m)
        L("E", (582, -45, 945, 845), stage="2b", mult=e_m)

    elif w in ("IN", "IS", "IT", "IF"):
        if is_seal:
            r_box = (348, -45, 945, 845)
            L("I", (55, -45, 292, 845), stage="2a", ref_boxes=[r_box])
            L(w[1], r_box, stage="2b")
        else:
            r_box = (332, -45, 945, 845)
            L("I", (62, -45, 268, 845), stage="2a", ref_boxes=[r_box])
            L(w[1], r_box, stage="2b")

    elif w == "ITS":
        if is_seal:
            t_box = (348, 424, 945, 845)
            L("I", (55, -45, 292, 845), stage=1, ref_boxes=[t_box])
            L("T", t_box, stage=2)
            L("S", (348, -45, 945, 380), stage=3)
        else:
            t_box = (332, 424, 945, 845)
            L("I", (62, -45, 268, 845), stage=1, ref_boxes=[t_box])
            L("T", t_box, stage=2)
            L("S", (332, -45, 945, 380), stage=3)

    elif w in ("INTO", "IDEA", "ITEM"):
        if is_seal:
            t_box = (348, 424, 945, 845)
            b_box = (348, -45, 626, 380)
            L("I",  (55, -45, 292, 845), stage=1, ref_boxes=[t_box, b_box])
            L(w[1], t_box, stage=2)
            L(w[2], b_box, stage=3)
            L(w[3], (666, -45, 945, 380), stage=4)
        else:
            t_box = (332, 424, 945, 845)
            b_box = (332, -45, 618, 380)
            L("I",  (62, -45, 268, 845), stage=1, ref_boxes=[t_box, b_box])
            L(w[1], t_box, stage=2)
            L(w[2], b_box, stage=3)
            L(w[3], (658, -45, 945, 380), stage=4)

    elif w in ("HIM", "HIS"):
        if ss06:
            # Clean 3-column H | I | M / H | I | S (Rule 1A!)
            if is_seal:
                h_box = (55, -45, 358, 845)
                L("H", h_box, stage=1)
                L("I", (400, -45, 600, 845), stage=2, ref_boxes=[h_box])
                L(w[2], (642, -45, 945, 845), stage=3)
            else:
                h_box = (55, -45, 366, 845)
                L("H", h_box, stage=1)
                L("I", (412, -45, 588, 845), stage=2, ref_boxes=[h_box])
                L(w[2], (634, -45, 945, 845), stage=3)
        else:
            E("H", (55, -45, 945, 845), stage=1)
            if is_seal:
                m_box = (434, -38, 778, 560)
                L("I", (222, -38, 400, 560), stage=2, mult=in_m, ref_boxes=[m_box])
                L(w[2], m_box, stage=3, mult=in_m)
            else:
                if is_roman:
                    hx0, hy0, hx1, hy1 = 238, -28, 762, 558
                elif is_slab:
                    hx0, hy0, hx1, hy1 = 228, -32, 772, 554
                else:
                    hx0, hy0, hx1, hy1 = 222, -38, 778, 560
                hi_w = max(136.0, (hx1 - hx0) * 0.285)
                m_box = (hx0 + 4 + hi_w + 34, hy0, hx1, hy1)
                L("I", (hx0 + 4, hy0, hx0 + 4 + hi_w, hy1), stage=2, mult=in_m, ref_boxes=[m_box])
                L(w[2], m_box, stage=3, mult=in_m)

    else:
        raise ValueError(f"Unknown bespoke word: {word}")

    return union_paths(parts)
