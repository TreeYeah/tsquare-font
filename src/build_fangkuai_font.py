"""
Tsquare Type System v7.2 — 词方字族 (Word², English Squared.)
Four contrasting, independently engineered OpenType English Square Word families (SIL OFL 1.1):
  1. Tsquare Press  (词方刻本 — Woodblock Calligraphic Serif):     Regular 400 & Bold 700 (.ttf + .woff)
  2. Tsquare Metric (词方尺规 — 18°/14° Chisel-Bevel Sans):        Regular 400 & Bold 700 (.ttf + .woff)
  3. Tsquare Slab   (词方圆衬 — Warm Rounded Woodblock Slab):      Regular 400 & Bold 700 (.ttf + .woff)
  4. Tsquare Roman  (词方刊本 — High-Contrast Didone Serif):       Regular 400 & Bold 700 (.ttf + .woff)

OpenType Modes:
  - Default (ccmp / rclt / liga / calt): Uniform intra-word weight, automatic folding & morpheme/CamelCase splitting
  - ss01: Optional Progressive Intra-Word Weight Decay (heavy leads -> light follows; ALL-CAPS stays bold unless ss03 is on)
  - ss02: Optional Chinese-Grid Tight Spacing (ultra-compact inter-word spacing matching CJK grid)
  - ss03: Optional Uniform Case Weight (disables ALL-CAPS bold emphasis for uniform weight across all letter cases)
  - ss04: Optional Non-Enclosed O & U (disables O outer frame & U bottom cradle, using clean left-right layout)
"""

import argparse
import math
import time
from pathlib import Path
import skia

from fontTools.fontBuilder import FontBuilder
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import newTable
from fontTools.ttLib.tables import otTables

import stroke_engine as shu_eng
import heiti_engine as hei_eng
import slab_engine as slab_eng
import roman_engine as roman_eng

OUT_DIR = Path(__file__).resolve().parent.parent / "fonts" / "ttf"
WOFF_DIR = Path(__file__).resolve().parent.parent / "fonts" / "webfonts"
WOFF_DIR.mkdir(parents=True, exist_ok=True)
OUT_DIR.mkdir(parents=True, exist_ok=True)

ALPHA = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
LOWER = list("abcdefghijklmnopqrstuvwxyz")
DIGITS = list("0123456789")

PUNCT_SPECS = [
    (".", "period"), (",", "comma"), ("!", "exclam"), ("?", "question"),
    ("-", "hyphen"), ("\u2013", "endash"), ("\u2014", "emdash"), ("\u2026", "ellipsis"),
    ("\u00b7", "periodcentered"), ("\u2022", "bullet"), (":", "colon"), (";", "semicolon"),
    ("'", "quotesingle"), ("`", "grave"), ("\u2018", "quoteleft"), ("\u2019", "quoteright"),
    ('"', "quotedbl"), ("\u201c", "quotedblleft"), ("\u201d", "quotedblright"),
    ("(", "parenleft"), (")", "parenright"), ("[", "bracketleft"), ("]", "bracketright"),
    ("{", "braceleft"), ("}", "braceright"), ("/", "slash"), ("\\", "backslash"),
    ("|", "bar"), ("_", "underscore"), ("+", "plus"), ("=", "equal"),
    ("<", "less"), (">", "greater"), ("~", "asciitilde"), ("^", "asciicircum"),
    ("*", "asterisk"), ("$", "dollar"), ("%", "percent"), ("&", "ampersand"),
    ("#", "numbersign"), ("@", "at"),
]

ENC_C = ["C"]
ENC_F = ["F"]
ENC_G = ["G"]
ENC_L = ["L"]
ENC_H = ["H", "M"]
ENC_O = ["O"]
ENC_P = ["P"]
ENC_U = ["U"]
TALL_LEFT = ["B", "D", "E", "I", "J", "K", "N", "P", "Q", "R", "S"]
TOP_CAP = ["A", "T", "V", "W", "X", "Y", "Z"]
A4_LEAD = list(ALPHA)  # All 26 letters (FEEL/PEEL/MEET/HEEL/KEEP/WEEK/DEEP/NEED!)
A4_DOUBLES = list("EADGLMNPRST")  # Excludes O (stacked O/O resembles digit 8) & I
VOWELS = list("AEIOUY")
CONSONANTS = list("BCDFGHJKLMNPQRSTVWXZ")
CONSONANTS_SFX = list("BCDFGHJKLMNPQRSTVWZ")  # Excludes X (/ks/) so TAXATION stays TAX+ATION!

ADV_SQ = 1000
ADV_LCR = 1045
ADV_W6 = 1090
ADV_K = 775
ADV_K_LCR = 820
ADV_K6 = 862
ADV_SPACE = 240
ADV_LINK = 0


def _draw_shu_cjk_punct(ch: str, wb: float) -> tuple[skia.Path, int]:
    if ch == ".":
        p = skia.Path()
        p.addCircle(165, 24, 58 * math.sqrt(wb))
        return p, 330
    elif ch == ",":
        pts = shu_eng.sample_cubic((205, 104), (250, 40), (206, -42), (134, -100), 12)
        scales = [1.16 - 0.86 * (i / (len(pts) - 1)) for i in range(len(pts))]
        return shu_eng.stroke_ribbon(pts, hw=48 * wb, vw=62 * wb, width_scales=scales, cap_start="flat", cap_end="point"), 460
    elif ch == '"':
        p1 = shu_eng.stroke_v(145, 765, 525, 48 * wb, top_serif=True, bot_style="taper")
        p2 = shu_eng.stroke_v(285, 765, 525, 48 * wb, top_serif=True, bot_style="taper")
        return shu_eng.union_paths([p1, p2]), 430
    elif ch == "\u201c":
        p1 = shu_eng.stroke_v(202, 785, 430, 50 * wb, top_serif=False, bot_style="taper")
        p2 = shu_eng.stroke_h(202 - 24 * wb, 785 - 16 * wb, 455, 32 * wb, serif_right=True, slope=0.0)
        return shu_eng.union_paths([p1, p2]), 475
    elif ch == "\u201d":
        p1 = shu_eng.stroke_v(272, 310, -48, 50 * wb, top_serif=True, bot_style="flat")
        p2 = shu_eng.stroke_h(20, -48 + 16 * wb, 272 + 24 * wb, 32 * wb, serif_right=False, slope=0.0)
        return shu_eng.union_paths([p1, p2]), 450
    return shu_eng.draw_punctuation(ch, weight_boost=wb)


def _draw_shu_link(style: str, wb: float) -> skia.Path:
    if style == "none":
        return skia.Path()
    elif style == "flick":
        pts = shu_eng.sample_cubic((-45, 10), (-8, 20), (22, 110), (52, 142), 14)
        scales = [0.22 + 0.72 * math.sin(math.pi * i / (len(pts) - 1)) for i in range(len(pts))]
        return shu_eng.stroke_ribbon(pts, hw=17 * wb, vw=21 * wb, width_scales=scales, cap_start="point", cap_end="point")
    elif style == "undertie":
        pts = shu_eng.sample_cubic((-150, -78), (-48, -118), (58, -118), (160, -78), 16)
        scales = [0.18 + 0.88 * (math.sin(math.pi * i / (len(pts) - 1)) ** 0.85) for i in range(len(pts))]
        return shu_eng.stroke_ribbon(pts, hw=17 * wb, vw=21 * wb, width_scales=scales, cap_start="point", cap_end="point")
    return skia.Path()


