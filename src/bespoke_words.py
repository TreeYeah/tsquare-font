"""
Tsquare v8.2 — Master Architectural Bespoke Function & Common Words (高频词大师构字引擎).

Curated & finalized 40 bespoke compositions across all 5 families (Press / Metric / Slab / Roman / Seal, Regular & Bold):
  1. 「高亭门框族 & 大檐 THE」THE (Plan B: grand full-width T roof + H|E), WHO, WHY, WHOM, HE, HI, SHE, ME, MY (parallel chevron!)
  2. 「双L族 & 单排 ALL」WILL, WELL, TILL, TELL, TALL, WALL (side-by-side L|L base) & ALL (single-row A|L|L)
  3. 「承托族」UPON, UNTO, USED, USER, UNIT (Plan-B airy U[X/YZ], ss04-aware!) & ELSE (E|L[S/E])
  4. 「悬铃 / 晶面 / 亼盖」TO, VIA, AT, AS, AN (zero-touch generous clearance!)
  5. 「对称三庭 / 统一代词 / 单人旁」DID, EYE, WE, HIM, HIS, ITS, INTO, IDEA, ITEM, IN, IS, IT, IF
"""

from __future__ import annotations
import skia
from stroke_engine import union_paths

_DNA = {
    "shu":   {"S_CJK": 0.934, "sx_fam": 1.000, "enc_boost": 1.03},
    "hei":   {"S_CJK": 0.962, "sx_fam": 1.000, "enc_boost": 1.00},
    "slab":  {"S_CJK": 0.950, "sx_fam": 1.000, "enc_boost": 1.00},
    "roman": {"S_CJK": 0.946, "sx_fam": 0.974, "enc_boost": 1.00},
    "pixel": {"S_CJK": 0.944, "sx_fam": 1.000, "enc_boost": 1.00},
    "seal":  {"S_CJK": 0.972, "sx_fam": 1.000, "enc_boost": 1.02},
}

_CY_CJK = 368.0

# Final Locked 40 Bespoke Master Words (strictly keeping OF, ON, ALSO, BUT, THUS, SUCH, JUST, SURE, SUN, RUN, THIS/THAT/THEY/THEM/THEN/THAN/WHAT/WHEN/WHERE/WERE/WITH at v8.1!)
BESPOKE_WORDS_4 = [
    "WHOM",
    "WILL", "WELL", "TILL", "TELL", "TALL", "WALL",
    "ELSE", "UPON", "UNTO", "USED", "USER", "UNIT",
    "INTO", "IDEA", "ITEM",
]
BESPOKE_WORDS_3 = [
    "THE", "SHE", "WHO", "WHY", "ALL",
    "DID", "EYE", "VIA",
    "HIM", "HIS", "ITS",
]
BESPOKE_WORDS_2 = [
    "HE", "HI", "ME", "MY",
    "TO", "WE",
    "AT", "AS", "AN",
    "IN", "IS", "IT", "IF",
]
ALL_BESPOKE_WORDS = BESPOKE_WORDS_4 + BESPOKE_WORDS_3 + BESPOKE_WORDS_2

# Words using U-cradle enclosure that cleanly expand when `ss04` (Non-Enclosed O & U) is enabled!
SS04_EXPAND_WORDS = {"UPON", "UNTO", "USED", "USER", "UNIT"}

# Gate-arch W / H[x] words reserved exclusively for Tsquare Seal (Press/Metric/Slab/Roman keep classic separated W / HO, W / HY, W / HOM!)
SEAL_ONLY_BESPOKE = {"WHO", "WHY", "WHOM"}


def get_bespoke_words(engine_mode: str = "shu") -> tuple[list[str], list[str], list[str]]:
    if engine_mode == "seal":
        return list(BESPOKE_WORDS_4), list(BESPOKE_WORDS_3), list(BESPOKE_WORDS_2)
    return (
        [w for w in BESPOKE_WORDS_4 if w not in SEAL_ONLY_BESPOKE],
        [w for w in BESPOKE_WORDS_3 if w not in SEAL_ONLY_BESPOKE],
        [w for w in BESPOKE_WORDS_2 if w not in SEAL_ONLY_BESPOKE],
    )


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