def build_v30_slots(engine_mode: str = "shu", weight_boost: float = 1.00):
    specs = {}
    is_hei = engine_mode in ("hei", "slab")

    # DEFAULT = Uniform Intra-Word Weight (clean balanced strokes + symmetric slots)!
    # Optional ss04 = Progressive Intra-Word Weight Decay (heavy leads -> light follows, monotonic across blocks)!
    if is_hei:
        CURVES = {
            "uni":  {"solo": 0.94, "2a": 0.96, "2b": 0.96, 1: 0.97, 2: 0.97, 3: 0.97, 4: 0.97, "nest_l": 0.92},
            "std":  {"solo": 0.90, "2a": 1.00, "2b": 0.75, 1: 1.38, 2: 1.15, 3: 0.94, 4: 0.75, "nest_l": 1.08},
            "lead": {"solo": 1.02, "2a": 1.10, "2b": 0.84, 1: 1.38, 2: 1.16, 3: 0.96, 4: 0.84, "nest_l": 1.08},
            "cont": {"solo": 0.82, "2a": 0.86, "2b": 0.73, 1: 0.86, 2: 0.79, 3: 0.73, 4: 0.68, "nest_l": 0.78},
            "caps": {"solo": 1.46, "2a": 1.54, "2b": 1.54, 1: 1.50, 2: 1.46, 3: 1.44, 4: 1.42, "nest_l": 1.40},
        }
        # Snug Chinese-proportion Enclosure Cavities (建/起/广/区/同/国/尸/凶 — Bold-700 & ALL-CAPS safe, ZERO collision!)
        CAVS = {
            "c": ((222, 102, 918, 698), (222, 102, 1028, 698)),
            "f": ((248, -38, 928, 698), (248, -38, 1038, 698)),
            "g": ((222, 102, 728, 698), (222, 102, 838, 698)),
            "l": ((236, 98, 926, 812),  (236, 98, 1036, 812)),
            "h": ((222, -38, 778, 558), (222, -38, 888, 558)),
            "o": ((222, 106, 778, 694), (222, 106, 888, 694)),
        }
        CAV_U3 = (248, 122, 752, 780)
        CAV_P = (240, -40, 945, 514)
        IN1 = {
            "c": (232, 108, 882, 692),
            "f": (254, -34, 902, 690),
            "g": (232, 108, 732, 692),
            "l": (242, 100, 892, 796),
            "p": (248, -36, 908, 514),
            "u": (256, 126, 744, 772),
        }
    else:
        CURVES = {
            "uni":  {"solo": 0.94, "2a": 0.96, "2b": 0.96, 1: 0.97, 2: 0.97, 3: 0.97, 4: 0.97, "nest_l": 0.92},
            "std":  {"solo": 0.90, "2a": 1.00, "2b": 0.76, 1: 1.36, 2: 1.15, 3: 0.94, 4: 0.76, "nest_l": 1.08},
            "lead": {"solo": 1.02, "2a": 1.10, "2b": 0.85, 1: 1.36, 2: 1.15, 3: 0.96, 4: 0.84, "nest_l": 1.08},
            "cont": {"solo": 0.82, "2a": 0.86, "2b": 0.74, 1: 0.86, 2: 0.80, 3: 0.74, 4: 0.69, "nest_l": 0.78},
            "caps": {"solo": 1.48, "2a": 1.58, "2b": 1.58, 1: 1.52, 2: 1.48, 3: 1.46, 4: 1.44, "nest_l": 1.42},
        }
        # Snug Chinese-proportion Enclosure Cavities (建/起/广/区/同/国/尸/凶 — Bold-700 & ALL-CAPS safe, ZERO collision!)
        CAVS = {
            "c": ((218, 80, 918, 720),  (218, 80, 1028, 720)),
            "f": ((246, -38, 928, 718), (246, -38, 1038, 718)),
            "g": ((218, 80, 724, 720),  (218, 80, 834, 720)),
            "l": ((234, 80, 926, 814),  (234, 80, 1036, 814)),
            "h": ((220, -38, 780, 570), (220, -38, 890, 570)),
            "o": ((220, 88, 780, 712),  (220, 88, 890, 712)),
        }
        CAV_U3 = (248, 106, 752, 780)
        CAV_P = (238, -40, 945, 520)
        IN1 = {
            "c": (228, 86, 882, 714),
            "f": (252, -34, 902, 710),
            "g": (228, 86, 732, 714),
            "l": (240, 82, 892, 798),
            "p": (246, -36, 908, 520),
            "u": (256, 112, 744, 772),
        }

    # Scientific CJK Solid-Box Parity Calibration (国/回/门 benchmark in Noto Sans SC & Noto Serif SC!):
    # Raw box (55,-45,945,845) [890x890, ctr=400] -> isotropic 0.944 scale -> (80,-52,920,788) [840x840, ctr=+368.0]!
    # Matches Noto Sans SC solid-box (W=816, ctr=+357..375) & Noto Serif SC (W=815, ctr=+370) so English
    # NEVER looks oversized next to Chinese characters!
    S_CJK = 0.944
    CY_CJK = 368.0

    def add(name, box, adv, letters=ALPHA, kind="letter", role="std", stage=4, sx=1.0, raw_box=False):
        x0, y0, x1, y1 = box
        if not raw_box:
            y0 = CY_CJK + (y0 - 400.0) * S_CJK
            y1 = CY_CJK + (y1 - 400.0) * S_CJK
            if sx != 1.0:
                x0 = 32.0 + (x0 - 55.0) * (sx * S_CJK)
                x1 = 32.0 + (x1 - 55.0) * (sx * S_CJK)
            else:
                x0 = 500.0 + (x0 - 500.0) * S_CJK
                x1 = 500.0 + (x1 - 500.0) * S_CJK
        wm = weight_boost * CURVES[role][stage]
        specs[name] = (kind, (x0, y0, x1, y1), adv, letters, wm)

    def register_family(sfx: str, role: str, sx: float, adv_sq: int, adv_w6: int, adv_lcr: int):
        add(f"solo{sfx}", (125, -15, 875, 815), adv_sq, role=role, stage="solo", sx=sx)
        if sfx == "":
            # Contractions & Alphanumeric Clitics (I'm, Mike's, you're, I've, I'll, v3.1, 5G, 4K, H2O, e-mail!)
            add("apos_pre", (72, -38, 492, 774), 535, role="uni", stage="solo", raw_box=True)
            add("apos_1",   (32, -38, 432, 774), 480, role="uni", stage="solo", raw_box=True)
            add("l2_ap",    (32, -38, 336, 774), 0,   role="uni", stage="2a",   raw_box=True)
            add("r2_ap",    (364, -38, 646, 774), 690, role="uni", stage="2b",   raw_box=True)
            # Single letter directly paired with digits/hyphens (v3.1, 5G, 4K, 3D, H2O, e-mail): exact Noto digit box!
            add("alnum_1",  (52, -10, 528, 742), 580, role="uni", stage="2a",   raw_box=True)

        is_sym = role in ("caps", "uni")
        mid_x2 = 480 if is_sym else 508
        add(f"l2{sfx}", (55, -45, mid_x2, 845), 0, role=role, stage="2a", sx=sx)
        add(f"r2{sfx}", (mid_x2 + 44, -45, 945, 845), adv_sq, role=role, stage="2b", sx=sx)
        mid_y2 = 422 if is_sym else 402
        add(f"t2{sfx}", (55, mid_y2, 945, 845), 0, role=role, stage="2a", sx=sx)
        add(f"b2{sfx}", (55, -45, 945, mid_y2 - 44), adv_sq, role=role, stage="2b", sx=sx)

        add(f"enc2_cfg{sfx}", (55, -45, 945, 845), 0, letters=ENC_C + ENC_F + ENC_G, kind="enclosure", role=role, stage="2a", sx=sx)
        add(f"enc2_l{sfx}", (55, -45, 945, 845), 0, letters=ENC_L, kind="enclosure", role=role, stage="2a", sx=sx)
        add(f"enc2_p{sfx}", (55, -45, 945, 845), 0, letters=ENC_P, kind="enclosure", role=role, stage="2a", sx=sx)
        add(f"enc2_u{sfx}", (55, -45, 945, 845), 0, letters=ENC_U, kind="enclosure", role=role, stage="2a", sx=sx)
        for pfx, bx in IN1.items():
            add(f"in_{pfx}_1{sfx}", bx, adv_sq, role=role, stage="2b", sx=sx)

        add(f"enc_cfg{sfx}", (55, -45, 945, 845), 0, letters=ENC_C + ENC_F + ENC_G, kind="enclosure", role=role, stage=1, sx=sx)
        add(f"enc_l{sfx}", (55, -45, 945, 845), 0, letters=ENC_L, kind="enclosure", role=role, stage=1, sx=sx)
        add(f"enc_h{sfx}", (55, -45, 945, 845), 0, letters=ENC_H, kind="enclosure", role=role, stage=1, sx=sx)
        add(f"enc_o{sfx}", (55, -45, 945, 845), 0, letters=ENC_O, kind="enclosure", role=role, stage=1, sx=sx)
        add(f"enc_p{sfx}", (55, -45, 945, 845), 0, letters=ENC_P, kind="enclosure", role=role, stage=1, sx=sx)
        add(f"enc_u{sfx}", (55, -45, 945, 845), 0, letters=ENC_U, kind="enclosure", role=role, stage=1, sx=sx)

        add(f"enc6_cfg{sfx}", (55, -45, 1055, 845), 0, letters=ENC_C + ENC_F + ENC_G, kind="enclosure", role=role, stage=1, sx=sx)
        add(f"enc6_l{sfx}", (55, -45, 1055, 845), 0, letters=ENC_L, kind="enclosure", role=role, stage=1, sx=sx)
        add(f"enc6_h{sfx}", (55, -45, 1055, 845), 0, letters=ENC_H, kind="enclosure", role=role, stage=1, sx=sx)
        add(f"enc6_o{sfx}", (55, -45, 1055, 845), 0, letters=ENC_O, kind="enclosure", role=role, stage=1, sx=sx)

        # 3-letter U 凵-cradle inner slots (UP/US use in_u_1; USE/URL/USB use in_u_l/r; 4-6 letter U words use syllable-friendly vertical stacking!)
        ux0, uy0, ux1, uy1 = CAV_U3
        umx_3 = 0.5 * (ux0 + ux1)
        add(f"in_u_l{sfx}", (ux0, uy0, umx_3 - 19.0, uy1), 0, role=role, stage=2, sx=sx)
        add(f"in_u_r{sfx}", (umx_3 + 19.0, uy0, ux1, uy1), adv_sq, role=role, stage=3, sx=sx)

        # 3-letter & 4-letter P 尸/户 half-enclosure inner slots (2-letter uses in_p_1; 5-6 letter P words fall back cleanly to TALL_LEFT!)
        px0, py0, px1, py1 = CAV_P
        pmx = 0.5 * (px0 + px1)
        gp2 = 36.0
        add(f"in_p_l{sfx}", (px0, py0, pmx - gp2 * 0.5, py1), 0, role=role, stage=2, sx=sx)
        add(f"in_p_r{sfx}", (pmx + gp2 * 0.5, py0, px1, py1), adv_sq, role=role, stage=3, sx=sx)
        gp3 = 26.0
        pw3 = (px1 - px0 - 2.0 * gp3) / 3.0
        add(f"in_p_b1{sfx}", (px0, py0, px0 + pw3, py1), 0, role=role, stage=2, sx=sx)
        add(f"in_p_b2{sfx}", (px0 + pw3 + gp3, py0, px0 + 2.0 * pw3 + gp3, py1), 0, role=role, stage=3, sx=sx)
        add(f"in_p_b3{sfx}", (px0 + 2.0 * pw3 + 2.0 * gp3, py0, px1, py1), adv_sq, role=role, stage=4, sx=sx)

        # Nested L-cradle inside F (FLAT/FLOW/FLAG/FLIP) & C (CLAP/CLUE/CLUB/CLAY) — Chinese 匿/匽 double-enclosure!
        fx0, fy0, fx1, fy1 = CAVS["f"][0]
        l_box_f = (fx0 + (18 if is_hei else 10), fy0, fx1, fy1)
        add(f"in_fl_enc{sfx}", l_box_f, 0, letters=["L"], kind="enclosure", role=role, stage="nest_l", sx=sx)
        flx0, fly0 = l_box_f[0] + (146 if is_hei else 140), l_box_f[1] + (152 if is_hei else 124)
        flx1, fly1 = l_box_f[2] - 16, l_box_f[3] - 4
        flmx, flg = 0.5 * (flx0 + flx1), 30.0
        add(f"in_fl_l{sfx}", (flx0, fly0, flmx - flg * 0.5, fly1), 0, role=role, stage=3, sx=sx)
        add(f"in_fl_r{sfx}", (flmx + flg * 0.5, fly0, flx1, fly1), adv_sq, role=role, stage=4, sx=sx)

        cx0, cy0, cx1, cy1 = CAVS["c"][0]
        l_box_c = (cx0 + (14 if is_hei else 10), cy0 + (14 if is_hei else 12), cx1, cy1 - 4)
        add(f"in_cl_enc{sfx}", l_box_c, 0, letters=["L"], kind="enclosure", role=role, stage="nest_l", sx=sx)
        clx0, cly0 = l_box_c[0] + (146 if is_hei else 140), l_box_c[1] + (144 if is_hei else 118)
        clx1, cly1 = l_box_c[2] - 16, l_box_c[3] - 4
        clmx, clg = 0.5 * (clx0 + clx1), 30.0
        add(f"in_cl_l{sfx}", (clx0, cly0, clmx - clg * 0.5, cly1), 0, role=role, stage=3, sx=sx)
        add(f"in_cl_r{sfx}", (clmx + clg * 0.5, cly0, clx1, cly1), adv_sq, role=role, stage=4, sx=sx)

        # Proportional single-row I+X+Y inside wide cavities F/C/L (FIND/FILM/FINE, LIFE/LINE/LIKE, CITY/CITE!)
        for ipfx in ("f", "c", "l"):
            ix0, iy0, ix1, iy1 = CAVS[ipfx][0]
            iW = ix1 - ix0
            ig = 28.0
            iw = max(142.0, iW * 0.215)
            iw2 = (iW - iw - 2.0 * ig) * 0.5
            add(f"in_{ipfx}_i1{sfx}", (ix0, iy0, ix0 + iw, iy1), 0, letters=["I"], role=role, stage=2, sx=sx)
            add(f"in_{ipfx}_i2{sfx}", (ix0 + iw + ig, iy0, ix0 + iw + ig + iw2, iy1), 0, role=role, stage=3, sx=sx)
            add(f"in_{ipfx}_i3{sfx}", (ix0 + iw + 2.0 * ig + iw2, iy0, ix1, iy1), adv_sq, role=role, stage=4, sx=sx)

        for pfx, (cav5, cav6) in CAVS.items():
            x0, y0, x1, y1 = cav5
            mx, my = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
            g = 38
            add(f"in_{pfx}_l{sfx}", (x0, y0, mx - g * 0.5, y1), 0, role=role, stage=2, sx=sx)
            add(f"in_{pfx}_r{sfx}", (mx + g * 0.5, y0, x1, y1), adv_sq, role=role, stage=3, sx=sx)
            add(f"in_{pfx}_t{sfx}", (x0, my + g * 0.5, x1, y1), 0, role=role, stage=2, sx=sx)
            add(f"in_{pfx}_bl{sfx}", (x0, y0, mx - g * 0.5, my - g * 0.5), 0, role=role, stage=3, sx=sx)
            add(f"in_{pfx}_br{sfx}", (mx + g * 0.5, y0, x1, my - g * 0.5), adv_sq, role=role, stage=4, sx=sx)
            add(f"in_{pfx}_tl{sfx}", (x0, my + g * 0.5, mx - g * 0.5, y1), 0, role=role, stage=2, sx=sx)
            add(f"in_{pfx}_tr{sfx}", (mx + g * 0.5, my + g * 0.5, x1, y1), 0, role=role, stage=3, sx=sx)
            if pfx == "f":
                add(f"in_f_b{sfx}", (x0, y0, x1, my - g * 0.5), adv_sq, letters=["M"], role=role, stage=4, sx=sx)

            u0, v0, u1, v1 = cav6
            umx, umy = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
            g6 = 34
            cw3 = (u1 - u0 - 2 * g6) / 3.0
            add(f"in6_{pfx}_tl{sfx}", (u0, umy + g6 * 0.5, umx - g6 * 0.5, v1), 0, role=role, stage=2, sx=sx)
            add(f"in6_{pfx}_tr{sfx}", (umx + g6 * 0.5, umy + g6 * 0.5, u1, v1), 0, role=role, stage=3, sx=sx)
            add(f"in6_{pfx}_b1{sfx}", (u0, v0, u0 + cw3, umy - g6 * 0.5), 0, role=role, stage=4, sx=sx)
            add(f"in6_{pfx}_b2{sfx}", (u0 + cw3 + g6, v0, u0 + 2 * cw3 + g6, umy - g6 * 0.5), 0, role=role, stage=4, sx=sx)
            add(f"in6_{pfx}_b3{sfx}", (u0 + 2 * cw3 + 2 * g6, v0, u1, umy - g6 * 0.5), adv_w6, role=role, stage=4, sx=sx)

        lx1 = 382 if is_sym else 402
        rx0 = lx1 + 44
        rmx5 = 0.5 * (rx0 + 945)
        add(f"lr_l{sfx}", (55, -45, lx1, 845), 0, role=role, stage=1, sx=sx)
        add(f"lr_rt{sfx}", (rx0, 420, 945, 845), 0, role=role, stage=2, sx=sx)
        add(f"lr_rb{sfx}", (rx0, -45, 945, 376), adv_sq, role=role, stage=3, sx=sx)
        add(f"lr_rbl{sfx}", (rx0, -45, rmx5 - 19, 376), 0, role=role, stage=3, sx=sx)
        add(f"lr_rbr{sfx}", (rmx5 + 19, -45, 945, 376), adv_sq, role=role, stage=4, sx=sx)
        add(f"lr_rtl{sfx}", (rx0, 420, rmx5 - 19, 845), 0, role=role, stage=2, sx=sx)
        add(f"lr_rtr{sfx}", (rmx5 + 19, 420, 945, 845), 0, role=role, stage=3, sx=sx)

        rx1_6 = 1055
        rmx6 = 0.5 * (rx0 + rx1_6)
        g6 = 34
        rw3 = (rx1_6 - rx0 - 2 * g6) / 3.0
        add(f"lr6_rtl{sfx}", (rx0, 420, rmx6 - g6 * 0.5, 845), 0, role=role, stage=2, sx=sx)
        add(f"lr6_rtr{sfx}", (rmx6 + g6 * 0.5, 420, rx1_6, 845), 0, role=role, stage=3, sx=sx)
        add(f"lr6_rb1{sfx}", (rx0, -45, rx0 + rw3, 376), 0, role=role, stage=4, sx=sx)
        add(f"lr6_rb2{sfx}", (rx0 + rw3 + g6, -45, rx0 + 2 * rw3 + g6, 376), 0, role=role, stage=4, sx=sx)
        add(f"lr6_rb3{sfx}", (rx0 + 2 * rw3 + 2 * g6, -45, rx1_6, 376), adv_w6, role=role, stage=4, sx=sx)

        # A4: Chinese Left-Center-Right (街/班/辨) for 4-letter non-enclosure X + D/D + Y words (BOOK/DOOR/KEEP/WOOD/WEEK!)
        lx0_lcr, lx1_lcr, lg_lcr = 55.0, 995.0, 40.0
        cw_lcr = (lx1_lcr - lx0_lcr - 2.0 * lg_lcr) / 3.0
        add(f"lcr_l{sfx}",  (lx0_lcr, -45.0, lx0_lcr + cw_lcr, 845.0), 0, letters=A4_LEAD, role=role, stage=1, sx=sx)
        add(f"lcr_mt{sfx}", (lx0_lcr + cw_lcr + lg_lcr, 422.0, lx0_lcr + 2.0 * cw_lcr + lg_lcr, 845.0), 0, letters=A4_DOUBLES, role=role, stage=2, sx=sx)
        add(f"lcr_mb{sfx}", (lx0_lcr + cw_lcr + lg_lcr, -45.0, lx0_lcr + 2.0 * cw_lcr + lg_lcr, 378.0), 0, letters=A4_DOUBLES, role=role, stage=3, sx=sx)
        add(f"lcr_r{sfx}",  (lx0_lcr + 2.0 * cw_lcr + 2.0 * lg_lcr, -45.0, lx1_lcr, 845.0), adv_lcr, role=role, stage=4, sx=sx)

        add(f"tb_t{sfx}", (55, 468, 945, 845), 0, role=role, stage=1, sx=sx)
        add(f"tb_bl{sfx}", (55, -45, 480, 422), 0, role=role, stage=2, sx=sx)
        add(f"tb_br{sfx}", (520, -45, 945, 422), adv_sq, role=role, stage=3, sx=sx)
        add(f"tb_b3l{sfx}", (55, -45, 326, 422), 0, role=role, stage=3, sx=sx)
        add(f"tb_b3m{sfx}", (364, -45, 636, 422), 0, role=role, stage=4, sx=sx)
        add(f"tb_b3r{sfx}", (674, -45, 945, 422), adv_sq, role=role, stage=4, sx=sx)

        t2_split = 480 if is_sym else 538
        add(f"t2l{sfx}", (55, 468, t2_split, 845), 0, role=role, stage=1, sx=sx)
        add(f"t2r{sfx}", (t2_split + 40, 468, 945, 845), 0, role=role, stage=2, sx=sx)

        # True 50/50 equal-height 2x2 grid slots (top H=422, bot H=422, gap=46) for 4-letter U words (UNDO/USER/UNIT/UPON!)
        q2_split = 480 if is_sym else 516
        add(f"q2_tl{sfx}", (55, 423, q2_split, 845), 0, role=role, stage=1, sx=sx)
        add(f"q2_tr{sfx}", (q2_split + 40, 423, 945, 845), 0, role=role, stage=2, sx=sx)
        add(f"q2_bl{sfx}", (55, -45, 480, 377), 0, role=role, stage=3, sx=sx)
        add(f"q2_br{sfx}", (520, -45, 945, 377), adv_sq, role=role, stage=4, sx=sx)

        w3_g = 36
        if is_sym:
            w3 = (1055 - 55 - 2 * w3_g) / 3.0
            add(f"w6_t1{sfx}", (55, 430, 55 + w3, 845), 0, role=role, stage=1, sx=sx)
            add(f"w6_t2{sfx}", (55 + w3 + w3_g, 430, 55 + 2 * w3 + w3_g, 845), 0, role=role, stage=2, sx=sx)
            add(f"w6_t3{sfx}", (55 + 2 * w3 + 2 * w3_g, 430, 1055, 845), 0, role=role, stage=3, sx=sx)
        else:
            t1_end = 55 + 364
            t2_end = t1_end + w3_g + 296
            add(f"w6_t1{sfx}", (55, 430, t1_end, 845), 0, role=role, stage=1, sx=sx)
            add(f"w6_t2{sfx}", (t1_end + w3_g, 430, t2_end, 845), 0, role=role, stage=2, sx=sx)
            add(f"w6_t3{sfx}", (t2_end + w3_g, 430, 1055, 845), 0, role=role, stage=3, sx=sx)
        w3 = (1055 - 55 - 2 * w3_g) / 3.0
        add(f"w6_b1{sfx}", (55, -45, 55 + w3, 384), 0, role=role, stage=4, sx=sx)
        add(f"w6_b2{sfx}", (55 + w3 + w3_g, -45, 55 + 2 * w3 + w3_g, 384), 0, role=role, stage=4, sx=sx)
        add(f"w6_b3{sfx}", (55 + 2 * w3 + 2 * w3_g, -45, 1055, 384), adv_w6, role=role, stage=4, sx=sx)

    # DEFAULT: Uniform Intra-Word Weight (clean balanced strokes + symmetric proportions; preserves bold ALL-CAPS!)
    register_family("",     role="uni",  sx=1.0,  adv_sq=ADV_SQ, adv_w6=ADV_W6, adv_lcr=ADV_LCR)
    register_family("_k1",  role="uni",  sx=0.84, adv_sq=ADV_K,  adv_w6=ADV_K6, adv_lcr=ADV_K_LCR)
    register_family("_k2",  role="uni",  sx=0.84, adv_sq=ADV_K,  adv_w6=ADV_K6, adv_lcr=ADV_K_LCR)
    register_family("_ac",  role="caps", sx=1.0,  adv_sq=1010,   adv_w6=1120,   adv_lcr=1055)
    # Optional Stylistic Set 1 (ss01): Progressive Intra-Word Weight Decay (heavy leads -> light follows!)
    register_family("_d",   role="std",  sx=1.0,  adv_sq=ADV_SQ, adv_w6=ADV_W6, adv_lcr=ADV_LCR)
    register_family("_dk1", role="lead", sx=0.84, adv_sq=ADV_K,  adv_w6=ADV_K6, adv_lcr=ADV_K_LCR)
    register_family("_dk2", role="cont", sx=0.84, adv_sq=ADV_K,  adv_w6=ADV_K6, adv_lcr=ADV_K_LCR)
    return specs


def generate_v30_fea(specs: dict) -> str:
    lines = ["languagesystem DFLT dflt;", "languagesystem latn dflt;", ""]
    lines.append(f"@L = [{' '.join(ALPHA)}];")
    lines.append(f"@LOWER = [{' '.join(LOWER)}];")
    lines.append(f"@DIGITS = [{' '.join('digit_' + d for d in DIGITS)}];")
    lines.append("@ANY_WORD = [@L @LOWER @DIGITS];")
    lines.append("@OPEN_BEFORE = [@L @LOWER @DIGITS parenleft bracketleft];")
    lines.append("@CLOSE_AFTER = [@L @LOWER @DIGITS period comma exclam question semicolon colon ellipsis parenright bracketright];")
    lines.append(f"@AC = [{' '.join(c + '.ac' for c in ALPHA)}];")
    lines.append(f"@V = [{' '.join(VOWELS)}];")
    lines.append(f"@C = [{' '.join(CONSONANTS)}];")
    lines.append(f"@C_SFX = [{' '.join(CONSONANTS_SFX)}];")
    lines.append("@ONS_H = [C S T P W G]; @ONS_L = [B C F G P]; @ONS_R = [B C D F G P T]; @UI = [U I];")
    lines.append(f"@V_AC = [{' '.join(c + '.ac' for c in VOWELS)}];")
    lines.append(f"@C_AC = [{' '.join(c + '.ac' for c in CONSONANTS)}];")
    lines.append(f"@C_SFX_AC = [{' '.join(c + '.ac' for c in CONSONANTS_SFX)}];")
    lines.append("@ONS_H_AC = [C.ac S.ac T.ac P.ac W.ac G.ac]; @ONS_L_AC = [B.ac C.ac F.ac G.ac P.ac]; @ONS_R_AC = [B.ac C.ac D.ac F.ac G.ac P.ac T.ac]; @UI_AC = [U.ac I.ac];")
    lines.append(f"@LK1 = [{' '.join(c + '.lk1' for c in ALPHA)}];")
    lines.append(f"@LK2 = [{' '.join(c + '.lk2' for c in ALPHA)}];")

    for pfx, sfx in [("", ""), ("_AC", ".ac"), ("_LK1", ".lk1"), ("_LK2", ".lk2")]:
        lines.append(f"@ENC_C{pfx} = [C{sfx}]; @ENC_F{pfx} = [F{sfx}]; @ENC_G{pfx} = [G{sfx}]; @ENC_L{pfx} = [L{sfx}];")
        lines.append(f"@ENC_H{pfx} = [H{sfx} M{sfx}]; @ENC_O{pfx} = [O{sfx}]; @ENC_P{pfx} = [P{sfx}]; @ENC_U{pfx} = [U{sfx}];")
        lines.append(f"@TALL_LEFT{pfx} = [{' '.join(c + sfx for c in TALL_LEFT)}];")
        lines.append(f"@TOP_CAP{pfx} = [{' '.join(c + sfx for c in TOP_CAP)}];")
        lines.append(f"@A4_LEAD{pfx} = [{' '.join(c + sfx for c in A4_LEAD)}];")
    lines.append("")

    for sname, (_kind, _rect, _adv, letters, _wm) in specs.items():
        if sname.endswith(("_d", "_dk1", "_dk2")):
            continue
        if sname.endswith("_k1"):
            src = ".lk1"
        elif sname.endswith("_k2"):
            src = ".lk2"
        elif sname.endswith("_ac"):
            src = ".ac"
        else:
            src = ""
        lines.append(f"lookup to_{sname} {{")
        for ch in letters:
            lines.append(f"  sub {ch}{src} by {ch}.{sname};")
        lines.append(f"}} to_{sname};")

    lines.append("lookup mark_ac { sub @L by @AC; } mark_ac;")
    lines.append("lookup mark_lk1 { sub @L by @LK1; } mark_lk1;")
    lines.append("lookup mark_lk2 { sub @L by @LK2; } mark_lk2;")

    lines.append("lookup add_link_lower {")
    for ch in LOWER:
        lines.append(f"  sub {ch} by {ch} _LINK_;")
    lines.append("} add_link_lower;")

    lines.append("lookup add_link_after {")
    for ch in ALPHA:
        lines.append(f"  sub {ch} by {ch} _LINK_;")
    lines.append("} add_link_after;")

    lines.append("lookup add_link_after_ac {")
    for ch in ALPHA:
        lines.append(f"  sub {ch}.ac by {ch}.ac _LINK_;")
    lines.append("} add_link_after_ac;")
    lines.append("")

    # =====================================================================
    # TOP-LEVEL LOOKUPS (EXACT OPENTYPE EXECUTION ORDER!)
    # =====================================================================
    calt_refs = []

    # 1. Context-smart punctuation: ASCII straight quotes `"..."` auto-pair to `「...」`, decimal dots `3.0` stay solid!
    lines.append("lookup smart_quotes {")
    lines.append("  sub quotedbl' @OPEN_BEFORE by quotedblleft;")
    lines.append("  sub @CLOSE_AFTER quotedbl' by quotedblright;")
    lines.append("} smart_quotes;")

    lines.append("lookup decimal_dot {")
    lines.append("  sub @DIGITS period' @DIGITS by period.west;")
    lines.append("} decimal_dot;")

    # 2. Automatic CamelCase splitting (`GitHub`, `OpenType`, `ChatGPT`, `JavaScript`, `DeepMind`, `FangKuai`)
    lines.append("lookup split_camelcase {")
    lines.append("  sub @LOWER' lookup add_link_lower @L;")
    lines.append("} split_camelcase;")
    calt_refs.extend(["smart_quotes", "decimal_dot", "split_camelcase"])

    # 3. ALL-CAPS detection & lowercase normalization
    lines.append("lookup detect_allcaps_seed {")
    lines.append("  ignore sub @LOWER @L';")
    lines.append("  ignore sub @L' @LOWER;")
    lines.append("  sub @L' lookup mark_ac @L' lookup mark_ac;")
    lines.append("} detect_allcaps_seed;")
    lines.append("lookup detect_allcaps_grow {")
    lines.append("  ignore sub @AC @L' @LOWER;")
    lines.append("  sub @AC @L' lookup mark_ac;")
    lines.append("} detect_allcaps_grow;")

    lines.append("lookup norm_case {")
    lines.append("  sub @LOWER by @L;")
    lines.append("} norm_case;")
    calt_refs.extend(["detect_allcaps_seed", "detect_allcaps_grow", "norm_case"])

    # 4. Priority 1 (Morphemes/Compounds) + Priority 2 (Strictly Front-Light General Chunker!)
    def emit_splits(ac_mode: bool = False):
        tag = "_ac" if ac_mode else ""
        ar = "@AC" if ac_mode else "@L"
        ins = "add_link_after_ac" if ac_mode else "add_link_after"
        cf = (lambda c: f"{c}.ac") if ac_mode else (lambda c: c)

        lines.append(f"lookup split_exact{tag} {{")
        for left, right in [
            # Core high-frequency English & tech compounds (72 exact splits)
            ("TO", "GETHER"), ("AN", "OTHER"), ("BE", "CAUSE"), ("BE", "TWEEN"),
            ("BE", "COMES"), ("BE", "LIEVE"), ("BE", "LIEVED"), ("NO", "THING"),
            ("NO", "WHERE"), ("ANY", "THING"), ("ANY", "ONE"), ("ANY", "WHERE"),
            ("HOW", "EVER"), ("WHAT", "EVER"), ("WHEN", "EVER"), ("FOR", "EVER"),
            ("DAY", "LIGHT"), ("SUN", "LIGHT"), ("SUN", "SHINE"), ("OPEN", "TYPE"),
            ("TYPE", "FACE"), ("SOFT", "WARE"), ("HARD", "WARE"), ("NET", "WORK"),
            ("KEY", "BOARD"), ("DATA", "BASE"), ("MEAN", "WHILE"), ("MID", "NIGHT"),
            ("OUT", "SIDE"), ("YOUR", "SELF"), ("THEM", "SELVES"), ("TS", "QUARE"),
            ("EVERY", "ONE"), ("EVERY", "THING"), ("EVERY", "WHERE"), ("EVERY", "DAY"),
            ("SOME", "ONE"), ("SOME", "THING"), ("SOME", "WHERE"), ("SOME", "TIMES"),
            ("SOME", "HOW"), ("SOME", "WHAT"), ("WITH", "OUT"), ("AL", "THOUGH"),
            ("AL", "READY"), ("TO", "WARDS"), ("FOR", "WARD"), ("BACK", "WARD"),
            ("DOWN", "LOAD"), ("WEB", "SITE"), ("HOME", "PAGE"), ("PASS", "WORD"),
            ("USER", "NAME"), ("NOTE", "BOOK"), ("TEXT", "BOOK"), ("HAND", "BOOK"),
            ("WORK", "FLOW"), ("TIME", "LINE"), ("DEAD", "LINE"), ("LIFE", "TIME"),
            ("BIRTH", "DAY"), ("WEEK", "END"), ("AIR", "PORT"), ("AIR", "PLANE"),
            ("AIR", "LINE"), ("RAIN", "BOW"), ("SUN", "RISE"), ("BED", "ROOM"),
            ("CLASS", "ROOM"), ("BATH", "ROOM"), ("FRAME", "WORK"), ("PLAY", "GROUND"),
            ("BACK", "GROUND"), ("FORE", "GROUND"), ("HIGH", "LIGHT"), ("SPOT", "LIGHT"),
            ("HEAD", "LINE"), ("GUIDE", "LINE"), ("FOOT", "PRINT"), ("BLUE", "PRINT"),
            ("SCREEN", "SHOT"), ("SMART", "PHONE"), ("WATER", "FALL"), ("LAND", "SCAPE"),
            ("MASTER", "PIECE"), ("BLOCK", "CHAIN"), ("BENCH", "MARK"), ("STREAM", "LINE"),
            ("LAN", "GUAGE"), ("ALGO", "RITHM"), ("ARCHI", "TECT"), ("DEVEL", "OPER"),
            ("PARA", "GRAPH"), ("TYPO", "GRAPHY"), ("CALLI", "GRAPHY"), ("PHOTO", "GRAPHY"),
            ("SYM", "PHONY"), ("KNOW", "LEDGE"), ("TECH", "NOLOGY"), ("BIO", "LOGY"),
            ("STAR", "DUST"), ("INFO", "GRAPH"), ("SUG", "GEST"), ("RE", "QUEST"), ("HAR", "VEST"),
            ("VEGE", "TABLE"), ("WHO", "EVER"), ("BI", "CYCLE"), ("RE", "CYCLE"), ("EM", "PATHY"),
        ]:
            lp = [cf(x) for x in left[:-1]]
            ls = (" ".join(lp) + " " if lp else "") + f"{cf(left[-1])}'"
            rs = " ".join(cf(x) for x in right)
            lines.append(f"  ignore sub {ar} {ls} {rs};")
            lines.append(f"  ignore sub {ls} {rs} {ar};")
            lines.append(f"  sub {ls} lookup {ins} {rs};")
        lines.append(f"}} split_exact{tag};")

        lines.append(f"lookup split_pfx6{tag} {{")
        lines.append(f"  ignore sub {cf('C')} {cf('O')} {cf('N')} {cf('T')} {cf('R')} {cf('A')}' {cf('C')} {cf('T')};")
        lines.append(f"  ignore sub {cf('C')} {cf('O')} {cf('N')} {cf('T')} {cf('R')} {cf('A')}' {cf('R')} {cf('Y')};")
        for pfx in [
            "CONTRA", "CIRCUM", "HETERO", "PSEUDO", "STEREO", "TECHNO", "CRYPTO",
            "THERMO", "PSYCHO", "CARDIO", "PHARMA", "PHYSIO", "DOUBLE", "TRIPLE",
            "SYSTEM",
        ]:
            ps = " ".join(cf(x) for x in pfx[:5]) + f" {cf(pfx[5])}'"
            lines.append(f"  ignore sub {ar} {ps} {ar} {ar};")
            lines.append(f"  sub {ps} lookup {ins} {ar} {ar};")
        lines.append(f"}} split_pfx6{tag};")

        lines.append(f"lookup split_pfx5{tag} {{")
        lines.append(f"  ignore sub {cf('E')} {cf('X')} {cf('T')} {cf('R')} {cf('A')}' {cf('C')} {cf('T')};")
        for pfx in [
            "UNDER", "INTER", "SUPER", "TRANS", "MULTI", "AFTER", "EVERY", "THERE", "WHERE",
            "WATER", "WORLD", "LIGHT", "NIGHT", "HEART", "BLACK", "WHITE", "TEACH",
            "MICRO", "MACRO", "CYBER", "HYPER", "ULTRA", "EXTRA", "INFRA", "INTRA",
            "INTRO", "MILLI", "CENTI", "ARCHI", "GRASS",
            "RETRO", "PROTO", "HYDRO", "ASTRO", "NEURO", "AUDIO", "VIDEO", "RADIO",
            "PHOTO", "SOCIO", "QUASI", "CROSS", "GRAND", "SOUND", "CLOUD", "SPACE",
            "POWER", "SHORT", "SMART", "FRONT", "GREEN", "HOUSE", "PAPER", "PRINT",
            "STONE", "STORY", "STYLE", "TABLE", "THINK", "TOUCH", "TRACK", "TRAIN",
            "VOICE", "WATCH", "WHEEL", "WRITE", "EARTH", "FIELD", "FIRST", "FLASH",
            "BRAIN", "COLOR", "CRAFT", "DREAM", "FRAME", "MUSIC", "PAINT", "PHONE",
            "POINT", "PRESS", "SHAPE", "SHEET", "SHIFT", "SIGHT", "SKILL", "SLEEP",
            "SLIDE", "SPARK", "SPEED", "SPORT", "STUDY", "YOUTH",
        ]:
            ps = " ".join(cf(x) for x in pfx[:4]) + f" {cf(pfx[4])}'"
            lines.append(f"  ignore sub {ar} {ps} {ar} {ar};")
            lines.append(f"  sub {ps} lookup {ins} {ar} {ar};")
        lines.append(f"}} split_pfx5{tag};")

        lines.append(f"lookup split_pfx4{tag} {{")
        lines.append(f"  ignore sub {cf('M')} {cf('I')} {cf('N')} {cf('I')}' {cf('S')} {cf('T')};")
        lines.append(f"  ignore sub {cf('P')} {cf('L')} {cf('A')} {cf('N')}' {cf('E')} {cf('T')};")
        lines.append(f"  ignore sub {cf('P')} {cf('O')} {cf('R')} {cf('T')}' {cf('U')} {cf('G')};")
        lines.append(f"  ignore sub {cf('P')} {cf('A')} {cf('R')} {cf('A')}' {cf('L')} {cf('L')};")
        lines.append(f"  ignore sub {cf('A')} {cf('N')} {cf('T')} {cf('E')}' {cf('N')} {cf('N')};")
        lines.append(f"  ignore sub {cf('A')} {cf('R')} {cf('C')} {cf('H')}' {cf('A')} {cf('E')} {cf('O')};")
        for pfx in [
            "OVER", "ANTI", "AUTO", "SELF", "SEMI", "TELE", "SOME", "WITH",
            "MOON", "BOOK", "HAND", "HOME", "TIME", "WORK", "LIFE", "LOVE", "MIND",
            "FIRE", "SNOW", "KNOW", "META", "MEGA", "NANO", "MINI", "MONO", "POLY",
            "KILO", "GIGA", "TERA", "DECI",
            "OMNI", "PARA", "PERI", "POST", "ANTE", "ARCH", "EURO", "TECH", "DATA",
            "CODE", "BYTE", "PLAY", "NEWS", "LAND", "BACK", "DOWN", "HIGH", "LONG", "FREE",
            "FULL", "GOOD", "HALF", "HARD", "SOFT", "HEAD", "FOOT", "FACE", "LINE", "LINK",
            "LOCK", "NOTE", "OPEN", "PAGE", "PART", "PATH", "PLAN", "PORT",
            "RAIN", "ROAD", "ROOM", "RULE", "SAFE", "SAND", "SEED", "SHIP", "SHOP", "SHOW",
            "SIDE", "SIGN", "SITE", "STEP", "STOP", "BLUE", "GOLD", "DARK", "DEEP", "FAST",
            "WILD", "WOOD", "WORD", "TYPE", "FONT", "TEXT", "VIEW", "WAVE", "WIRE", "ZERO",
            "TRUE", "PURE", "REAL", "WIDE", "FLOW", "GAME", "GRID", "MODE", "NAME", "NODE",
            "TEAM", "TOOL", "TOWN", "TREE", "USER", "WALL", "YEAR",
        ]:
            ps = " ".join(cf(x) for x in pfx[:3]) + f" {cf(pfx[3])}'"
            lines.append(f"  ignore sub {ar} {ps} {ar} {ar} {ar};")
            lines.append(f"  sub {ps} lookup {ins} {ar} {ar} {ar};")
        lines.append(f"}} split_pfx4{tag};")

        av = "@V_AC" if ac_mode else "@V"
        ac = "@C_AC" if ac_mode else "@C"
        csfx = "@C_SFX_AC" if ac_mode else "@C_SFX"

        lines.append(f"lookup split_sfx6{tag} {{")
        for sfx in [
            "BILITY", "GRAPHY", "PHOBIA", "SPHERE", "METRIC", "SCRIPT", "STREAM",
            "SCREEN", "BRIDGE", "MASTER", "SYSTEM", "ENGINE", "THEORY", "MENTAL",
            "STRUCT", "NATIVE",
        ]:
            sp = " ".join(cf(x) for x in sfx)
            lines.append(f"  ignore sub {ar} {ar} {ar}' {sp} {ar};")
            lines.append(f"  sub {ar} {ar} {ar}' lookup {ins} {sp};")
        # Phonological 6-letter consonant-onset Latin suffixes (9+ letters): INNO+VATION, IMAGI+NATION, EDU+CATION, EVO+LUTION, TRA+DITION!
        for tail in ("ATION", "ITION", "UTION"):
            sp = f"{csfx} " + " ".join(cf(x) for x in tail)
            lines.append(f"  ignore sub {ar} {ar} {ar}' {sp} {ar};")
            lines.append(f"  sub {ar} {ar} {ar}' lookup {ins} {sp};")
        lines.append(f"}} split_sfx6{tag};")

        lines.append(f"lookup split_sfx6_c2{tag} {{")
        # 8-letter vowel-checked consonant-onset Latin suffixes (2+6): LO+CATION, VA+CATION, RE+LATION, PO+SITION, SO+LUTION (blocks STATION & TAXATION!)
        for tail in ("ATION", "ITION", "UTION"):
            sp = f"{csfx} " + " ".join(cf(x) for x in tail)
            lines.append(f"  ignore sub {ar} {av} {ar}' {sp};")
            lines.append(f"  ignore sub {ar} {ac} {av}' {sp};")
            lines.append(f"  ignore sub {av} {ar}' {sp} {ar};")
            lines.append(f"  ignore sub {ac} {av}' {sp} {ar};")
            lines.append(f"  sub {av} {ar}' lookup {ins} {sp};")
            lines.append(f"  sub {ac} {av}' lookup {ins} {sp};")
        lines.append(f"}} split_sfx6_c2{tag};")

        lines.append(f"lookup split_sfx5{tag} {{")
        for sfx in [
            "ATION", "ITION", "UTION", "ALITY", "FULLY",
            "IZING", "ISING", "ISHED",
            "OLOGY", "GRAPH", "SCOPE", "PHONE", "METER", "PROOF", "CRAFT", "BOARD",
            "LIGHT", "HOUSE", "SPACE", "STYLE", "WORLD", "BOUND", "WORTH", "MAKER",
            "FIELD", "POINT", "SCALE", "SHAPE", "SHEET", "SOUND", "STAGE", "STONE",
            "STORE", "STORM", "STORY", "WATER", "WORKS", "WRITE", "FRUIT", "APPLE", "PATHY",
        ]:
            sp = " ".join(cf(x) for x in sfx)
            lines.append(f"  ignore sub {ar} {ar} {ar}' {sp} {ar};")
            lines.append(f"  sub {ar} {ar} {ar}' lookup {ins} {sp};")
        lines.append(f"}} split_sfx5{tag};")

        lines.append(f"lookup split_sfx4{tag} {{")
        for sfx in [
            "TION", "SION", "MENT", "NESS", "ABLE", "IBLE", "LESS", "SHIP", "WARD",
            "TURE", "LOGY", "SURE", "TAIN", "CIAN", "RIAN", "TIAL", "CIAL", "SIVE",
            "TIVE", "ATOR", "ITOR", "ERAL", "ICAL", "ENCE", "ANCE", "LITY", "HOOD", "LIKE",
            "WISE", "WORK", "TIME", "LINE", "SIDE", "LAND", "WEAR", "WARE", "BOOK",
            "ROOM", "PORT", "FORM", "PLAY", "MARK", "MADE", "FREE", "FULL", "VIEW",
            "WAVE", "WIRE", "ZONE", "BASE", "CODE", "CORE", "FLOW", "GAME", "GRAM", "GRID",
            "LIFE", "LINK", "LOAD", "LOCK", "MODE", "NAME", "NOTE", "PAGE",
            "PATH", "PLAN", "SAFE", "SELF", "SHOP", "SHOW", "SIGN", "SITE", "STAR",
            "STEP", "TECH", "TEXT", "TOOL", "TOWN", "TREE", "TYPE", "WALL", "WIND",
            "WOOD", "WORD",
        ]:
            sp = " ".join(cf(x) for x in sfx)
            lines.append(f"  ignore sub {ar} {ar} {ar}' {sp} {ar};")
            lines.append(f"  sub {ar} {ar} {ar}' lookup {ins} {sp};")
        # Consonant-preceded -LIST compounds ONLY (CHECK|LIST, WISH|LIST, WAIT|LIST) — protects JOURNAL|IST, NOVEL|IST, SOCIAL|IST!
        sp_list = " ".join(cf(x) for x in "LIST")
        lines.append(f"  ignore sub {ar} {ar} {ac}' {sp_list} {ar};")
        lines.append(f"  sub {ar} {ar} {ac}' lookup {ins} {sp_list};")
        lines.append(f"}} split_sfx4{tag};")

        lines.append(f"lookup split_sfx3{tag} {{")
        lines.append(f"  ignore sub {cf('H')} {cf('O')} {cf('N')}' {cf('E')} {cf('S')} {cf('T')};")
        # Pure non-destructive English suffixes ONLY (weak syllable-splitting endings like INE/ITY/ERY/ORY/ARY/ATE/AGE/ANT/ENT are handed to the Orthographic Syllabification Layer!)
        for sfx in [
            "ING", "FUL", "OUS", "EST", "ISM", "IST", "DOM", "WAY", "DAY", "MAN", "MEN",
        ]:
            sp = " ".join(cf(x) for x in sfx)
            lines.append(f"  ignore sub {ar} {ar} {ar} {ar}' {sp} {ar};")
            lines.append(f"  sub {ar} {ar} {ar} {ar}' lookup {ins} {sp};")
        lines.append(f"}} split_sfx3{tag};")

        lines.append(f"lookup split_pfx3{tag} {{")
        lines.append(f"  ignore sub {cf('D')} {cf('I')} {cf('S')}' {cf('H')} {ac};")
        for pfx in [
            "DIS", "PRE", "PRO", "CON", "COM", "OUT", "SUB", "NON", "MIS",
            "BIO", "GEO", "ECO", "NEO", "UNI", "TRI", "ISO", "SYN", "SYM",
            "MID", "AIR", "ART", "DAY", "EYE", "KEY", "NET", "NEW", "OFF",
            "SKY", "SUN", "TOP", "WEB",
        ]:
            ps = f"{cf(pfx[0])} {cf(pfx[1])} {cf(pfx[2])}'"
            lines.append(f"  ignore sub {ar} {ps} {ar} {ar} {ar} {ar};")
            lines.append(f"  sub {ps} lookup {ins} {ar} {ar} {ar} {ar};")
        lines.append(f"}} split_pfx3{tag};")

        lines.append(f"lookup split_pfx2{tag} {{")
        ps = f"{cf('U')} {cf('N')}'"
        # Protect UNDER inside compounds like MIS+UNDER+STAND so it stays UNDER+STAND instead of UN+DER+STAND!
        lines.append(f"  ignore sub {ps} {cf('D')} {cf('E')} {cf('R')};")
        lines.append(f"  ignore sub {ar} {ps} {ar} {ar} {ar} {ar} {ar};")
        lines.append(f"  sub {ps} lookup {ins} {ar} {ar} {ar} {ar} {ar};")
        lines.append(f"}} split_pfx2{tag};")

        # --- Ultra-Compact Orthographic Syllabification Layer (Zero Extra Glyphs! Class-compressed 19 onsets -> 5 patterns!) ---
        oh = "@ONS_H_AC" if ac_mode else "@ONS_H"
        ol = "@ONS_L_AC" if ac_mode else "@ONS_L"
        or_ = "@ONS_R_AC" if ac_mode else "@ONS_R"
        dbl_cons = list("BCDFGLMNPRSTZ")
        onset_pats = [
            (oh, cf("H")), (ol, cf("L")), (or_, cf("R")),
            (cf("Q"), cf("U")), (cf("T"), cf("W")),
        ]
        guard_pats = onset_pats + [(cf("C"), cf("K"))]
        syll_refs = []

        def emit_syll_stage(stage: str, min_len: int, pos_order: list[int], exact_len_pos: dict[int, int] | None = None, include_coda: bool = False):
            exact_len_pos = exact_len_pos or {}

            def tail_str(k: int) -> str:
                return " ".join([ar] * k)

            def add_lkp(lname: str, body: list[str]):
                if not body:
                    return
                lines.append(f"lookup {lname} {{")
                lines.extend(body)
                lines.append(f"}} {lname};")
                syll_refs.append(lname)

            # Tier 1: Double consonant VC|CV (pos >= 3) — single wildcard ignore anchor!
            for p in pos_order:
                if p < 3:
                    continue
                rem = min_len - p
                ts = tail_str(rem - 1)
                pre = " ".join([ar] * (p - 2)) + f" {av}"
                b = [f"  ignore sub {ar} {pre} {ac}' {ac} {ts};"]
                if p in exact_len_pos:
                    b.append(f"  ignore sub {pre} {ac}' {ac} {ts} {ar};")
                for c in dbl_cons:
                    cx = cf(c)
                    b.append(f"  sub {pre} {cx}' lookup {ins} {cx} {ts};")
                add_lkp(f"syll_{stage}_dbl_p{p}{tag}", b)

            # Tier 2: Split BEFORE protected 2-letter Onset Cluster (5 class patterns cover all 20 onsets incl. GH!)
            for p in pos_order:
                rem = min_len - p
                if rem < 3:
                    continue
                ts = tail_str(rem - 3)
                ts_sp = (" " + ts) if ts else ""
                if p == 2:
                    l_pats = [f"{av} {ar}'", f"{ac} {av}'"]
                else:
                    l_pats = [
                        " ".join([ar] * (p - 1)) + f" {av}'",
                        " ".join([ar] * (p - 2)) + f" {av} {ac}'",
                        " ".join([ar] * (p - 3)) + f" {av} {ac} {ac}'",
                    ]
                wild_l = " ".join([ar] * (p - 1)) + f" {ar}'"
                pre_ui = " ".join([ar] * (p - 1))
                b = [f"  ignore sub {ar} {wild_l} {ac} {ar} {av}{ts_sp};"]
                if p in exact_len_pos:
                    b.append(f"  ignore sub {wild_l} {ac} {ar} {av}{ts_sp} {ar};")
                # Keep English UGH/IGH codas intact before vowels (TOUGH|ER, ROUGH|ER, WEIGH|ER) while allowing SPA|GHETTI!
                ui = "@UI_AC" if ac_mode else "@UI"
                b.append(f"  ignore sub {pre_ui} {ui}' {cf('G')} {cf('H')} {av}{ts_sp};")
                for lp in l_pats:
                    for o1, o2 in onset_pats:
                        b.append(f"  sub {lp} lookup {ins} {o1} {o2} {av}{ts_sp};")
                add_lkp(f"syll_{stage}_onset_p{p}{tag}", b)

            # Tier 3: Split AFTER Coda Clusters CK (..CK|V), GH (..GH|C, ..[UI]GH|V), and TCH (..TCH|L)
            if include_coda:
                coda_ps = [4, 5, 3] if stage == "7" else [4, 5, 6]
                for p in coda_ps:
                    rem = min_len - p
                    if rem < 2:
                        continue
                    ts = tail_str(rem - 1)
                    ts_sp = (" " + ts) if ts else ""
                    pre = " ".join([ar] * (p - 2))
                    c1, c2 = cf("C"), cf("K")
                    g1, g2 = cf("G"), cf("H")
                    ui = "@UI_AC" if ac_mode else "@UI"
                    pre_gh = (" ".join([ar] * (p - 3)) + " ") if p > 3 else ""
                    b = [
                        f"  ignore sub {ar} {pre} {c1} {c2}' {av}{ts_sp};",
                        f"  sub {pre} {c1} {c2}' lookup {ins} {av}{ts_sp};",
                        f"  ignore sub {ar} {pre} {g1} {g2}' {ac}{ts_sp};",
                        f"  sub {pre} {g1} {g2}' lookup {ins} {ac}{ts_sp};",
                    ]
                    if p >= 3:
                        b.extend([
                            f"  ignore sub {ar} {pre_gh}{ui} {g1} {g2}' {av}{ts_sp};",
                            f"  sub {pre_gh}{ui} {g1} {g2}' lookup {ins} {av}{ts_sp};",
                        ])
                    if p >= 4:
                        pre_tch = " ".join([ar] * (p - 3))
                        b.extend([
                            f"  ignore sub {ar} {pre_tch} {cf('T')} {cf('C')} {cf('H')}' {ar}{ts_sp};",
                            f"  sub {pre_tch} {cf('T')} {cf('C')} {cf('H')}' lookup {ins} {ar}{ts_sp};",
                        ])
                    add_lkp(f"syll_{stage}_coda_p{p}{tag}", b)

            # Tier 4: Hetero-consonant VC|CV (skipping all 20 onsets + CK + TCH via class-compressed ignore guards!)
            for p in pos_order:
                rem = min_len - p
                ts = tail_str(rem - 1)
                if p == 2:
                    l_pats = [f"{av} {ac}'"]
                elif p == 3:
                    l_pats = [f"{ar} {av} {ac}'", f"{av} {ac} {ac}'"]
                elif p == 4:
                    l_pats = [f"{ar} {ar} {av} {ac}'", f"{ar} {av} {ac} {ac}'"]
                elif p == 5:
                    l_pats = [f"{ar} {ar} {ar} {av} {ac}'", f"{ar} {ar} {av} {ac} {ac}'", f"{ar} {av} {ac} {ac} {ac}'"]
                else:
                    l_pats = [
                        " ".join([ar] * (p - 2)) + f" {av} {ac}'",
                        " ".join([ar] * (p - 3)) + f" {av} {ac} {ac}'",
                        " ".join([ar] * (p - 4)) + f" {av} {ac} {ac} {ac}'",
                    ]
                wild_pre = " ".join([ar] * (p - 1))
                b = [f"  ignore sub {ar} {wild_pre} {ac}' {ac} {ts};"]
                if p in exact_len_pos:
                    b.append(f"  ignore sub {wild_pre} {ac}' {ac} {ts} {ar};")
                if rem >= 2:
                    ts_tch = tail_str(rem - 2)
                    ts_tch_sp = (" " + ts_tch) if ts_tch else ""
                    b.append(f"  ignore sub {wild_pre} {cf('T')}' {cf('C')} {cf('H')}{ts_tch_sp};")
                for g1, g2 in guard_pats:
                    b.append(f"  ignore sub {wild_pre} {g1}' {g2} {ts};")
                for lp in l_pats:
                    b.append(f"  sub {lp} lookup {ins} {ac} {ts};")
                add_lkp(f"syll_{stage}_vccv_p{p}{tag}", b)

            # Tier 5: Maximal Onset Open Syllable V|CV (IMA|GINE, QUA|LITY, POPU|LAR, CHOCO|LATE!)
            for p in pos_order:
                rem = min_len - p
                if rem < 2:
                    continue
                ts = tail_str(rem - 2)
                ts_sp = (" " + ts) if ts else ""
                pre = " ".join([ar] * (p - 1))
                b = [f"  ignore sub {ar} {pre} {av}' {ac} {av}{ts_sp};"]
                if p in exact_len_pos:
                    b.append(f"  ignore sub {pre} {av}' {ac} {av}{ts_sp} {ar};")
                b.append(f"  sub {pre} {av}' lookup {ins} {ac} {av}{ts_sp};")
                add_lkp(f"syll_{stage}_vcv_p{p}{tag}", b)

        # A. 14+ letter ultra-long runs: peel 4 from front until <= 13 remain
        lines.append(f"lookup chunk_14plus{tag} {{")
        lines.append(f"  sub {ar} {ar} {ar} {ar}' lookup {ins} " + " ".join([ar] * 10) + ";")
        lines.append(f"}} chunk_14plus{tag};")
        syll_refs.append(f"chunk_14plus{tag}")

        # B. 11-13 letter runs: peel at syllable boundary (pos 4, 5, or 3 -> leaves 6..10, e.g. OPPOR+TUNITY!), fallback 3
        emit_syll_stage("11", 11, [4, 5, 3])
        lines.append(f"lookup chunk_11_13{tag} {{")
        lines.append(f"  ignore sub {ar} {ar} {ar} {ar}' " + " ".join([ar] * 8) + ";")
        lines.append(f"  sub {ar} {ar} {ar}' lookup {ins} " + " ".join([ar] * 8) + ";")
        lines.append(f"}} chunk_11_13{tag};")
        syll_refs.append(f"chunk_11_13{tag}")

        # C. 9-10 letter runs: front-light syllable boundary (pos 4, 5, or 3 on len=9), then p=6 syllable rescue (MILLEN|NIUM, CAPPUC|CINO, RESTAU|RANT, AUSTRA|LIAN!), fallback 4
        emit_syll_stage("9", 9, [4, 5, 3], exact_len_pos={3: 9}, include_coda=True)
        emit_syll_stage("9p6", 9, [6])
        lines.append(f"lookup chunk_9_10{tag} {{")
        lines.append(f"  ignore sub {ar} {ar} {ar} {ar} {ar}' " + " ".join([ar] * 5) + ";")
        lines.append(f"  sub {ar} {ar} {ar} {ar}' lookup {ins} " + " ".join([ar] * 5) + ";")
        lines.append(f"}} chunk_9_10{tag};")
        syll_refs.append(f"chunk_9_10{tag}")

        # D. 7-8 letter runs: syllable boundary (pos 3, 4, or 2), then 3-consonant-onset/SQU pos-5 rescue (STRAN|GER, STREN|GTH, SQUIR|REL), then vowel-safe fallback
        emit_syll_stage("7", 7, [3, 4, 2], include_coda=True)
        lines.append(f"lookup syll_7_ccc5{tag} {{")
        lines.append(f"  ignore sub {ar} {ac} {ac} {ac} {av} {ac}' {ac} {ar};")
        lines.append(f"  ignore sub {ar} {cf('S')} {cf('Q')} {cf('U')} {av} {ac}' {ac} {ar};")
        lines.append(f"  ignore sub {ac} {ac} {ac} {av} {cf('T')}' {cf('C')} {cf('H')};")
        for g1, g2 in guard_pats:
            lines.append(f"  ignore sub {ac} {ac} {ac} {av} {g1}' {g2} {ar};")
            lines.append(f"  ignore sub {cf('S')} {cf('Q')} {cf('U')} {av} {g1}' {g2} {ar};")
        lines.append(f"  sub {ac} {ac} {ac} {av} {ac}' lookup {ins} {ac} {ar};")
        lines.append(f"  sub {cf('S')} {cf('Q')} {cf('U')} {av} {ac}' lookup {ins} {ac} {ar};")
        lines.append(f"}} syll_7_ccc5{tag};")
        syll_refs.append(f"syll_7_ccc5{tag}")
        lines.append(f"lookup chunk_7_8_ccc4{tag} {{")
        lines.append(f"  ignore sub {ar} {ac} {ac} {ac} {av}' {ar} {ar} {ar};")
        lines.append(f"  sub {ac} {ac} {ac} {av}' lookup {ins} {ar} {ar} {ar};")
        lines.append(f"}} chunk_7_8_ccc4{tag};")
        syll_refs.append(f"chunk_7_8_ccc4{tag}")
        lines.append(f"lookup chunk_7_8{tag} {{")
        lines.append(f"  sub {ar} {ar} {ar}' lookup {ins} {ar} {ar} {ar} {ar};")
        lines.append(f"}} chunk_7_8{tag};")
        syll_refs.append(f"chunk_7_8{tag}")

        calt_refs.extend([
            f"split_exact{tag}", f"split_pfx6{tag}", f"split_pfx5{tag}", f"split_pfx4{tag}",
            f"split_sfx6{tag}", f"split_sfx6_c2{tag}", f"split_sfx5{tag}", f"split_sfx4{tag}", f"split_sfx3{tag}",
            f"split_pfx3{tag}", f"split_pfx2{tag}",
        ] + syll_refs)

    emit_splits(ac_mode=False)
    emit_splits(ac_mode=True)

    # 5. Cross-Block Continuous Ink Tagging
    lines.append("lookup tag_cont_right {")
    lines.append("  sub _LINK_ @L' lookup mark_lk2;")
    lines.append("  sub @LK2 @L' lookup mark_lk2;")
    lines.append("} tag_cont_right;")

    lines.append("lookup tag_lead_left {")
    for k in range(6, 0, -1):
        pat = " ".join(["@L' lookup mark_lk1"] * k)
        lines.append(f"  sub {pat} _LINK_;")
    lines.append("} tag_lead_left;")
    calt_refs.extend(["tag_cont_right", "tag_lead_left"])

    # 6. Atomic Length-Based Structural Shaping (6 -> 5 -> 4 -> 3 -> 2 -> 1)
    def emit_shape(tag_name: str, cf: str, rl: str, sfx: str, allow_apos: bool = False):
        ec = f"@ENC_C{cf}"; ef = f"@ENC_F{cf}"; eg = f"@ENC_G{cf}"
        el = f"@ENC_L{cf}"; eh = f"@ENC_H{cf}"; eo = f"@ENC_O{cf}"; ep = f"@ENC_P{cf}"; eu = f"@ENC_U{cf}"
        tl = f"@TALL_LEFT{cf}"; tc = f"@TOP_CAP{cf}"
        fl = f"@{cf[1:]}" if cf else "@L"
        dot_tag = {"_LK1": ".lk1", "_LK2": ".lk2", "_AC": ".ac", "": ""}[cf]
        ch_l, ch_i = f"L{dot_tag}", f"I{dot_tag}"

        lines.append(f"lookup shape6_{tag_name} {{")
        lines.append(f"  sub {ec}' lookup to_enc6_cfg{sfx} {rl}' lookup to_in6_c_tl{sfx} {rl}' lookup to_in6_c_tr{sfx} {rl}' lookup to_in6_c_b1{sfx} {rl}' lookup to_in6_c_b2{sfx} {rl}' lookup to_in6_c_b3{sfx};")
        lines.append(f"  sub {ef}' lookup to_enc6_cfg{sfx} {rl}' lookup to_in6_f_tl{sfx} {rl}' lookup to_in6_f_tr{sfx} {rl}' lookup to_in6_f_b1{sfx} {rl}' lookup to_in6_f_b2{sfx} {rl}' lookup to_in6_f_b3{sfx};")
        lines.append(f"  sub {eg}' lookup to_enc6_cfg{sfx} {rl}' lookup to_in6_g_tl{sfx} {rl}' lookup to_in6_g_tr{sfx} {rl}' lookup to_in6_g_b1{sfx} {rl}' lookup to_in6_g_b2{sfx} {rl}' lookup to_in6_g_b3{sfx};")
        lines.append(f"  sub {el}' lookup to_enc6_l{sfx} {rl}' lookup to_in6_l_tl{sfx} {rl}' lookup to_in6_l_tr{sfx} {rl}' lookup to_in6_l_b1{sfx} {rl}' lookup to_in6_l_b2{sfx} {rl}' lookup to_in6_l_b3{sfx};")
        lines.append(f"  sub {eh}' lookup to_enc6_h{sfx} {rl}' lookup to_in6_h_tl{sfx} {rl}' lookup to_in6_h_tr{sfx} {rl}' lookup to_in6_h_b1{sfx} {rl}' lookup to_in6_h_b2{sfx} {rl}' lookup to_in6_h_b3{sfx};")
        lines.append(f"  sub {eo}' lookup to_enc6_o{sfx} {rl}' lookup to_in6_o_tl{sfx} {rl}' lookup to_in6_o_tr{sfx} {rl}' lookup to_in6_o_b1{sfx} {rl}' lookup to_in6_o_b2{sfx} {rl}' lookup to_in6_o_b3{sfx};")
        lines.append(f"  sub {eu}' lookup to_w6_t1{sfx} {rl}' lookup to_w6_t2{sfx} {rl}' lookup to_w6_t3{sfx} {rl}' lookup to_w6_b1{sfx} {rl}' lookup to_w6_b2{sfx} {rl}' lookup to_w6_b3{sfx};")
        lines.append(f"  sub {tl}' lookup to_lr_l{sfx} {rl}' lookup to_lr6_rtl{sfx} {rl}' lookup to_lr6_rtr{sfx} {rl}' lookup to_lr6_rb1{sfx} {rl}' lookup to_lr6_rb2{sfx} {rl}' lookup to_lr6_rb3{sfx};")
        lines.append(f"  sub {tc}' lookup to_w6_t1{sfx} {rl}' lookup to_w6_t2{sfx} {rl}' lookup to_w6_t3{sfx} {rl}' lookup to_w6_b1{sfx} {rl}' lookup to_w6_b2{sfx} {rl}' lookup to_w6_b3{sfx};")
        lines.append(f"}} shape6_{tag_name};")

        lines.append(f"lookup shape5_{tag_name} {{")
        lines.append(f"  sub {ec}' lookup to_enc_cfg{sfx} {rl}' lookup to_in_c_tl{sfx} {rl}' lookup to_in_c_tr{sfx} {rl}' lookup to_in_c_bl{sfx} {rl}' lookup to_in_c_br{sfx};")
        lines.append(f"  sub {ef}' lookup to_enc_cfg{sfx} {rl}' lookup to_in_f_tl{sfx} {rl}' lookup to_in_f_tr{sfx} {rl}' lookup to_in_f_bl{sfx} {rl}' lookup to_in_f_br{sfx};")
        lines.append(f"  sub {eg}' lookup to_enc_cfg{sfx} {rl}' lookup to_in_g_tl{sfx} {rl}' lookup to_in_g_tr{sfx} {rl}' lookup to_in_g_bl{sfx} {rl}' lookup to_in_g_br{sfx};")
        lines.append(f"  sub {el}' lookup to_enc_l{sfx} {rl}' lookup to_in_l_tl{sfx} {rl}' lookup to_in_l_tr{sfx} {rl}' lookup to_in_l_bl{sfx} {rl}' lookup to_in_l_br{sfx};")
        lines.append(f"  sub {eh}' lookup to_enc_h{sfx} {rl}' lookup to_in_h_tl{sfx} {rl}' lookup to_in_h_tr{sfx} {rl}' lookup to_in_h_bl{sfx} {rl}' lookup to_in_h_br{sfx};")
        lines.append(f"  sub {eo}' lookup to_enc_o{sfx} {rl}' lookup to_in_o_tl{sfx} {rl}' lookup to_in_o_tr{sfx} {rl}' lookup to_in_o_bl{sfx} {rl}' lookup to_in_o_br{sfx};")
        lines.append(f"  sub {eu}' lookup to_t2l{sfx} {rl}' lookup to_t2r{sfx} {rl}' lookup to_tb_b3l{sfx} {rl}' lookup to_tb_b3m{sfx} {rl}' lookup to_tb_b3r{sfx};")
        lines.append(f"  sub {tl}' lookup to_lr_l{sfx} {rl}' lookup to_lr_rtl{sfx} {rl}' lookup to_lr_rtr{sfx} {rl}' lookup to_lr_rbl{sfx} {rl}' lookup to_lr_rbr{sfx};")
        lines.append(f"  sub {tc}' lookup to_t2l{sfx} {rl}' lookup to_t2r{sfx} {rl}' lookup to_tb_b3l{sfx} {rl}' lookup to_tb_b3m{sfx} {rl}' lookup to_tb_b3r{sfx};")
        lines.append(f"}} shape5_{tag_name};")

        lines.append(f"lookup shape4_{tag_name} {{")
        a4l = f"@A4_LEAD{cf}"
        for d_ch in A4_DOUBLES:
            dc = f"{d_ch}{dot_tag}"
            lines.append(f"  sub {a4l}' lookup to_lcr_l{sfx} {dc}' lookup to_lcr_mt{sfx} {dc}' lookup to_lcr_mb{sfx} {rl}' lookup to_lcr_r{sfx};")
        lines.append(f"  sub {ec}' lookup to_enc_cfg{sfx} {ch_l}' lookup to_in_cl_enc{sfx} {rl}' lookup to_in_cl_l{sfx} {rl}' lookup to_in_cl_r{sfx};")
        lines.append(f"  sub {ec}' lookup to_enc_cfg{sfx} {ch_i}' lookup to_in_c_i1{sfx} {rl}' lookup to_in_c_i2{sfx} {rl}' lookup to_in_c_i3{sfx};")
        lines.append(f"  sub {ec}' lookup to_enc_cfg{sfx} {rl}' lookup to_in_c_t{sfx} {rl}' lookup to_in_c_bl{sfx} {rl}' lookup to_in_c_br{sfx};")
        lines.append(f"  sub {ef}' lookup to_enc_cfg{sfx} {ch_l}' lookup to_in_fl_enc{sfx} {rl}' lookup to_in_fl_l{sfx} {rl}' lookup to_in_fl_r{sfx};")
        lines.append(f"  sub {ef}' lookup to_enc_cfg{sfx} {ch_i}' lookup to_in_f_i1{sfx} {rl}' lookup to_in_f_i2{sfx} {rl}' lookup to_in_f_i3{sfx};")
        lines.append(f"  sub F{dot_tag}' lookup to_enc_cfg{sfx} R{dot_tag}' lookup to_in_f_tl{sfx} O{dot_tag}' lookup to_in_f_tr{sfx} M{dot_tag}' lookup to_in_f_b{sfx};")
        lines.append(f"  sub {ef}' lookup to_enc_cfg{sfx} {rl}' lookup to_in_f_t{sfx} {rl}' lookup to_in_f_bl{sfx} {rl}' lookup to_in_f_br{sfx};")
        lines.append(f"  sub {eg}' lookup to_enc_cfg{sfx} {rl}' lookup to_in_g_t{sfx} {rl}' lookup to_in_g_bl{sfx} {rl}' lookup to_in_g_br{sfx};")
        lines.append(f"  sub {el}' lookup to_enc_l{sfx} {ch_i}' lookup to_in_l_i1{sfx} {rl}' lookup to_in_l_i2{sfx} {rl}' lookup to_in_l_i3{sfx};")
        lines.append(f"  sub {el}' lookup to_enc_l{sfx} {rl}' lookup to_in_l_t{sfx} {rl}' lookup to_in_l_bl{sfx} {rl}' lookup to_in_l_br{sfx};")
        lines.append(f"  sub {eh}' lookup to_enc_h{sfx} {rl}' lookup to_in_h_t{sfx} {rl}' lookup to_in_h_bl{sfx} {rl}' lookup to_in_h_br{sfx};")
        lines.append(f"  sub {eo}' lookup to_enc_o{sfx} {rl}' lookup to_in_o_t{sfx} {rl}' lookup to_in_o_bl{sfx} {rl}' lookup to_in_o_br{sfx};")
        lines.append(f"  sub {ep}' lookup to_enc_p{sfx} {rl}' lookup to_in_p_b1{sfx} {rl}' lookup to_in_p_b2{sfx} {rl}' lookup to_in_p_b3{sfx};")
        lines.append(f"  sub {eu}' lookup to_q2_tl{sfx} {rl}' lookup to_q2_tr{sfx} {rl}' lookup to_q2_bl{sfx} {rl}' lookup to_q2_br{sfx};")
        lines.append(f"  sub {tl}' lookup to_lr_l{sfx} {rl}' lookup to_lr_rt{sfx} {rl}' lookup to_lr_rbl{sfx} {rl}' lookup to_lr_rbr{sfx};")
        lines.append(f"  sub {tc}' lookup to_tb_t{sfx} {rl}' lookup to_tb_b3l{sfx} {rl}' lookup to_tb_b3m{sfx} {rl}' lookup to_tb_b3r{sfx};")
        lines.append(f"}} shape4_{tag_name};")

        lines.append(f"lookup shape3_{tag_name} {{")
        lines.append(f"  sub {ec}' lookup to_enc_cfg{sfx} {rl}' lookup to_in_c_l{sfx} {rl}' lookup to_in_c_r{sfx};")
        lines.append(f"  sub {ef}' lookup to_enc_cfg{sfx} {rl}' lookup to_in_f_l{sfx} {rl}' lookup to_in_f_r{sfx};")
        lines.append(f"  sub {eg}' lookup to_enc_cfg{sfx} {rl}' lookup to_in_g_l{sfx} {rl}' lookup to_in_g_r{sfx};")
        lines.append(f"  sub {el}' lookup to_enc_l{sfx} {rl}' lookup to_in_l_l{sfx} {rl}' lookup to_in_l_r{sfx};")
        lines.append(f"  sub {eh}' lookup to_enc_h{sfx} {rl}' lookup to_in_h_l{sfx} {rl}' lookup to_in_h_r{sfx};")
        lines.append(f"  sub {eo}' lookup to_enc_o{sfx} {rl}' lookup to_in_o_l{sfx} {rl}' lookup to_in_o_r{sfx};")
        lines.append(f"  sub {ep}' lookup to_enc_p{sfx} {rl}' lookup to_in_p_l{sfx} {rl}' lookup to_in_p_r{sfx};")
        lines.append(f"  sub {eu}' lookup to_enc_u{sfx} {rl}' lookup to_in_u_l{sfx} {rl}' lookup to_in_u_r{sfx};")
        lines.append(f"  sub {tl}' lookup to_lr_l{sfx} {rl}' lookup to_lr_rt{sfx} {rl}' lookup to_lr_rb{sfx};")
        lines.append(f"  sub {tc}' lookup to_tb_t{sfx} {rl}' lookup to_tb_bl{sfx} {rl}' lookup to_tb_br{sfx};")
        lines.append(f"}} shape3_{tag_name};")

        lines.append(f"lookup shape2_{tag_name} {{")
        if allow_apos:
            # 2-letter contraction clitics ('re, 've, 'll in you're, they've, I'll, we're): compact calm pair!
            lines.append(f"  sub [quotesingle quoteright] {fl}' lookup to_l2_ap {rl}' lookup to_r2_ap;")
        lines.append(f"  sub {ec}' lookup to_enc2_cfg{sfx} {rl}' lookup to_in_c_1{sfx};")
        lines.append(f"  sub {ef}' lookup to_enc2_cfg{sfx} {rl}' lookup to_in_f_1{sfx};")
        lines.append(f"  sub {eg}' lookup to_enc2_cfg{sfx} {rl}' lookup to_in_g_1{sfx};")
        lines.append(f"  sub {el}' lookup to_enc2_l{sfx} {rl}' lookup to_in_l_1{sfx};")
        lines.append(f"  sub {ep}' lookup to_enc2_p{sfx} {rl}' lookup to_in_p_1{sfx};")
        lines.append(f"  sub {eu}' lookup to_enc2_u{sfx} {rl}' lookup to_in_u_1{sfx};")
        lines.append(f"  sub {tc}' lookup to_t2{sfx} {rl}' lookup to_b2{sfx};")
        lines.append(f"  sub {fl}' lookup to_l2{sfx} {rl}' lookup to_r2{sfx};")
        lines.append(f"}} shape2_{tag_name};")

        lines.append(f"lookup shape1_{tag_name} {{")
        if allow_apos:
            lines.append(f"  sub [quotesingle quoteright] {fl}' lookup to_apos_1;")
            lines.append(f"  sub {fl}' lookup to_apos_pre [quotesingle quoteright];")
            lines.append(f"  sub {fl}' lookup to_alnum_1 [@DIGITS hyphen];")
            lines.append(f"  sub @DIGITS {fl}' lookup to_alnum_1;")
        lines.append(f"  sub {fl}' lookup to_solo{sfx};")
        lines.append(f"}} shape1_{tag_name};")

        calt_refs.extend([f"shape6_{tag_name}", f"shape5_{tag_name}", f"shape4_{tag_name}", f"shape3_{tag_name}", f"shape2_{tag_name}", f"shape1_{tag_name}"])

    emit_shape("lk1", "_LK1", "@LK1", "_k1")
    emit_shape("lk2", "_LK2", "@LK2", "_k2")
    emit_shape("ac", "_AC", "@AC", "_ac")
    emit_shape("std", "", "@L", "", allow_apos=True)

    lines.append("")
    # Register in ccmp + rclt + liga + calt so Microsoft Word, PowerPoint, WPS, Notepad,
    # browsers, Figma, and Adobe ALL fold words into squares AUTOMATICALLY with zero setup!
    for feat_tag in ("ccmp", "rclt", "liga", "calt"):
        lines.append(f"feature {feat_tag} {{")
        for ref in calt_refs:
            lines.append(f"  lookup {ref};")
        lines.append(f"}} {feat_tag};")
        lines.append("")

    # Named Stylistic Set lookups in exact execution order:
    # 1) ss03_unbold_ac -> 2) ss04_no_ou_enc -> 3) ss01_decay
    # Ensures ALL 16 combinations of ss01/ss02/ss03/ss04 compose cleanly with ZERO extra glyphs!
    lines.append("lookup ss03_unbold_ac {")
    for sname, (_, _, _, letters, _) in specs.items():
        if not sname.endswith("_ac"):
            continue
        base_s = sname[:-3]
        if base_s in specs:
            for ch in letters:
                lines.append(f"  sub {ch}.{sname} by {ch}.{base_s};")
    lines.append("} ss03_unbold_ac;")
    lines.append("")

    ou_slot_map = [
        ("enc2_u",   "l2"),
        ("in_u_1",   "r2"),
        ("enc_u",    "lr_l"),
        ("in_u_l",   "lr_rt"),
        ("in_u_r",   "lr_rb"),
        ("enc_o",    "lr_l"),
        ("in_o_l",   "lr_rt"),
        ("in_o_r",   "lr_rb"),
        ("in_o_t",   "lr_rt"),
        ("in_o_bl",  "lr_rbl"),
        ("in_o_br",  "lr_rbr"),
        ("in_o_tl",  "lr_rtl"),
        ("in_o_tr",  "lr_rtr"),
        ("enc6_o",   "lr_l"),
        ("in6_o_tl", "lr6_rtl"),
        ("in6_o_tr", "lr6_rtr"),
        ("in6_o_b1", "lr6_rb1"),
        ("in6_o_b2", "lr6_rb2"),
        ("in6_o_b3", "lr6_rb3"),
    ]
    lines.append("lookup ss04_no_ou_enc {")
    for sfx in ("", "_k1", "_k2", "_ac"):
        for src_base, dst_base in ou_slot_map:
            src_s, dst_s = f"{src_base}{sfx}", f"{dst_base}{sfx}"
            if src_s in specs and dst_s in specs:
                for ch in specs[src_s][3]:
                    lines.append(f"  sub {ch}.{src_s} by {ch}.{dst_s};")
    lines.append("} ss04_no_ou_enc;")
    lines.append("")

    lines.append("lookup ss01_decay {")
    for sname, (_, _, _, letters, _) in specs.items():
        if sname.endswith(("_d", "_dk1", "_dk2", "_ac")):
            continue
        if sname in ("apos_pre", "apos_1", "l2_ap", "r2_ap", "alnum_1"):
            continue
        if sname.endswith("_k1"):
            target_s = sname[:-3] + "_dk1"
        elif sname.endswith("_k2"):
            target_s = sname[:-3] + "_dk2"
        else:
            target_s = sname + "_d"
        if target_s in specs:
            for ch in letters:
                lines.append(f"  sub {ch}.{sname} by {ch}.{target_s};")
    lines.append("} ss01_decay;")
    lines.append("")

    # Optional Stylistic Set 1 (ss01): Progressive Intra-Word Weight Decay (heavy leads -> light follows!)
    lines.append("feature ss01 {")
    lines.append('  featureNames { name 3 1 0x0409 "Progressive Intra-Word Weight Decay"; };')
    lines.append("  lookup ss01_decay;")
    lines.append("} ss01;")
    lines.append("")

    # Optional Stylistic Set 2 (ss02): Chinese-Grid Tight Spacing (ultra-compact inter-word pitch matching CJK!)
    lines.append("feature ss02 {")
    lines.append('  featureNames { name 3 1 0x0409 "Chinese-Grid Tight Spacing"; };')
    lines.append("  sub space by space.tight;")
    lines.append("} ss02;")
    lines.append("")

    # Optional Stylistic Set 3 (ss03): Uniform Case Weight (disables ALL-CAPS bold emphasis!)
    lines.append("feature ss03 {")
    lines.append('  featureNames { name 3 1 0x0409 "Uniform Case Weight (No ALL-CAPS Bold)"; };')
    lines.append("  lookup ss03_unbold_ac;")
    lines.append("} ss03;")
    lines.append("")

    # Optional Stylistic Set 4 (ss04): Non-Enclosed O & U (O no outer frame, U no bottom cradle!)
    lines.append("feature ss04 {")
    lines.append('  featureNames { name 3 1 0x0409 "Non-Enclosed O & U (Left-Right Layout)"; };')
    lines.append("  lookup ss04_no_ou_enc;")
    lines.append("} ss04;")
    lines.append("")

    return "\n".join(lines)