def draw_bespoke_word(
    word: str,
    engine_mode: str,
    eng,
    weight_boost: float = 1.0,
    role: str = "uni",
    sx: float = 1.0,
    ss04: bool = False,
) -> skia.Path:
    """Compose a true architectural whole-word bespoke glyph in the exact stroke DNA of `eng`."""
    w = word.upper()
    curve = _get_curve(engine_mode, role, weight_boost)
    eb = _DNA[engine_mode]["enc_boost"]
    is_seal = (engine_mode == "seal")
    is_roman = (engine_mode == "roman")
    is_slab = (engine_mode == "slab")
    is_bold = (weight_boost > 1.08)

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

    def _seal_sw(box, stage=2) -> float:
        rect = _tx_box(box, engine_mode, sx)
        return eng.calc_seal_w(*rect, role="letter", weight_boost=weight_boost * curve[stage])

    def E(ch: str, box, stage=1, mult=1.0, bar_frac=None):
        wm = weight_boost * curve[stage] * eb * mult
        rect = _tx_box(box, engine_mode, sx)
        parts.append(eng.draw_enclosure(ch, frame=rect, weight_boost=wm, bar_frac=bar_frac))

    # =========================================================================
    # 1. 「大檐 THE & 高亭门框族」THE (Plan B), WHO/WHY/WHOM (Seal-only Opt-1!), HE, HI, SHE, ME, MY
    # =========================================================================
    if w == "THE":
        # User-chosen Plan B: Commanding 100%-full-width tall T roof over crisp balanced open H | E!
        L("T", (55, 510, 945, 845), stage=1)
        L("H", (84, -45, 480, 468), stage=2)
        L("E", (520, -45, 916, 468), stage=3)

    elif w in ("WHO", "WHY"):
        # User-chosen Option 1 (Seal-only): W cleanly above H, H-bar raised to 0.845 -> exact 1:1 equal gap (92u == 92u)!
        L("W", (82, 548, 918, 845), stage=1)
        E("H", (64, -45, 936, 514), stage=2, bar_frac=0.845)
        hi_x = 248 if (is_roman or is_slab) else 228
        hi_top = 310 if is_seal else (284 if (is_slab and is_bold) else (294 if (is_roman or is_slab) else 302))
        L(w[2], (hi_x, -42, 1000 - hi_x, hi_top), stage=3)

    elif w == "WHOM":
        # User-chosen Option 1 (Seal-only): W cleanly above H[OM], H-bar at 0.845 -> exact 1:1 equal gap (92u == 92u)!
        L("W", (82, 548, 918, 845), stage=1)
        E("H", (64, -45, 936, 514), stage=2, bar_frac=0.845)
        hi_top = 310 if is_seal else (284 if (is_slab and is_bold) else (294 if (is_roman or is_slab) else 302))
        hi_x = 236 if (is_roman or is_slab) else 220
        L("O", (hi_x, -42, 484, hi_top), stage=3)
        L("M", (516, -42, 1000 - hi_x, hi_top), stage=4)

    elif w in ("HE", "HI"):
        E("H", (55, -45, 945, 845), stage="2a")
        if is_seal and w == "HI":
            wb_i = 1.0 + (weight_boost * curve["2b"] - 1.0) * 0.60
            L("I", (325, -38, 675, 560), stage="2b", sw_target=56.0 * wb_i)
        else:
            hi_x = 345 if w == "HI" else (246 if (is_roman or is_slab) else 228)
            hi_top = 560 if is_seal else (512 if (is_slab and is_bold) else (528 if (is_roman or is_slab) else 544))
            L(w[1], (hi_x, -38, 1000 - hi_x, hi_top), stage="2b")

    elif w == "SHE":
        L("S", (55, -45, 386, 845), stage=1)
        E("H", (432, -45, 945, 845), stage=2)
        inset = 138 if (is_slab and is_bold) else (128 if (is_roman or is_slab) else 118)
        top_e = 560 if is_seal else (510 if (is_slab and is_bold) else (524 if (is_roman or is_slab) else 542))
        L("E", (432 + inset, -40, 945 - inset, top_e), stage=3)

    elif w == "ME":
        E("M", (55, -45, 945, 845), stage="2a")
        mi_x = 246 if (is_roman or is_slab) else 228
        mi_top = 492 if is_seal else (518 if (is_slab and is_bold) else (532 if (is_roman or is_slab) else 546))
        L("E", (mi_x, -38, 1000 - mi_x, mi_top), stage="2b")

    elif w == "MY":
        # Parallel-Chevron Masterpiece: Y's V-fork angle matches M's outer V-valley slope to <1° in all 4 Latin families!
        E("M", (55, -45, 945, 845), stage="2a")
        if is_seal:
            L("Y", (228, -38, 772, 492), stage="2b")
        elif is_slab or is_roman:
            yt_my = 564 if (is_slab and is_bold) else 586
            L("Y", (224, -38, 776, yt_my), stage="2b", join_frac=0.775)
        else:
            L("Y", (228, -38, 772, 586), stage="2b", join_frac=0.758)

    # =========================================================================
    # 2. 「双L族 & 单排 ALL」WILL, WELL, TILL, TELL, TALL, WALL & ALL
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
        # Equal stroke weight across A | L | L + balanced optical gap (58u A<->L1 vs 45u L1<->L2)
        a_m = 0.95 if is_seal else 0.92
        l_m = 1.02 if is_seal else 1.06
        L("A", (55, -45, 342, 845), stage=1, mult=a_m)
        L("L", (400, -45, 650, 845), stage=2, mult=l_m)
        L("L", (695, -45, 945, 845), stage=3, mult=l_m)

    # =========================================================================
    # 3. 「承托族」ELSE & U-First-Letter Plan B (UPON, UNTO, USED, USER, UNIT)
    # =========================================================================
    elif w == "ELSE":
        L("E", (55, -45, 368, 845), stage=1)
        E("L", (416, -45, 945, 845), stage=2)
        lx0 = 576 if (is_slab and is_bold) else (566 if (is_roman or is_slab) else 552)
        ly0 = 118 if (is_slab and is_bold) else 98
        L("S", (lx0, 466, 938, 845), stage=3)
        L("E", (lx0, ly0, 938, 424), stage=4)

    elif w in ("UPON", "UNTO", "USED", "USER", "UNIT"):
        c2, c3, c4 = w[1], w[2], w[3]
        if ss04:
            L("U", (55, 423, 480, 845), stage=1)
            L(c2,  (520, 423, 945, 845), stage=2)
            L(c3,  (55, -45, 480, 377), stage=3)
            L(c4,  (520, -45, 945, 377), stage=4)
        else:
            E("U", (55, -45, 945, 845), stage=1)
            ux = 232 if (is_slab and is_bold) else (226 if (is_roman or is_slab) else 214)
            uy = 134 if (is_slab and is_bold) else 114
            L(c2, (ux, 482, 1000 - ux, 825), stage=2)
            if c3 == "I":
                if is_seal:
                    t_box = (ux + 208, uy, 1000 - ux, 440)
                    L("I", (ux, uy, ux + 170, 440), stage=3, ref_boxes=[t_box])
                    L(c4,  t_box, stage=4)
                else:
                    t_box = (ux + 186, uy, 1000 - ux, 440)
                    L("I", (ux, uy, ux + 148, 440), stage=3, ref_boxes=[t_box])
                    L(c4,  t_box, stage=4)
            else:
                L(c3, (ux, uy, 482, 440), stage=3)
                L(c4, (518, uy, 1000 - ux, 440), stage=4)

    # =========================================================================
    # 4. 「悬铃 / 晶面 / 亼盖」TO, VIA, AT, AS, AN (ZERO touching!)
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
            if w == "AT":
                L("A", (85, 492, 915, 845), stage="2a", bar_frac=0.40)
                L("T", (135, -45, 865, 412), stage="2b")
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
    # 5. 「对称三栏 / 统一代词 / 单人旁」DID, EYE, WE, HIM, HIS, ITS, INTO, IDEA, ITEM, IN/IS/IT/IF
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
        E("H", (55, -45, 945, 845), stage=1)
        if is_seal:
            m_box = (434, -38, 778, 560)
            L("I", (222, -38, 400, 560), stage=2, ref_boxes=[m_box])
            L(w[2], m_box, stage=3)
        else:
            if is_roman:
                hx0, hy0, hx1, hy1 = 238, -28, 762, 558
            elif is_slab:
                hx0, hy0, hx1, hy1 = 228, -32, 772, 554
            else:
                hx0, hy0, hx1, hy1 = 222, -38, 778, 560
            hi_w = max(136.0, (hx1 - hx0) * 0.285)
            m_box = (hx0 + 4 + hi_w + 34, hy0, hx1, hy1)
            L("I", (hx0 + 4, hy0, hx0 + 4 + hi_w, hy1), stage=2, ref_boxes=[m_box])
            L(w[2], m_box, stage=3)

    else:
        raise ValueError(f"Unknown bespoke word: {word}")

    return union_paths(parts)