def build_font(
    out_path: Path,
    engine_mode: str = "shu",
    family_name: str = "FangKuai Shu",
    style_name: str = "Regular",
    weight_class: int = 400,
    weight_boost: float = 1.04,
):
    t0 = time.time()
    eng_map = {"shu": shu_eng, "hei": hei_eng, "slab": slab_eng, "roman": roman_eng}
    eng = eng_map[engine_mode]
    is_hei = engine_mode in ("hei", "slab")
    specs = build_v30_slots(engine_mode=engine_mode, weight_boost=weight_boost)

    glyph_order = [".notdef", "space", "space.tight", "_LINK_"]
    cmap = {0x20: "space"}
    glyphs = {}
    metrics = {}

    glyphs[".notdef"] = shu_eng.skia_path_to_ttglyph(eng.draw_enclosure("O", (150, -24, 850, 726), weight_boost=weight_boost))
    metrics[".notdef"] = (1000, 150)

    glyphs["space"] = shu_eng.skia_path_to_ttglyph(None)
    metrics["space"] = (ADV_SPACE, 0)

    glyphs["space.tight"] = shu_eng.skia_path_to_ttglyph(None)
    metrics["space.tight"] = (30, 0)

    glyphs["_LINK_"] = shu_eng.skia_path_to_ttglyph(None)
    metrics["_LINK_"] = (ADV_LINK, 0)

    for ch in ALPHA:
        glyph_order.append(ch)
        cmap[ord(ch)] = ch
        glyphs[ch] = shu_eng.skia_path_to_ttglyph(eng.draw_letter(ch, (135, -38, 865, 774), weight_boost=weight_boost))
        metrics[ch] = (ADV_SQ, 135)

    for ch in LOWER:
        glyph_order.append(ch)
        cmap[ord(ch)] = ch
        glyphs[ch] = shu_eng.skia_path_to_ttglyph(eng.draw_letter(ch.upper(), (135, -38, 865, 774), weight_boost=weight_boost))
        metrics[ch] = (ADV_SQ, 135)

    for ch in ALPHA:
        for tag in ("ac", "lk1", "lk2"):
            gn = f"{ch}.{tag}"
            glyph_order.append(gn)
            glyphs[gn] = shu_eng.skia_path_to_ttglyph(eng.draw_letter(ch, (135, -38, 865, 774), weight_boost=weight_boost))
            metrics[gn] = (ADV_SQ, 135)

    for d in DIGITS:
        gn = f"digit_{d}"
        glyph_order.append(gn)
        cmap[ord(d)] = gn
        glyphs[gn] = shu_eng.skia_path_to_ttglyph(eng.draw_digit(d, weight_boost=weight_boost))
        metrics[gn] = (580, 52)

    for ch, gn in PUNCT_SPECS:
        glyph_order.append(gn)
        cmap[ord(ch)] = gn
        p, adv = _draw_shu_cjk_punct(ch, weight_boost) if engine_mode == "shu" else eng.draw_punctuation(ch, weight_boost, cjk_mode=True)
        glyphs[gn] = shu_eng.skia_path_to_ttglyph(p)
        metrics[gn] = (adv, 80)

    # Solid decimal point retained exclusively for `decimal_dot` lookup (e.g., 3.14, v6.0)
    for ch, gn in [(".", "period.west")]:
        glyph_order.append(gn)
        p, adv = shu_eng.draw_punctuation(ch, weight_boost) if engine_mode == "shu" else eng.draw_punctuation(ch, weight_boost, cjk_mode=False)
        glyphs[gn] = shu_eng.skia_path_to_ttglyph(p)
        metrics[gn] = (adv, 80)

    for sname, (kind, rect, adv, letters, wm) in specs.items():
        for ch in letters:
            gn = f"{ch}.{sname}"
            glyph_order.append(gn)
            if kind == "enclosure":
                p = eng.draw_enclosure(ch, frame=rect, weight_boost=wm)
            else:
                p = eng.draw_letter(ch, rect, weight_boost=wm)
            glyphs[gn] = shu_eng.skia_path_to_ttglyph(p)
            metrics[gn] = (adv, int(rect[0]))

    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(glyph_order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)

    glyf_tbl = fb.font["glyf"]
    for gn in glyph_order:
        g = glyf_tbl[gn]
        g.recalcBounds(glyf_tbl)
        adv, _ = metrics[gn]
        metrics[gn] = (adv, g.xMin if g.numberOfContours > 0 else 0)

    fb.setupHorizontalMetrics(metrics)
    # Standard CJK OpenType 880 / -120 Typo Metrics (matches Source Han Serif/Sans & PingFang SC!)
    fb.setupHorizontalHeader(ascent=880, descent=-120, lineGap=0)

    is_bold = weight_class >= 700
    ps_name = f"{family_name.replace(' ', '')}-{style_name}"
    tag_map = {"shu": ("TSPR", "词方刻本"), "hei": ("TSMT", "词方尺规"), "slab": ("TSSL", "词方圆衬"), "roman": ("TSRM", "词方刊本")}
    tag_id, zh_desc = tag_map[engine_mode]
    fb.setupNameTable({
        "familyName": family_name,
        "styleName": style_name,
        "uniqueFontIdentifier": f"7.200;{tag_id};{ps_name}",
        "fullName": f"{family_name} {style_name}",
        "version": "Version 7.200",
        "psName": ps_name,
        "copyright": f"{family_name} ({zh_desc}, English Squared.) v7.2 — Automated English Square Word Typeface. SIL OFL 1.1.",
        "licenseDescription": "This Font Software is licensed under the SIL Open Font License, Version 1.1.",
        "licenseInfoURL": "https://scripts.sil.org/OFL",
    })
    fb.setupOS2(
        version=4,
        usWeightClass=weight_class,
        fsSelection=(0x0020 if is_bold else 0x0040) | 0x0080,  # Bit 7 = USE_TYPO_METRICS for exact CJK line alignment!
        sTypoAscender=880,
        sTypoDescender=-120,
        sTypoLineGap=0,
        usWinAscent=940,
        usWinDescent=200,
        sxHeight=560,
        sCapHeight=788,
        fsType=0,
        achVendID="TSQR",
        ulCodePageRange1=0x00000003,  # Bit 0 = Latin 1 (CP1252) + Bit 1 = Latin 2 — CRITICAL for Microsoft Word!
        ulCodePageRange2=0x00000000,
    )
    fb.font["OS/2"].recalcUnicodeRanges(fb.font)
    fb.font["head"].macStyle = 0x01 if is_bold else 0x00
    fb.setupPost()

    # Standard Windows gasp table for crisp DirectWrite / ClearType anti-aliasing
    gasp = newTable("gasp")
    gasp.gaspRange = {0xFFFF: 0x000F}
    fb.font["gasp"] = gasp

    # Standard OpenType DSIG stub (Google Fonts gftools standard — ensures Microsoft Word activates OpenType!)
    dsig = newTable("DSIG")
    dsig.ulVersion = 1
    dsig.usFlag = 0
    dsig.usNumSigs = 0
    dsig.signatureRecords = []
    fb.font["DSIG"] = dsig

    fea = generate_v30_fea(specs)
    if engine_mode == "shu" and style_name == "Regular":
        (Path(__file__).resolve().parent / "tsquare_grammar.fea").write_text(fea, encoding="utf-8")
    addOpenTypeFeaturesFromString(fb.font, fea)

    # Valid GDEF table (GlyphClassDef) attached AFTER feaLib build for rock-solid Word / DirectWrite shaping
    gdef = newTable("GDEF")
    gdef.table = otTables.GDEF()
    gdef.table.Version = 0x00010000
    gcd = otTables.GlyphClassDef()
    gcd.classDefs = {gn: 1 for gn in glyph_order if gn != ".notdef"}
    gdef.table.GlyphClassDef = gcd
    fb.font["GDEF"] = gdef

    fb.font.save(str(out_path))
    fb.font.flavor = "woff"
    woff_path = WOFF_DIR / out_path.with_suffix(".woff").name
    fb.font.save(str(woff_path))
    fb.font.flavor = None
    print(f"Built {out_path.name} ({family_name} {style_name}, {len(glyph_order)} glyphs, {out_path.stat().st_size/1024:.1f} KB + {woff_path.name} {woff_path.stat().st_size/1024:.1f} KB) in {time.time()-t0:.2f}s")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--families", default="all", help="Comma-separated subset: press,metric,slab,roman or all")
    args = ap.parse_args()
    sel = {"press", "metric", "slab", "roman"} if args.families == "all" else {s.strip().lower() for s in args.families.split(",")}

    if "press" in sel:
        # 1. Tsquare Press (词方刻本 · Woodblock Calligraphic Serif) Regular 400 & Bold 700
        build_font(OUT_DIR / "TsquarePress-Regular.ttf",  engine_mode="shu",   family_name="Tsquare Press",  style_name="Regular", weight_class=400, weight_boost=1.00)
        build_font(OUT_DIR / "TsquarePress-Bold.ttf",     engine_mode="shu",   family_name="Tsquare Press",  style_name="Bold",    weight_class=700, weight_boost=1.28)
    if "metric" in sel:
        # 2. Tsquare Metric (词方尺规 · 18°/14° Chisel-Bevel Sans) Regular 400 & Bold 700
        build_font(OUT_DIR / "TsquareMetric-Regular.ttf", engine_mode="hei",   family_name="Tsquare Metric", style_name="Regular", weight_class=400, weight_boost=1.00)
        build_font(OUT_DIR / "TsquareMetric-Bold.ttf",    engine_mode="hei",   family_name="Tsquare Metric", style_name="Bold",    weight_class=700, weight_boost=1.28)
    if "slab" in sel:
        # 3. Tsquare Slab (词方圆衬 · Warm Rounded Woodblock Slab-Serif) Regular 400 & Bold 700
        build_font(OUT_DIR / "TsquareSlab-Regular.ttf",   engine_mode="slab",  family_name="Tsquare Slab",   style_name="Regular", weight_class=400, weight_boost=1.00)
        build_font(OUT_DIR / "TsquareSlab-Bold.ttf",      engine_mode="slab",  family_name="Tsquare Slab",   style_name="Bold",    weight_class=700, weight_boost=1.22)
    if "roman" in sel:
        # 4. Tsquare Roman (词方刊本 · High-Contrast Modern Didone Editorial Serif) Regular 400 & Bold 700
        build_font(OUT_DIR / "TsquareRoman-Regular.ttf",  engine_mode="roman", family_name="Tsquare Roman",  style_name="Regular", weight_class=400, weight_boost=1.00)
        build_font(OUT_DIR / "TsquareRoman-Bold.ttf",     engine_mode="roman", family_name="Tsquare Roman",  style_name="Bold",    weight_class=700, weight_boost=1.26)
