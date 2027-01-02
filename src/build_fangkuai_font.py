"""
Tsquare Type System v8.0 — 词方字族 (Word², English Squared.)
Independently engineered OpenType English Square Word families (SIL OFL 1.1):
  1. Tsquare Press  (词方刻本 — Woodblock Calligraphic Serif):     Regular 400 & Bold 700 (.ttf + .woff + .woff2)
  2. Tsquare Metric (词方尺规 — 18°/14° Chisel-Bevel Sans):        Regular 400 & Bold 700 (.ttf + .woff + .woff2)
  3. Tsquare Slab   (词方圆衬 — Warm Rounded Woodblock Slab):      Regular 400 & Bold 700 (.ttf + .woff + .woff2)
  4. Tsquare Roman  (词方刊本 — High-Contrast Didone Serif):       Regular 400 & Bold 700 (.ttf + .woff + .woff2)
  Optional Experimental Prototypes:
  5. Tsquare Pixel  (词方像素 — 16x16 Crisp Pixel Square Grid)
  6. Tsquare Seal   (词方篆印 — Monoline Small-Seal Epigraphic Square)

OpenType Modes:
  - Default (ccmp / rclt / liga / calt + kern): Uniform intra-word weight, symmetric 80u outer margins,
    automatic folding, morpheme/CamelCase splitting, accented Latin-1 folding, smart quotes, auto-ellipsis,
    and optical numeric colon.
  - vert / vrt2 / vkrn + vhea / vmtx: Native top-to-bottom vertical typesetting with upright square blocks
    and authentic vertical punctuation forms (﹁﹂︵︶│⋮).
  - ss01: Optional Progressive Intra-Word Weight Decay
  - ss02: Optional Chinese-Grid Tight Spacing
  - ss03: Optional Uniform Case Weight (disables ALL-CAPS bold emphasis)
  - ss04: Optional Non-Enclosed O & U (left-right layout)
  - ss05: Optional Squared Numerals (folds 2/3/4-digit numbers & years like 2027 into 1:1 square blocks)
  - ss06: Optional Two-Sided Enclosures Only (cancels all >=3-sided enclosures O/U/C/G/H/M; preserves P/F/L; uses O1 & G1)
"""

import argparse
import math
import time
from pathlib import Path
import skia

from fontTools.fontBuilder import FontBuilder
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import newTable
from fontTools.ttLib.tables import otTables, ttProgram
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphComponent

import stroke_engine as shu_eng
import heiti_engine as hei_eng
import slab_engine as slab_eng
import roman_engine as roman_eng
import extra_glyphs
import bespoke_words as bw

OUT_DIR = Path(__file__).resolve().parent.parent / "fonts" / "ttf"
WOFF_DIR = Path(__file__).resolve().parent.parent / "fonts" / "webfonts"
OUT_DIR.mkdir(parents=True, exist_ok=True)
WOFF_DIR.mkdir(parents=True, exist_ok=True)

ALPHA = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
LOWER = list("abcdefghijklmnopqrstuvwxyz")
DIGITS = list("0123456789")

# Full Latin-1 Supplement accented letters -> lossless Unicode glyph names normalized in OpenType!
ACCENT_UPPER = [
    (0x00C0, "Agrave", "A"), (0x00C1, "Aacute", "A"), (0x00C2, "Acircumflex", "A"),
    (0x00C3, "Atilde", "A"), (0x00C4, "Adieresis", "A"), (0x00C5, "Aring", "A"),
    (0x00C7, "Ccedilla", "C"),
    (0x00C8, "Egrave", "E"), (0x00C9, "Eacute", "E"), (0x00CA, "Ecircumflex", "E"), (0x00CB, "Edieresis", "E"),
    (0x00CC, "Igrave", "I"), (0x00CD, "Iacute", "I"), (0x00CE, "Icircumflex", "I"), (0x00CF, "Idieresis", "I"),
    (0x00D1, "Ntilde", "N"),
    (0x00D2, "Ograve", "O"), (0x00D3, "Oacute", "O"), (0x00D4, "Ocircumflex", "O"),
    (0x00D5, "Otilde", "O"), (0x00D6, "Odieresis", "O"), (0x00D8, "Oslash", "O"),
    (0x00D9, "Ugrave", "U"), (0x00DA, "Uacute", "U"), (0x00DB, "Ucircumflex", "U"), (0x00DC, "Udieresis", "U"),
    (0x00DD, "Yacute", "Y"), (0x0178, "Ydieresis", "Y"),
]
ACCENT_LOWER = [
    (0x00E0, "agrave", "a"), (0x00E1, "aacute", "a"), (0x00E2, "acircumflex", "a"),
    (0x00E3, "atilde", "a"), (0x00E4, "adieresis", "a"), (0x00E5, "aring", "a"),
    (0x00E7, "ccedilla", "c"),
    (0x00E8, "egrave", "e"), (0x00E9, "eacute", "e"), (0x00EA, "ecircumflex", "e"), (0x00EB, "edieresis", "e"),
    (0x00EC, "igrave", "i"), (0x00ED, "iacute", "i"), (0x00EE, "icircumflex", "i"), (0x00EF, "idieresis", "i"),
    (0x00F1, "ntilde", "n"),
    (0x00F2, "ograve", "o"), (0x00F3, "oacute", "o"), (0x00F4, "ocircumflex", "o"),
    (0x00F5, "otilde", "o"), (0x00F6, "odieresis", "o"), (0x00F8, "oslash", "o"),
    (0x00F9, "ugrave", "u"), (0x00FA, "uacute", "u"), (0x00FB, "ucircumflex", "u"), (0x00FC, "udieresis", "u"),
    (0x00FD, "yacute", "y"), (0x00FF, "ydieresis", "y"),
]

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
TALL_NO_I = ["B", "D", "E", "J", "K", "N", "Q", "R", "S"]
NO_I = [c for c in ALPHA if c != "I"]
TOP_CAP = ["A", "T", "V", "W", "X", "Y", "Z"]
A4_LEAD = list(ALPHA)
A4_DOUBLES = list("EADGLMNPRST")  # Excludes O (OO uses dedicated Twin-Window OO/Y!) & I
VOWELS = list("AEIOUY")
CONSONANTS = list("BCDFGHJKLMNPQRSTVWXZ")
CONSONANTS_SFX = list("BCDFGHJKLMNPQRSTVWZ")  # Excludes X (/ks/) so TAXATION stays TAX+ATION!

ADV_SQ = 1000
ADV_LCR = 1045
ADV_W6 = 1090
# Symmetric 80u outer margins on multi-block words (eliminates 48u left overhang & uneven ss02/CJK spacing!)
# Internal block coupling is handled cleanly via GPOS kern (`pos _LINK_ <0 0 -92 0>;`) & vkrn!
ADV_K = 866
ADV_K_LCR = 906
ADV_K6 = 953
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


def build_v30_slots(engine_mode: str = "shu", weight_boost: float = 1.00):
    """
    Returns (specs, vshift_groups):
      - specs[slot_name] = (kind, rect, adv, letters, wm)
      - vshift_groups[slot_name] = block_adv_for_vertical_centering (only for adv == 0 overlay slots!)
    """
    specs = {}
    vshift_map: dict[str, int] = {}
    slot_ref_boxes: dict[str, list[tuple[float, float, float, float]]] = {}
    is_hei = engine_mode in ("hei", "slab", "pixel", "seal")

    # Bold-aware ALL-CAPS damping: prevents Slab Bold / Bold 700 ALL-CAPS from clogging counters!
    caps_damp = (1.0 / (weight_boost ** 0.58)) if weight_boost > 1.08 else 1.0
    if engine_mode == "slab" and weight_boost > 1.08:
        caps_damp *= 0.94

    # Distinct Family Spatial DNA (独立中宫与空间性格 + Plan-B 1.15x-1.30x Balanced Enclosure Optical Harmony):
    #   Press (shu):   Classic Ming bookblock (S=0.934, g=40, moderated enc_boost=0.86)
    #   Metric (hei):  Modern Swiss large-zhonggong (S=0.962, tight g=30, moderated enc_boost=0.84)
    #   Slab (slab):   Broad grounded woodblock (S=0.950, g=36, moderated enc_boost=0.84)
    #   Roman (roman): Haute-couture editorial poise (S=0.946, sx=0.974, airy g=46, moderated enc_boost=0.85)
    #   Seal (seal):   Pure 1:1 epigraphic square seal stamp canon (S=0.972, g=26, moderated enc_boost=0.85)
    DNA = {
        "shu":   {"S_CJK": 0.934, "sx_fam": 1.000, "g": 40.0, "lx_sym": 382, "enc_boost": 0.86},
        "hei":   {"S_CJK": 0.962, "sx_fam": 1.000, "g": 30.0, "lx_sym": 390, "enc_boost": 0.84},
        "slab":  {"S_CJK": 0.950, "sx_fam": 1.000, "g": 36.0, "lx_sym": 384, "enc_boost": 0.84},
        "roman": {"S_CJK": 0.946, "sx_fam": 0.974, "g": 46.0, "lx_sym": 380, "enc_boost": 0.85},
        "pixel": {"S_CJK": 0.944, "sx_fam": 1.000, "g": 38.0, "lx_sym": 382, "enc_boost": 1.00},
        "seal":  {"S_CJK": 0.972, "sx_fam": 1.000, "g": 26.0, "lx_sym": 386, "enc_boost": 0.85},
    }[engine_mode]
    in_m34 = 1.06 if weight_boost <= 1.08 else 1.02
    in_m5  = 1.04 if weight_boost <= 1.08 else 1.00

    if is_hei:
        CURVES = {
            "uni":  {"solo": 0.94, "2a": 0.96, "2b": 0.96, 1: 0.97, 2: 0.97, 3: 0.97, 4: 0.97, "nest_l": 0.92},
            "std":  {"solo": 0.90, "2a": 1.00, "2b": 0.75, 1: 1.38, 2: 1.15, 3: 0.94, 4: 0.75, "nest_l": 1.08},
            "lead": {"solo": 1.02, "2a": 1.10, "2b": 0.84, 1: 1.38, 2: 1.16, 3: 0.96, 4: 0.84, "nest_l": 1.08},
            "cont": {"solo": 0.82, "2a": 0.86, "2b": 0.73, 1: 0.86, 2: 0.79, 3: 0.73, 4: 0.68, "nest_l": 0.78},
            "caps": {k: v * caps_damp for k, v in {"solo": 1.44, "2a": 1.50, "2b": 1.50, 1: 1.46, 2: 1.42, 3: 1.40, 4: 1.38, "nest_l": 1.36}.items()},
        }
        CAVS = {
            "c": ((222, 102, 918, 698), (222, 102, 1028, 698)),
            "f": ((248, -38, 928, 698), (248, -38, 1038, 698)),
            "g": ((222, 102, 728, 698), (222, 102, 838, 698)),
            "l": ((236, 98, 926, 812),  (236, 98, 1036, 812)),
            "h": ((222, -38, 778, 558), (222, -38, 888, 558)),
            "o": ((222, 106, 778, 694), (222, 106, 888, 694)),
        }
        if engine_mode == "slab":
            # Extra cushion clearance for rounded Bold slab serifs on F top, L floor & H inner walls
            CAVS["f"] = ((256, -38, 924, 676), (256, -38, 1034, 676))
            CAVS["l"] = ((240, 116, 924, 810), (240, 116, 1034, 810))
            CAVS["h"] = ((228, -32, 772, 554), (228, -32, 882, 554))
        elif engine_mode == "hei":
            # Sleek tight Swiss cavity fit
            CAVS["c"] = ((216, 98, 924, 702), (216, 98, 1034, 702))
            CAVS["f"] = ((248, -40, 932, 696), (248, -40, 1042, 696))
            CAVS["l"] = ((230, 94, 930, 816), (230, 94, 1040, 816))
        CAV_U3 = (248, 122, 752, 780)
        CAV_P = (184, -40, 945, 514) if engine_mode == "seal" else ((196, -40, 945, 514) if engine_mode == "hei" else (224, -40, 945, 514))
        IN1 = {
            "c": (232, 108, 882, 692),
            "f": (254, -34, 902, 690),
            "g": (232, 108, 732, 692),
            "l": (242, 100, 892, 796),
            "p": (CAV_P[0] + 10, -36, 908, 514),
            "u": (256, 126, 744, 772),
        }
    else:
        CURVES = {
            "uni":  {"solo": 0.94, "2a": 0.96, "2b": 0.96, 1: 0.97, 2: 0.97, 3: 0.97, 4: 0.97, "nest_l": 0.92},
            "std":  {"solo": 0.90, "2a": 1.00, "2b": 0.76, 1: 1.36, 2: 1.15, 3: 0.94, 4: 0.76, "nest_l": 1.08},
            "lead": {"solo": 1.02, "2a": 1.10, "2b": 0.85, 1: 1.36, 2: 1.15, 3: 0.96, 4: 0.84, "nest_l": 1.08},
            "cont": {"solo": 0.82, "2a": 0.86, "2b": 0.74, 1: 0.86, 2: 0.80, 3: 0.74, 4: 0.69, "nest_l": 0.78},
            "caps": {k: v * caps_damp for k, v in {"solo": 1.46, "2a": 1.54, "2b": 1.54, 1: 1.48, 2: 1.44, 3: 1.42, 4: 1.40, "nest_l": 1.38}.items()},
        }
        CAVS = {
            "c": ((218, 80, 918, 720),  (218, 80, 1028, 720)),
            "f": ((246, -38, 928, 718), (246, -38, 1038, 718)),
            "g": ((218, 80, 724, 720),  (218, 80, 834, 720)),
            "l": ((234, 80, 926, 814),  (234, 80, 1036, 814)),
            "h": ((220, -38, 780, 570), (220, -38, 890, 570)),
            "o": ((220, 88, 780, 712),  (220, 88, 890, 712)),
        }
        if engine_mode == "roman":
            # Haute-couture tightened inner zhonggong: airy magazine-grade whitespace + zero Didone serif kiss!
            CAVS = {
                "c": ((232, 92, 906, 708),  (232, 92, 1016, 708)),
                "f": ((260, -28, 914, 706), (260, -28, 1024, 706)),
                "g": ((232, 92, 716, 708),  (232, 92, 826, 708)),
                "l": ((248, 96, 912, 804),  (248, 96, 1022, 804)),
                "h": ((238, -28, 762, 558), (238, -28, 872, 558)),
                "o": ((234, 100, 766, 700), (234, 100, 876, 700)),
            }
        CAV_U3 = (254, 114, 746, 774) if engine_mode == "roman" else (248, 106, 752, 780)
        CAV_P = (236, -32, 934, 514) if engine_mode == "roman" else (210, -40, 945, 520)
        IN1 = {
            "c": (228, 86, 882, 714),
            "f": (252, -34, 902, 710),
            "g": (228, 86, 732, 714),
            "l": (240, 82, 892, 798),
            "p": (CAV_P[0] + 10, -36, 908, CAV_P[3]),
            "u": (256, 112, 744, 772),
        }

    S_CJK = DNA["S_CJK"]
    SX_FAM = DNA["sx_fam"]
    CAV_G = DNA["g"]
    ENC_BOOST = DNA["enc_boost"]
    CY_CJK = 368.0

    def _tx_rect(box, sx=1.0, raw_box=False):
        x0, y0, x1, y1 = box
        if not raw_box:
            y0 = CY_CJK + (y0 - 400.0) * S_CJK
            y1 = CY_CJK + (y1 - 400.0) * S_CJK
            if sx != 1.0:
                x0 = 80.0 + (x0 - 55.0) * (sx * S_CJK * SX_FAM)
                x1 = 80.0 + (x1 - 55.0) * (sx * S_CJK * SX_FAM)
            else:
                x0 = 500.0 + (x0 - 500.0) * (S_CJK * SX_FAM)
                x1 = 500.0 + (x1 - 500.0) * (S_CJK * SX_FAM)
        return (x0, y0, x1, y1)

    def add(name, box, adv, letters=ALPHA, kind="letter", role="std", stage=4, sx=1.0, raw_box=False, blk_adv=None, wm_mult=1.0, ref_boxes=None):
        rect = _tx_rect(box, sx=sx, raw_box=raw_box)
        eb = ENC_BOOST if kind == "enclosure" else 1.0
        wm = weight_boost * CURVES[role][stage] * eb * wm_mult
        specs[name] = (kind, rect, adv, letters, wm)
        if adv == 0 and blk_adv is not None:
            vshift_map[name] = blk_adv
        if ref_boxes is not None:
            slot_ref_boxes[name] = [_tx_rect(rb, sx=sx, raw_box=raw_box) for rb in ref_boxes]

    def register_family(sfx: str, role: str, sx: float, adv_sq: int, adv_w6: int, adv_lcr: int):
        add(f"solo{sfx}", (125, -15, 875, 815), adv_sq, role=role, stage="solo", sx=sx)

        if sfx in ("", "_ac"):
            ap_role = "caps" if sfx == "_ac" else "uni"
            add(f"apos_pre{sfx}", (72, -38, 492, 774), 535, role=ap_role, stage="solo", raw_box=True)
            add(f"apos_1{sfx}",   (32, -38, 432, 774), 480, role=ap_role, stage="solo", raw_box=True)
            add(f"l2_ap{sfx}",    (32, -38, 336, 774), 0,   role=ap_role, stage="2a",   raw_box=True, blk_adv=690)
            add(f"r2_ap{sfx}",    (364, -38, 646, 774), 690, role=ap_role, stage="2b",   raw_box=True)
            add(f"alnum_1{sfx}",  (52, -10, 528, 742), 580, role=ap_role, stage="2a",   raw_box=True)

        if sfx in ("_k1", "_dk1"):
            # Sleek 1-letter CamelCase prefix (iPhone, iPad, iOS, eBay, xRay — zero empty hole!)
            add(f"camel1{sfx}", (80, -38, 500, 774), 580, role=role, stage="solo", raw_box=True)

        is_sym = role in ("caps", "uni")
        mid_x2 = 480 if is_sym else 508
        add(f"l2{sfx}", (55, -45, mid_x2, 845), 0, role=role, stage="2a", sx=sx, blk_adv=adv_sq)
        add(f"r2{sfx}", (mid_x2 + 44, -45, 945, 845), adv_sq, role=role, stage="2b", sx=sx)
        mid_y2 = 422 if is_sym else 402
        add(f"t2{sfx}", (55, mid_y2, 945, 845), 0, role=role, stage="2a", sx=sx, blk_adv=adv_sq)
        add(f"b2{sfx}", (55, -45, 945, mid_y2 - 44), adv_sq, role=role, stage="2b", sx=sx)

        add(f"enc2_cfg{sfx}", (55, -45, 945, 845), 0, letters=ENC_C + ENC_F + ENC_G, kind="enclosure", role=role, stage="2a", sx=sx, blk_adv=adv_sq)
        add(f"enc2_l{sfx}", (55, -45, 945, 845), 0, letters=ENC_L, kind="enclosure", role=role, stage="2a", sx=sx, blk_adv=adv_sq)
        add(f"enc2_p{sfx}", (55, -45, 945, 845), 0, letters=ENC_P, kind="enclosure", role=role, stage="2a", sx=sx, blk_adv=adv_sq)
        add(f"enc2_u{sfx}", (55, -45, 945, 845), 0, letters=ENC_U, kind="enclosure", role=role, stage="2a", sx=sx, blk_adv=adv_sq)
        for pfx, bx in IN1.items():
            add(f"in_{pfx}_1{sfx}", bx, adv_sq, role=role, stage="2b", sx=sx)

        add(f"enc_cfg{sfx}", (55, -45, 945, 845), 0, letters=ENC_C + ENC_F + ENC_G, kind="enclosure", role=role, stage=1, sx=sx, blk_adv=adv_sq)
        add(f"enc_l{sfx}", (55, -45, 945, 845), 0, letters=ENC_L, kind="enclosure", role=role, stage=1, sx=sx, blk_adv=adv_sq)
        add(f"enc_h{sfx}", (55, -45, 945, 845), 0, letters=ENC_H, kind="enclosure", role=role, stage=1, sx=sx, blk_adv=adv_sq)
        add(f"enc_o{sfx}", (55, -45, 945, 845), 0, letters=ENC_O, kind="enclosure", role=role, stage=1, sx=sx, blk_adv=adv_sq)
        add(f"enc_p{sfx}", (55, -45, 945, 845), 0, letters=ENC_P, kind="enclosure", role=role, stage=1, sx=sx, blk_adv=adv_sq)
        add(f"enc_u{sfx}", (55, -45, 945, 845), 0, letters=ENC_U, kind="enclosure", role=role, stage=1, sx=sx, blk_adv=adv_sq)

        add(f"enc6_cfg{sfx}", (55, -45, 1055, 845), 0, letters=ENC_C + ENC_F + ENC_G, kind="enclosure", role=role, stage=1, sx=sx, blk_adv=adv_w6)
        add(f"enc6_l{sfx}", (55, -45, 1055, 845), 0, letters=ENC_L, kind="enclosure", role=role, stage=1, sx=sx, blk_adv=adv_w6)
        add(f"enc6_h{sfx}", (55, -45, 1055, 845), 0, letters=ENC_H, kind="enclosure", role=role, stage=1, sx=sx, blk_adv=adv_w6)
        add(f"enc6_o{sfx}", (55, -45, 1055, 845), 0, letters=ENC_O, kind="enclosure", role=role, stage=1, sx=sx, blk_adv=adv_w6)

        ux0, uy0, ux1, uy1 = CAV_U3
        umx_3 = 0.5 * (ux0 + ux1)
        add(f"in_u_l{sfx}", (ux0, uy0, umx_3 - 19.0, uy1), 0, role=role, stage=2, sx=sx, blk_adv=adv_sq, wm_mult=in_m34)
        add(f"in_u_r{sfx}", (umx_3 + 19.0, uy0, ux1, uy1), adv_sq, role=role, stage=3, sx=sx, wm_mult=in_m34)

        px0, py0, px1, py1 = CAV_P
        pmx = 0.5 * (px0 + px1)
        gp2 = 36.0
        add(f"in_p_l{sfx}", (px0, py0, pmx - gp2 * 0.5, py1), 0, role=role, stage=2, sx=sx, blk_adv=adv_sq, wm_mult=in_m34)
        add(f"in_p_r{sfx}", (pmx + gp2 * 0.5, py0, px1, py1), adv_sq, role=role, stage=3, sx=sx, wm_mult=in_m34)
        gp3 = 26.0
        pw3 = (px1 - px0 - 2.0 * gp3) / 3.0
        add(f"in_p_b1{sfx}", (px0, py0, px0 + pw3, py1), 0, role=role, stage=2, sx=sx, blk_adv=adv_sq, wm_mult=in_m34)
        add(f"in_p_b2{sfx}", (px0 + pw3 + gp3, py0, px0 + 2.0 * pw3 + gp3, py1), 0, role=role, stage=3, sx=sx, blk_adv=adv_sq, wm_mult=in_m34)
        add(f"in_p_b3{sfx}", (px0 + 2.0 * pw3 + 2.0 * gp3, py0, px1, py1), adv_sq, role=role, stage=4, sx=sx, wm_mult=in_m34)

        fx0, fy0, fx1, fy1 = CAVS["f"][0]
        l_box_f = (fx0 + (18 if is_hei else 10), fy0, fx1, fy1)
        add(f"in_fl_enc{sfx}", l_box_f, 0, letters=["L"], kind="enclosure", role=role, stage="nest_l", sx=sx, blk_adv=adv_sq, wm_mult=1.06)
        flx0, fly0 = l_box_f[0] + (146 if is_hei else 140), l_box_f[1] + (152 if is_hei else 124)
        flx1, fly1 = l_box_f[2] - 16, l_box_f[3] - 4
        flmx, flg = 0.5 * (flx0 + flx1), 30.0
        add(f"in_fl_l{sfx}", (flx0, fly0, flmx - flg * 0.5, fly1), 0, role=role, stage=3, sx=sx, blk_adv=adv_sq, wm_mult=in_m34)
        add(f"in_fl_r{sfx}", (flmx + flg * 0.5, fly0, flx1, fly1), adv_sq, role=role, stage=4, sx=sx, wm_mult=in_m34)

        cx0, cy0, cx1, cy1 = CAVS["c"][0]
        l_box_c = (cx0 + (14 if is_hei else 10), cy0 + (14 if is_hei else 12), cx1, cy1 - 4)
        add(f"in_cl_enc{sfx}", l_box_c, 0, letters=["L"], kind="enclosure", role=role, stage="nest_l", sx=sx, blk_adv=adv_sq, wm_mult=1.06)
        clx0, cly0 = l_box_c[0] + (146 if is_hei else 140), l_box_c[1] + (144 if is_hei else 118)
        clx1, cly1 = l_box_c[2] - 16, l_box_c[3] - 4
        clmx, clg = 0.5 * (clx0 + clx1), 30.0
        add(f"in_cl_l{sfx}", (clx0, cly0, clmx - clg * 0.5, cly1), 0, role=role, stage=3, sx=sx, blk_adv=adv_sq, wm_mult=in_m34)
        add(f"in_cl_r{sfx}", (clmx + clg * 0.5, cly0, clx1, cly1), adv_sq, role=role, stage=4, sx=sx, wm_mult=in_m34)

        for ipfx in ("f", "c", "l"):
            ix0, iy0, ix1, iy1 = CAVS[ipfx][0]
            iW = ix1 - ix0
            ig = 28.0
            iw = max(142.0, iW * 0.215)
            iw2 = (iW - iw - 2.0 * ig) * 0.5
            add(f"in_{ipfx}_i1{sfx}", (ix0, iy0, ix0 + iw, iy1), 0, letters=["I"], role=role, stage=2, sx=sx, blk_adv=adv_sq, wm_mult=in_m34)
            add(f"in_{ipfx}_i2{sfx}", (ix0 + iw + ig, iy0, ix0 + iw + ig + iw2, iy1), 0, role=role, stage=3, sx=sx, blk_adv=adv_sq, wm_mult=in_m34)
            add(f"in_{ipfx}_i3{sfx}", (ix0 + iw + 2.0 * ig + iw2, iy0, ix1, iy1), adv_sq, role=role, stage=4, sx=sx, wm_mult=in_m34)
            if engine_mode == "seal":
                # FLOW-Generalized Tri-Column Vertical Stripes inside C / F / L (LOVE, LAZY, FREE, FACE, FROM, CALM, COME, CARE!)
                tg = 24.0
                tw3 = (iW - 2.0 * tg) / 3.0
                add(f"in_{ipfx}_3l{sfx}", (ix0, iy0, ix0 + tw3, iy1), 0, role=role, stage=2, sx=sx, blk_adv=adv_sq, wm_mult=in_m34)
                add(f"in_{ipfx}_3m{sfx}", (ix0 + tw3 + tg, iy0, ix0 + 2.0 * tw3 + tg, iy1), 0, role=role, stage=3, sx=sx, blk_adv=adv_sq, wm_mult=in_m34)
                add(f"in_{ipfx}_3r{sfx}", (ix0 + 2.0 * tw3 + 2.0 * tg, iy0, ix1, iy1), adv_sq, role=role, stage=4, sx=sx, wm_mult=in_m34)

        for pfx, (cav5, cav6) in CAVS.items():
            x0, y0, x1, y1 = cav5
            mx, my = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
            g = CAV_G
            add(f"in_{pfx}_l{sfx}", (x0, y0, mx - g * 0.5, y1), 0, role=role, stage=2, sx=sx, blk_adv=adv_sq, wm_mult=in_m34)
            add(f"in_{pfx}_r{sfx}", (mx + g * 0.5, y0, x1, y1), adv_sq, role=role, stage=3, sx=sx, wm_mult=in_m34)
            add(f"in_{pfx}_t{sfx}", (x0, my + g * 0.5, x1, y1), 0, role=role, stage=2, sx=sx, blk_adv=adv_sq, wm_mult=in_m34)
            add(f"in_{pfx}_bl{sfx}", (x0, y0, mx - g * 0.5, my - g * 0.5), 0, role=role, stage=3, sx=sx, blk_adv=adv_sq, wm_mult=in_m34)
            add(f"in_{pfx}_br{sfx}", (mx + g * 0.5, y0, x1, my - g * 0.5), adv_sq, role=role, stage=4, sx=sx, wm_mult=in_m34)
            add(f"in_{pfx}_tl{sfx}", (x0, my + g * 0.5, mx - g * 0.5, y1), 0, role=role, stage=2, sx=sx, blk_adv=adv_sq, wm_mult=in_m5)
            add(f"in_{pfx}_tr{sfx}", (mx + g * 0.5, my + g * 0.5, x1, y1), 0, role=role, stage=3, sx=sx, blk_adv=adv_sq, wm_mult=in_m5)
            # Full-width bottom slot inside C/F/G/L/H enclosures (powers COOL C[OO/L], Wide-Base Pedestal & FROM!)
            if pfx in ("c", "f", "g", "l", "h"):
                add(f"in_{pfx}_b{sfx}", (x0, y0, x1, my - g * 0.5), adv_sq, letters=ALPHA, role=role, stage=4, sx=sx, wm_mult=in_m34)

            # Default O2 (`GOOD`: enclosed 2-col vertical O/O + tall D) & G2 (`GIVE`/`HIDE`/`MIND`/`OILY`: enclosed narrow I + stacked Y/Z)
            if pfx in ("g", "h", "o"):
                cx0, cy0, cx1, cy1 = (228, 114, 716, 686) if (engine_mode == "slab" and weight_boost > 1.08 and pfx == "g") else (x0, y0, x1, y1)
                if pfx == "g":
                    ow, oh = cx1 - cx0, cy1 - cy0
                    ogx, ogy = 28.0, 64.0
                    w_oo = (ow - ogx) * 0.485
                    omy = 0.5 * (cy0 + cy1)
                    add(f"in_g_ot{sfx}", (cx0, omy + ogy * 0.5, cx0 + w_oo, cy1), 0, letters=["O"], role=role, stage=2, sx=sx, blk_adv=adv_sq, wm_mult=in_m34)
                    add(f"in_g_ob{sfx}", (cx0, cy0, cx0 + w_oo, omy - ogy * 0.5), 0, letters=["O"], role=role, stage=3, sx=sx, blk_adv=adv_sq, wm_mult=in_m34)
                    add(f"in_g_r2{sfx}", (cx0 + w_oo + ogx, cy0, cx1, cy1), adv_sq, letters=["D"], role=role, stage=4, sx=sx, wm_mult=in_m34)
                # G2: +14u left clearance from outer wall to prevent || clutter, narrow matched-weight I + wide stacked Y/Z!
                gx0 = cx0 + 14.0
                giw = cx1 - gx0
                ggx = 28.0 if engine_mode == "seal" else 30.0
                ggy = 34.0
                gwi = max(128.0, giw * (0.295 if engine_mode == "seal" else 0.270))
                gmy = 0.5 * (cy0 + cy1)
                gb_i  = (gx0, cy0, gx0 + gwi, cy1)
                gb_yt = (gx0 + gwi + ggx, gmy + ggy * 0.5, cx1, cy1)
                gb_yb = (gx0 + gwi + ggx, cy0, cx1, gmy - ggy * 0.5)
                add(f"in_{pfx}_gi{sfx}",  gb_i,  0,      letters=["I"], role=role, stage=2, sx=sx, blk_adv=adv_sq, wm_mult=in_m34, ref_boxes=[gb_yt, gb_yb])
                add(f"in_{pfx}_gyt{sfx}", gb_yt, 0,      letters=ALPHA, role=role, stage=3, sx=sx, blk_adv=adv_sq, wm_mult=in_m34)
                add(f"in_{pfx}_gyb{sfx}", gb_yb, adv_sq, letters=ALPHA, role=role, stage=4, sx=sx, wm_mult=in_m34)

            u0, v0, u1, v1 = cav6
            umx, umy = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
            g6 = max(28.0, CAV_G - 4.0)
            cw3 = (u1 - u0 - 2 * g6) / 3.0
            add(f"in6_{pfx}_tl{sfx}", (u0, umy + g6 * 0.5, umx - g6 * 0.5, v1), 0, role=role, stage=2, sx=sx, blk_adv=adv_w6)
            add(f"in6_{pfx}_tr{sfx}", (umx + g6 * 0.5, umy + g6 * 0.5, u1, v1), 0, role=role, stage=3, sx=sx, blk_adv=adv_w6)
            add(f"in6_{pfx}_b1{sfx}", (u0, v0, u0 + cw3, umy - g6 * 0.5), 0, role=role, stage=4, sx=sx, blk_adv=adv_w6)
            add(f"in6_{pfx}_b2{sfx}", (u0 + cw3 + g6, v0, u0 + 2 * cw3 + g6, umy - g6 * 0.5), 0, role=role, stage=4, sx=sx, blk_adv=adv_w6)
            add(f"in6_{pfx}_b3{sfx}", (u0 + 2 * cw3 + 2 * g6, v0, u1, umy - g6 * 0.5), adv_w6, role=role, stage=4, sx=sx)

        lx1 = DNA["lx_sym"] if is_sym else (DNA["lx_sym"] + 20)
        rx0 = lx1 + max(36, int(round(CAV_G + 6)))
        rmx5 = 0.5 * (rx0 + 945)
        add(f"lr_l{sfx}", (55, -45, lx1, 845), 0, role=role, stage=1, sx=sx, blk_adv=adv_sq)
        add(f"lr_rt{sfx}", (rx0, 420, 945, 845), 0, role=role, stage=2, sx=sx, blk_adv=adv_sq)
        add(f"lr_rb{sfx}", (rx0, -45, 945, 376), adv_sq, role=role, stage=3, sx=sx)
        add(f"lr_rbl{sfx}", (rx0, -45, rmx5 - 19, 376), 0, role=role, stage=3, sx=sx, blk_adv=adv_sq)
        add(f"lr_rbr{sfx}", (rmx5 + 19, -45, 945, 376), adv_sq, role=role, stage=4, sx=sx)
        add(f"lr_rtl{sfx}", (rx0, 420, rmx5 - 19, 845), 0, role=role, stage=2, sx=sx, blk_adv=adv_sq)
        add(f"lr_rtr{sfx}", (rmx5 + 19, 420, 945, 845), 0, role=role, stage=3, sx=sx, blk_adv=adv_sq)

        rx1_6 = 1055
        rmx6 = 0.5 * (rx0 + rx1_6)
        g6 = 34
        rw3 = (rx1_6 - rx0 - 2 * g6) / 3.0
        add(f"lr6_rtl{sfx}", (rx0, 420, rmx6 - g6 * 0.5, 845), 0, role=role, stage=2, sx=sx, blk_adv=adv_w6)
        add(f"lr6_rtr{sfx}", (rmx6 + g6 * 0.5, 420, rx1_6, 845), 0, role=role, stage=3, sx=sx, blk_adv=adv_w6)
        add(f"lr6_rb1{sfx}", (rx0, -45, rx0 + rw3, 376), 0, role=role, stage=4, sx=sx, blk_adv=adv_w6)
        add(f"lr6_rb2{sfx}", (rx0 + rw3 + g6, -45, rx0 + 2 * rw3 + g6, 376), 0, role=role, stage=4, sx=sx, blk_adv=adv_w6)
        add(f"lr6_rb3{sfx}", (rx0 + 2 * rw3 + 2 * g6, -45, rx1_6, 376), adv_w6, role=role, stage=4, sx=sx)

        lx0_lcr, lx1_lcr, lg_lcr = 55.0, 995.0, 40.0
        cw_lcr = (lx1_lcr - lx0_lcr - 2.0 * lg_lcr) / 3.0
        add(f"lcr_l{sfx}",   (lx0_lcr, -45.0, lx0_lcr + cw_lcr, 845.0), 0, letters=A4_LEAD, role=role, stage=1, sx=sx, blk_adv=adv_lcr)
        add(f"lcr_mt{sfx}",  (lx0_lcr + cw_lcr + lg_lcr, 422.0, lx0_lcr + 2.0 * cw_lcr + lg_lcr, 845.0), 0, letters=A4_DOUBLES, role=role, stage=2, sx=sx, blk_adv=adv_lcr)
        add(f"lcr_mb{sfx}",  (lx0_lcr + cw_lcr + lg_lcr, -45.0, lx0_lcr + 2.0 * cw_lcr + lg_lcr, 378.0), 0, letters=A4_DOUBLES, role=role, stage=3, sx=sx, blk_adv=adv_lcr)
        # Dedicated O1 vertical twin-O slots with 92u raw vertical gap (~64u crisp white river after O overshoot -> zero digit-8 confusion!)
        add(f"lcr_omt{sfx}", (lx0_lcr + cw_lcr + lg_lcr, 446.0, lx0_lcr + 2.0 * cw_lcr + lg_lcr, 845.0), 0, letters=["O"], role=role, stage=2, sx=sx, blk_adv=adv_lcr)
        add(f"lcr_omb{sfx}", (lx0_lcr + cw_lcr + lg_lcr, -45.0, lx0_lcr + 2.0 * cw_lcr + lg_lcr, 354.0), 0, letters=["O"], role=role, stage=3, sx=sx, blk_adv=adv_lcr)
        add(f"lcr_r{sfx}",   (lx0_lcr + 2.0 * cw_lcr + 2.0 * lg_lcr, -45.0, lx1_lcr, 845.0), adv_lcr, role=role, stage=4, sx=sx)

        add(f"tb_t{sfx}", (55, 468, 945, 845), 0, role=role, stage=1, sx=sx, blk_adv=adv_sq)
        add(f"tb_bl{sfx}", (55, -45, 480, 422), 0, role=role, stage=2, sx=sx, blk_adv=adv_sq)
        add(f"tb_br{sfx}", (520, -45, 945, 422), adv_sq, role=role, stage=3, sx=sx)
        add(f"tb_b3l{sfx}", (55, -45, 326, 422), 0, role=role, stage=3, sx=sx, blk_adv=adv_sq)
        add(f"tb_b3m{sfx}", (364, -45, 636, 422), 0, role=role, stage=4, sx=sx, blk_adv=adv_sq)
        add(f"tb_b3r{sfx}", (674, -45, 945, 422), adv_sq, role=role, stage=4, sx=sx)

        # v8.1 Restrained Optical Refinements (ZERO forced gaps, 100% uniform balanced bottom rows!):
        # Dignified non-pancake triangular crowns for A/V/Y (keeps tb_bl/tb_br & tb_b3l/m/r tightly balanced!)
        add(f"a3_top{sfx}", (140, 460, 860, 845), 0, letters=["A"], role=role, stage=1, sx=sx, blk_adv=adv_sq)
        add(f"v3_top{sfx}", (125, 464, 875, 845), 0, letters=["V"], role=role, stage=1, sx=sx, blk_adv=adv_sq)
        add(f"y3_top{sfx}", (125, 464, 875, 845), 0, letters=["Y"], role=role, stage=1, sx=sx, blk_adv=adv_sq)

        t2_split = 480 if is_sym else 538
        add(f"t2l{sfx}", (55, 468, t2_split, 845), 0, role=role, stage=1, sx=sx, blk_adv=adv_sq)
        add(f"t2r{sfx}", (t2_split + 40, 468, 945, 845), 0, role=role, stage=2, sx=sx, blk_adv=adv_sq)

        q2_split = 480 if is_sym else 516
        add(f"q2_tl{sfx}", (55, 423, q2_split, 845), 0, role=role, stage=1, sx=sx, blk_adv=adv_sq)
        add(f"q2_tr{sfx}", (q2_split + 40, 423, 945, 845), 0, role=role, stage=2, sx=sx, blk_adv=adv_sq)
        add(f"q2_bl{sfx}", (55, -45, 480, 377), 0, role=role, stage=3, sx=sx, blk_adv=adv_sq)
        add(f"q2_br{sfx}", (520, -45, 945, 377), adv_sq, role=role, stage=4, sx=sx)

        # v8.2 Narrow-I Architectural Anti-Void Layouts (1A, 2B, 4, 5 across all 5 families; 6A & 6B in Roman only!):
        is_seal_m = (engine_mode == "seal")
        # 1A: 3-letter X + I + Y -> Tri-Column X | I | Y (BIT, BIG, SIT, SIX, KID; also C/G/H/M/O/U under ss06!)
        # 5B: 3-letter X + Y + I -> Tri-Column X | Y | I (SKI, KOI, DEI; also C/G/H/M/O/U under ss06!)
        if is_seal_m:
            b1a_l = (55, -45, 358, 845)
            add(f"i1a_l{sfx}", b1a_l, 0, letters=NO_I, role=role, stage=1, sx=sx, blk_adv=adv_sq)
            add(f"i1a_i{sfx}", (400, -45, 600, 845), 0, letters=["I"], role=role, stage=2, sx=sx, blk_adv=adv_sq, ref_boxes=[b1a_l])
            add(f"i1a_r{sfx}", (642, -45, 945, 845), adv_sq, role=role, stage=3, sx=sx)
            add(f"i5b_m{sfx}", (400, -45, 703, 845), 0, letters=NO_I, role=role, stage=2, sx=sx, blk_adv=adv_sq)
            add(f"i5b_i{sfx}", (745, -45, 945, 845), adv_sq, letters=["I"], role=role, stage=3, sx=sx, ref_boxes=[b1a_l])
        else:
            b1a_l = (55, -45, 366, 845)
            add(f"i1a_l{sfx}", b1a_l, 0, letters=NO_I, role=role, stage=1, sx=sx, blk_adv=adv_sq)
            add(f"i1a_i{sfx}", (412, -45, 588, 845), 0, letters=["I"], role=role, stage=2, sx=sx, blk_adv=adv_sq, ref_boxes=[b1a_l])
            add(f"i1a_r{sfx}", (634, -45, 945, 845), adv_sq, role=role, stage=3, sx=sx)
            add(f"i5b_m{sfx}", (412, -45, 723, 845), 0, letters=NO_I, role=role, stage=2, sx=sx, blk_adv=adv_sq)
            add(f"i5b_i{sfx}", (769, -45, 945, 845), adv_sq, letters=["I"], role=role, stage=3, sx=sx, ref_boxes=[b1a_l])

        # 2B / G1: 4-letter X + I + Y + Z -> 3-Column X | I | (Y / Z) (BIRD, KING, SIDE; also GIVE/HIDE/MIND/CITY/OILY under ss06/ss04!)
        if is_seal_m:
            b2b_l  = (55, -45, 354, 845)
            b2b_rt = (612, 422, 945, 845)
            add(f"i2b_l{sfx}",  b2b_l, 0, letters=NO_I, role=role, stage=1, sx=sx, blk_adv=adv_sq)
            add(f"i2b_i{sfx}",  (392, -45, 574, 845), 0, letters=["I"], role=role, stage=2, sx=sx, blk_adv=adv_sq, ref_boxes=[b2b_l, b2b_rt])
            add(f"i2b_rt{sfx}", b2b_rt, 0, role=role, stage=3, sx=sx, blk_adv=adv_sq)
            add(f"i2b_rb{sfx}", (612, -45, 945, 378), adv_sq, role=role, stage=4, sx=sx)
        else:
            b2b_l  = (55, -45, 352, 845)
            b2b_rt = (602, 422, 945, 845)
            add(f"i2b_l{sfx}",  b2b_l, 0, letters=NO_I, role=role, stage=1, sx=sx, blk_adv=adv_sq)
            add(f"i2b_i{sfx}",  (394, -45, 560, 845), 0, letters=["I"], role=role, stage=2, sx=sx, blk_adv=adv_sq, ref_boxes=[b2b_l, b2b_rt])
            add(f"i2b_rt{sfx}", b2b_rt, 0, role=role, stage=3, sx=sx, blk_adv=adv_sq)
            add(f"i2b_rb{sfx}", (602, -45, 945, 378), adv_sq, role=role, stage=4, sx=sx)

        # 4: I-Lead 2/3/4-letter single-radical layout (ID, IO, ICE, INK, ILL, ICON, IRON, IDLE, ISLE)
        # 5A: 2-letter X + I weighted mirror layout (AI, BI, DI, KI, MI, SI, TI, WI)
        if is_seal_m:
            b4_r2  = (348, -45, 945, 845)
            b4_rt  = (348, 424, 945, 845)
            b4_rbl = (348, -45, 626, 380)
            b5_l2  = (55, -45, 652, 845)
            add(f"i4_l2{sfx}",  (55, -45, 292, 845), 0, letters=["I"], role=role, stage="2a", sx=sx, blk_adv=adv_sq, ref_boxes=[b4_r2])
            add(f"i4_r2{sfx}",  b4_r2, adv_sq, letters=NO_I, role=role, stage="2b", sx=sx)
            add(f"i4_l3{sfx}",  (55, -45, 292, 845), 0, letters=["I"], role=role, stage=1, sx=sx, blk_adv=adv_sq, ref_boxes=[b4_rt])
            add(f"i4_l4{sfx}",  (55, -45, 292, 845), 0, letters=["I"], role=role, stage=1, sx=sx, blk_adv=adv_sq, ref_boxes=[b4_rt, b4_rbl])
            add(f"i4_rt{sfx}",  b4_rt, 0, role=role, stage=2, sx=sx, blk_adv=adv_sq)
            add(f"i4_rb{sfx}",  (348, -45, 945, 380), adv_sq, role=role, stage=3, sx=sx)
            add(f"i4_rbl{sfx}", b4_rbl, 0, role=role, stage=3, sx=sx, blk_adv=adv_sq)
            add(f"i4_rbr{sfx}", (666, -45, 945, 380), adv_sq, role=role, stage=4, sx=sx)
            add(f"xi2_l{sfx}",  b5_l2, 0, letters=NO_I, role=role, stage="2a", sx=sx, blk_adv=adv_sq)
            add(f"xi2_r{sfx}",  (706, -45, 945, 845), adv_sq, letters=["I"], role=role, stage="2b", sx=sx, ref_boxes=[b5_l2])
        else:
            b4_r2  = (332, -45, 945, 845)
            b4_rt  = (332, 424, 945, 845)
            b4_rbl = (332, -45, 618, 380)
            b5_l2  = (55, -45, 668, 845)
            add(f"i4_l2{sfx}",  (62, -45, 268, 845), 0, letters=["I"], role=role, stage="2a", sx=sx, blk_adv=adv_sq, ref_boxes=[b4_r2])
            add(f"i4_r2{sfx}",  b4_r2, adv_sq, letters=NO_I, role=role, stage="2b", sx=sx)
            add(f"i4_l3{sfx}",  (62, -45, 268, 845), 0, letters=["I"], role=role, stage=1, sx=sx, blk_adv=adv_sq, ref_boxes=[b4_rt])
            add(f"i4_l4{sfx}",  (62, -45, 268, 845), 0, letters=["I"], role=role, stage=1, sx=sx, blk_adv=adv_sq, ref_boxes=[b4_rt, b4_rbl])
            add(f"i4_rt{sfx}",  b4_rt, 0, role=role, stage=2, sx=sx, blk_adv=adv_sq)
            add(f"i4_rb{sfx}",  (332, -45, 945, 380), adv_sq, role=role, stage=3, sx=sx)
            add(f"i4_rbl{sfx}", b4_rbl, 0, role=role, stage=3, sx=sx, blk_adv=adv_sq)
            add(f"i4_rbr{sfx}", (658, -45, 945, 380), adv_sq, role=role, stage=4, sx=sx)
            add(f"xi2_l{sfx}",  b5_l2, 0, letters=NO_I, role=role, stage="2a", sx=sx, blk_adv=adv_sq)
            add(f"xi2_r{sfx}",  (732, -45, 938, 845), adv_sq, letters=["I"], role=role, stage="2b", sx=sx, ref_boxes=[b5_l2])

        # 6A & 6B (Tsquare Roman ONLY — haute-couture Didone high-contrast hairline serifs keep narrow I crisp next to vertical stems!)
        if engine_mode == "roman":
            b6a_r = (334, -45, 945, 422)
            add(f"tb_i6a_l{sfx}", (62, -45, 274, 422), 0, letters=["I"], role=role, stage=2, sx=sx, blk_adv=adv_sq, ref_boxes=[b6a_r])
            add(f"tb_i6a_r{sfx}", b6a_r, adv_sq, role=role, stage=3, sx=sx)
            for pfx6, cav6b in [
                ("c", CAVS["c"][0]), ("f", CAVS["f"][0]), ("g", CAVS["g"][0]),
                ("l", CAVS["l"][0]), ("h", CAVS["h"][0]), ("o", CAVS["o"][0]),
                ("p", CAV_P), ("u", CAV_U3),
            ]:
                cx0, cy0, cx1, cy1 = cav6b
                cW = cx1 - cx0; cg = 34.0
                ciw = max(136.0, cW * 0.275)
                b6b_r = (cx0 + ciw + cg, cy0, cx1, cy1)
                add(f"in_{pfx6}_i6l{sfx}", (cx0, cy0, cx0 + ciw, cy1), 0, letters=["I"], role=role, stage=2, sx=sx, blk_adv=adv_sq, wm_mult=in_m34, ref_boxes=[b6b_r])
                add(f"in_{pfx6}_i6r{sfx}", b6b_r, adv_sq, role=role, stage=3, sx=sx, wm_mult=in_m34)

        w3_g = 36
        if is_sym:
            w3 = (1055 - 55 - 2 * w3_g) / 3.0
            add(f"w6_t1{sfx}", (55, 430, 55 + w3, 845), 0, role=role, stage=1, sx=sx, blk_adv=adv_w6)
            add(f"w6_t2{sfx}", (55 + w3 + w3_g, 430, 55 + 2 * w3 + w3_g, 845), 0, role=role, stage=2, sx=sx, blk_adv=adv_w6)
            add(f"w6_t3{sfx}", (55 + 2 * w3 + 2 * w3_g, 430, 1055, 845), 0, role=role, stage=3, sx=sx, blk_adv=adv_w6)
        else:
            t1_end = 55 + 364
            t2_end = t1_end + w3_g + 296
            add(f"w6_t1{sfx}", (55, 430, t1_end, 845), 0, role=role, stage=1, sx=sx, blk_adv=adv_w6)
            add(f"w6_t2{sfx}", (t1_end + w3_g, 430, t2_end, 845), 0, role=role, stage=2, sx=sx, blk_adv=adv_w6)
            add(f"w6_t3{sfx}", (t2_end + w3_g, 430, 1055, 845), 0, role=role, stage=3, sx=sx, blk_adv=adv_w6)
        w3 = (1055 - 55 - 2 * w3_g) / 3.0
        add(f"w6_b1{sfx}", (55, -45, 55 + w3, 384), 0, role=role, stage=4, sx=sx, blk_adv=adv_w6)
        add(f"w6_b2{sfx}", (55 + w3 + w3_g, -45, 55 + 2 * w3 + w3_g, 384), 0, role=role, stage=4, sx=sx, blk_adv=adv_w6)
        add(f"w6_b3{sfx}", (55 + 2 * w3 + 2 * w3_g, -45, 1055, 384), adv_w6, role=role, stage=4, sx=sx)

    register_family("",     role="uni",  sx=1.0,  adv_sq=ADV_SQ, adv_w6=ADV_W6, adv_lcr=ADV_LCR)
    register_family("_k1",  role="uni",  sx=0.84, adv_sq=ADV_K,  adv_w6=ADV_K6, adv_lcr=ADV_K_LCR)
    register_family("_k2",  role="uni",  sx=0.84, adv_sq=ADV_K,  adv_w6=ADV_K6, adv_lcr=ADV_K_LCR)
    register_family("_ac",  role="caps", sx=1.0,  adv_sq=1010,   adv_w6=1120,   adv_lcr=1055)
    register_family("_d",   role="std",  sx=1.0,  adv_sq=ADV_SQ, adv_w6=ADV_W6, adv_lcr=ADV_LCR)
    register_family("_dk1", role="lead", sx=0.84, adv_sq=ADV_K,  adv_w6=ADV_K6, adv_lcr=ADV_K_LCR)
    register_family("_dk2", role="cont", sx=0.84, adv_sq=ADV_K,  adv_w6=ADV_K6, adv_lcr=ADV_K_LCR)

    # Optional ss05: Squared Numerals (2-digit side-by-side, 3-digit tri-column square, 4-digit 2x2 year stamp!)
    add("num_d2l", (55, -45, 480, 845), 0, letters=DIGITS, kind="digit", role="uni", stage="2a", blk_adv=ADV_SQ)
    add("num_d2r", (520, -45, 945, 845), ADV_SQ, letters=DIGITS, kind="digit", role="uni", stage="2b")

    d3_g = 34.0
    d3_w = (945.0 - 55.0 - 2.0 * d3_g) / 3.0
    add("num_d3l", (55.0, -45.0, 55.0 + d3_w, 845.0), 0, letters=DIGITS, kind="digit", role="uni", stage=2, blk_adv=ADV_SQ)
    add("num_d3m", (55.0 + d3_w + d3_g, -45.0, 55.0 + 2.0 * d3_w + d3_g, 845.0), 0, letters=DIGITS, kind="digit", role="uni", stage=2, blk_adv=ADV_SQ)
    add("num_d3r", (55.0 + 2.0 * d3_w + 2.0 * d3_g, -45.0, 945.0, 845.0), ADV_SQ, letters=DIGITS, kind="digit", role="uni", stage=2)

    add("num_q_tl", (55, 426, 480, 845), 0, letters=DIGITS, kind="digit", role="uni", stage=2, blk_adv=ADV_SQ)
    add("num_q_tr", (520, 426, 945, 845), 0, letters=DIGITS, kind="digit", role="uni", stage=2, blk_adv=ADV_SQ)
    add("num_q_bl", (55, -45, 480, 374), 0, letters=DIGITS, kind="digit", role="uni", stage=2, blk_adv=ADV_SQ)
    add("num_q_br", (520, -45, 945, 374), ADV_SQ, letters=DIGITS, kind="digit", role="uni", stage=2)

    return specs, vshift_map, slot_ref_boxes


def generate_v30_fea(specs: dict, vshift_map: dict[str, int], seal_tricol: bool = False, roman_g6: bool = False) -> str:
    bw_w4, bw_w3, bw_w2 = bw.get_bespoke_words("seal" if seal_tricol else "shu")
    bw_all = bw_w4 + bw_w3 + bw_w2
    lines = ["languagesystem DFLT dflt;", "languagesystem latn dflt;", ""]
    lines.append(f"@L = [{' '.join(ALPHA)}];")
    lines.append(f"@LOWER = [{' '.join(LOWER)}];")
    lines.append(f"@DIGITS = [{' '.join('digit_' + d for d in DIGITS)}];")
    lines.append("@ANY_WORD = [@L @LOWER @DIGITS];")
    lines.append("@OPEN_BEFORE = [@L @LOWER @DIGITS parenleft bracketleft braceleft dollar Euro sterling yen numbersign at plus hyphen quotesingle quoteleft];")
    lines.append("@CLOSE_AFTER = [@L @LOWER @DIGITS period comma exclam question semicolon colon ellipsis parenright bracketright braceright percent plus hyphen endash emdash asterisk slash equal quotesingle quoteright numbersign dollar Euro sterling yen degree multiply divide plusminus copyright registered trademark at ampersand];")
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
        lines.append(f"@TALL_NO_I{pfx} = [{' '.join(c + sfx for c in TALL_NO_I)}];")
        lines.append(f"@NO_I{pfx} = [{' '.join(c + sfx for c in NO_I)}];")
        lines.append(f"@TOP_CAP{pfx} = [{' '.join(c + sfx for c in TOP_CAP)}];")
        lines.append(f"@A4_LEAD{pfx} = [{' '.join(c + sfx for c in A4_LEAD)}];")

    lines.append("")

    for sname, (kind, _rect, _adv, letters, _wm) in specs.items():
        if sname.endswith(("_d", "_dk1", "_dk2")):
            continue
        if kind == "digit":
            lines.append(f"lookup to_{sname} {{")
            for d in letters:
                lines.append(f"  sub digit_{d} by digit_{d}.{sname};")
            lines.append(f"}} to_{sname};")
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

    calt_refs = []

    # 0. Lossless Latin-1 Accent Normalization (café, naïve, résumé, über, façade, cliché!)
    lines.append("lookup norm_accents {")
    for _cp, gn, base_ch in ACCENT_UPPER:
        lines.append(f"  sub {gn} by {base_ch};")
    for _cp, gn, base_ch in ACCENT_LOWER:
        lines.append(f"  sub {gn} by {base_ch};")
    lines.append("} norm_accents;")

    # 1. Auto-ellipsis (`...` -> `…`), smart quotes (`"..."` -> `「...」`), decimal dot (`3.14`), numeric colon (`12:30`)!
    lines.append("lookup auto_ellipsis {")
    lines.append("  sub period period period by ellipsis;")
    lines.append("} auto_ellipsis;")

    lines.append("lookup smart_quotes {")
    lines.append("  sub quotedbl' @OPEN_BEFORE by quotedblleft;")
    lines.append("  sub @CLOSE_AFTER quotedbl' by quotedblright;")
    lines.append("} smart_quotes;")

    lines.append("lookup decimal_dot {")
    lines.append("  sub @DIGITS period' @DIGITS by period.west;")
    lines.append("} decimal_dot;")

    lines.append("lookup num_colon {")
    lines.append("  sub @DIGITS colon' @DIGITS by colon.num;")
    lines.append("} num_colon;")

    # 2. Automatic CamelCase splitting (`GitHub`, `OpenType`, `ChatGPT`, `iPhone`, `macOS`)
    lines.append("lookup split_camelcase {")
    lines.append("  sub @LOWER' lookup add_link_lower @L;")
    lines.append("} split_camelcase;")
    calt_refs.extend(["norm_accents", "auto_ellipsis", "smart_quotes", "decimal_dot", "num_colon", "split_camelcase"])

    # 3. ALL-CAPS detection (including ALL-CAPS contractions: DON'T, IT'S, YOU'RE, I'M!) & lowercase normalization
    lines.append("lookup detect_allcaps_seed {")
    lines.append("  ignore sub @LOWER @L';")
    lines.append("  ignore sub @L' @LOWER;")
    lines.append("  ignore sub @L' [quotesingle quoteright] @L @LOWER;")
    lines.append("  sub @L' lookup mark_ac @L' lookup mark_ac;")
    lines.append("  sub @L' lookup mark_ac [quotesingle quoteright] @L;")
    lines.append("} detect_allcaps_seed;")
    lines.append("lookup detect_allcaps_grow {")
    lines.append("  ignore sub @AC @L' @LOWER;")
    lines.append("  sub @AC @L' lookup mark_ac;")
    lines.append("} detect_allcaps_grow;")
    lines.append("lookup detect_allcaps_apos {")
    lines.append("  ignore sub @AC [quotesingle quoteright] @L' @LOWER;")
    lines.append("  sub @AC [quotesingle quoteright] @L' lookup mark_ac;")
    lines.append("  ignore sub @AC [quotesingle quoteright] @AC @L' @LOWER;")
    lines.append("  sub @AC [quotesingle quoteright] @AC @L' lookup mark_ac;")
    lines.append("} detect_allcaps_apos;")

    lines.append("lookup norm_case {")
    lines.append("  sub @LOWER by @L;")
    lines.append("} norm_case;")
    lines.append("lookup mark_contr_apos {")
    lines.append("  sub [@L @AC @DIGITS] [quotesingle quoteright]' [@L @AC] by apos.contr;")
    lines.append("} mark_contr_apos;")
    calt_refs.extend(["detect_allcaps_seed", "detect_allcaps_grow", "detect_allcaps_apos", "norm_case", "mark_contr_apos"])

    # 4. Priority 1 (Morphemes/Compounds) + Priority 2 (Orthographic Syllabification)
    def emit_splits(ac_mode: bool = False):
        tag = "_ac" if ac_mode else ""
        ar = "@AC" if ac_mode else "@L"
        ins = "add_link_after_ac" if ac_mode else "add_link_after"
        cf = (lambda c: f"{c}.ac") if ac_mode else (lambda c: c)

        lines.append(f"lookup split_exact{tag} {{")
        for left, right in [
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
            # v8.0 splitting precision polish:
            ("PUMP", "KIN"), ("PHAR", "MACY"), ("ORDI", "NARY"), ("NATION", "AL"),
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
        for tail in ("ATION", "ITION", "UTION"):
            sp = f"{csfx} " + " ".join(cf(x) for x in tail)
            lines.append(f"  ignore sub {ar} {ar} {ar}' {sp} {ar};")
            lines.append(f"  sub {ar} {ar} {ar}' lookup {ins} {sp};")
        lines.append(f"}} split_sfx6{tag};")

        lines.append(f"lookup split_sfx6_c2{tag} {{")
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
        sp_list = " ".join(cf(x) for x in "LIST")
        lines.append(f"  ignore sub {ar} {ar} {ac}' {sp_list} {ar};")
        lines.append(f"  sub {ar} {ar} {ac}' lookup {ins} {sp_list};")
        lines.append(f"}} split_sfx4{tag};")

        lines.append(f"lookup split_sfx3{tag} {{")
        lines.append(f"  ignore sub {cf('H')} {cf('O')} {cf('N')}' {cf('E')} {cf('S')} {cf('T')};")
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
        lines.append(f"  ignore sub {ps} {cf('D')} {cf('E')} {cf('R')};")
        lines.append(f"  ignore sub {ar} {ps} {ar} {ar} {ar} {ar} {ar};")
        lines.append(f"  sub {ps} lookup {ins} {ar} {ar} {ar} {ar} {ar};")
        lines.append(f"}} split_pfx2{tag};")

        # Post-prefix exact roots (catches EXTRA|ORDI|NARY and INTER|NATION|AL cleanly!)
        lines.append(f"lookup split_post_exact{tag} {{")
        for left, right in [("ORDI", "NARY"), ("NATION", "AL")]:
            lp = [cf(x) for x in left[:-1]]
            ls = (" ".join(lp) + " " if lp else "") + f"{cf(left[-1])}'"
            rs = " ".join(cf(x) for x in right)
            lines.append(f"  ignore sub {ar} {ls} {rs};")
            lines.append(f"  ignore sub {ls} {rs} {ar};")
            lines.append(f"  sub {ls} lookup {ins} {rs};")
        lines.append(f"}} split_post_exact{tag};")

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
                ui = "@UI_AC" if ac_mode else "@UI"
                b.append(f"  ignore sub {pre_ui} {ui}' {cf('G')} {cf('H')} {av}{ts_sp};")
                for lp in l_pats:
                    for o1, o2 in onset_pats:
                        b.append(f"  sub {lp} lookup {ins} {o1} {o2} {av}{ts_sp};")
                add_lkp(f"syll_{stage}_onset_p{p}{tag}", b)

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
                        pre_tch = (" ".join([ar] * (p - 3)) + " ") if p > 3 else ""
                        t1, t2, t3 = cf("T"), cf("C"), cf("H")
                        b.extend([
                            f"  ignore sub {ar} {pre_tch}{t1} {t2} {t3}' {ar}{ts_sp};",
                            f"  sub {pre_tch}{t1} {t2} {t3}' lookup {ins} {ar}{ts_sp};",
                        ])
                    add_lkp(f"syll_{stage}_coda_p{p}{tag}", b)

            for p in pos_order:
                rem = min_len - p
                if rem < 2:
                    continue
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

        lines.append(f"lookup chunk_14plus{tag} {{")
        lines.append(f"  sub {ar} {ar} {ar} {ar}' lookup {ins} " + " ".join([ar] * 10) + ";")
        lines.append(f"}} chunk_14plus{tag};")
        syll_refs.append(f"chunk_14plus{tag}")

        emit_syll_stage("11", 11, [4, 5, 3])
        lines.append(f"lookup chunk_11_13{tag} {{")
        lines.append(f"  ignore sub {ar} {ar} {ar} {ar}' " + " ".join([ar] * 8) + ";")
        lines.append(f"  sub {ar} {ar} {ar}' lookup {ins} " + " ".join([ar] * 8) + ";")
        lines.append(f"}} chunk_11_13{tag};")
        syll_refs.append(f"chunk_11_13{tag}")

        emit_syll_stage("9", 9, [4, 5, 3], exact_len_pos={3: 9}, include_coda=True)
        emit_syll_stage("9p6", 9, [6])
        lines.append(f"lookup chunk_9_10{tag} {{")
        lines.append(f"  ignore sub {ar} {ar} {ar} {ar} {ar}' " + " ".join([ar] * 5) + ";")
        lines.append(f"  sub {ar} {ar} {ar} {ar}' lookup {ins} " + " ".join([ar] * 5) + ";")
        lines.append(f"}} chunk_9_10{tag};")
        syll_refs.append(f"chunk_9_10{tag}")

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
            f"split_pfx3{tag}", f"split_pfx2{tag}", f"split_post_exact{tag}",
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
        tl = f"@TALL_LEFT{cf}"; tni = f"@TALL_NO_I{cf}"; noi = f"@NO_I{cf}"; tc = f"@TOP_CAP{cf}"
        fl = f"@{cf[1:]}" if cf else "@L"
        dot_tag = {"_LK1": ".lk1", "_LK2": ".lk2", "_AC": ".ac", "": ""}[cf]
        ch_l, ch_i, ch_o = f"L{dot_tag}", f"I{dot_tag}", f"O{dot_tag}"
        ap_sfx = "_ac" if tag_name == "ac" else ""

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

        def _c(ch: str) -> str:
            return f"{ch}{dot_tag}"

        # v8.2 Whole-Word Architectural Bespoke Ligatures (4 -> 3 -> 2; runs cleanly after longer shapes!)
        lines.append(f"lookup bespoke4_{tag_name} {{")
        for w4 in bw_w4:
            seq = " ".join(_c(ch) for ch in w4)
            lines.append(f"  sub {seq} by w_{w4}{sfx};")
        lines.append(f"}} bespoke4_{tag_name};")

        lines.append(f"lookup shape4_{tag_name} {{")
        a4l = f"@A4_LEAD{cf}"
        for d_ch in A4_DOUBLES:
            dc = f"{d_ch}{dot_tag}"
            lines.append(f"  sub {a4l}' lookup to_lcr_l{sfx} {dc}' lookup to_lcr_mt{sfx} {dc}' lookup to_lcr_mb{sfx} {rl}' lookup to_lcr_r{sfx};")
        # Default 4-letter OO Architecture (eliminates terrified face while keeping playful word-meaning Easter eggs!):
        #   - GOOD -> O2 enclosed 2-col (`G[(O/O)|D]` — happy :D smiley!)
        #   - MOOD -> classic enclosed `M[OO/D]` (expressive mood face! Switches to O1 under ss06!)
        #   - COOL -> classic enclosed `C[OO/L]` (cool smirk face! Switches to O1 under ss06!)
        #   - LOOK -> O3 non-enclosed left-right (`L|OO/K` outward gaze! Switches to O1 under ss06!)
        #   - All other C/F/G/L/H/M + O + O + Y (FOOD/HOOD/COOK/FOOL/FOOT/MOON/LOOP/HOOT...) -> O1 3-col stacked O/O!
        lines.append(f"  sub {_c('G')}' lookup to_enc_cfg{sfx} {ch_o}' lookup to_in_g_ot{sfx} {ch_o}' lookup to_in_g_ob{sfx} {_c('D')}' lookup to_in_g_r2{sfx};")
        lines.append(f"  sub {_c('M')}' lookup to_enc_h{sfx} {ch_o}' lookup to_in_h_tl{sfx} {ch_o}' lookup to_in_h_tr{sfx} {_c('D')}' lookup to_in_h_b{sfx};")
        lines.append(f"  sub {_c('L')}' lookup to_lr_l{sfx} {ch_o}' lookup to_lr_rtl{sfx} {ch_o}' lookup to_lr_rtr{sfx} {_c('K')}' lookup to_lr_rb{sfx};")
        lines.append(f"  sub {_c('C')}' lookup to_enc_cfg{sfx} {ch_o}' lookup to_in_c_tl{sfx} {ch_o}' lookup to_in_c_tr{sfx} {_c('L')}' lookup to_in_c_b{sfx};")
        lines.append(f"  sub [{ec} {ef} {eg} {el} {eh}]' lookup to_lcr_l{sfx} {ch_o}' lookup to_lcr_omt{sfx} {ch_o}' lookup to_lcr_omb{sfx} {rl}' lookup to_lcr_r{sfx};")

        lines.append(f"  sub {ec}' lookup to_enc_cfg{sfx} {ch_l}' lookup to_in_cl_enc{sfx} {rl}' lookup to_in_cl_l{sfx} {rl}' lookup to_in_cl_r{sfx};")
        lines.append(f"  sub {ec}' lookup to_enc_cfg{sfx} {ch_i}' lookup to_in_c_i1{sfx} {rl}' lookup to_in_c_i2{sfx} {rl}' lookup to_in_c_i3{sfx};")
        if seal_tricol:
            lines.append(f"  sub {ec}' lookup to_enc_cfg{sfx} {rl}' lookup to_in_c_3l{sfx} {rl}' lookup to_in_c_3m{sfx} {rl}' lookup to_in_c_3r{sfx};")
        else:
            lines.append(f"  sub {ec}' lookup to_enc_cfg{sfx} {rl}' lookup to_in_c_t{sfx} {rl}' lookup to_in_c_bl{sfx} {rl}' lookup to_in_c_br{sfx};")
        lines.append(f"  sub {ef}' lookup to_enc_cfg{sfx} {ch_l}' lookup to_in_fl_enc{sfx} {rl}' lookup to_in_fl_l{sfx} {rl}' lookup to_in_fl_r{sfx};")
        lines.append(f"  sub {ef}' lookup to_enc_cfg{sfx} {ch_i}' lookup to_in_f_i1{sfx} {rl}' lookup to_in_f_i2{sfx} {rl}' lookup to_in_f_i3{sfx};")
        if seal_tricol:
            lines.append(f"  sub {ef}' lookup to_enc_cfg{sfx} {rl}' lookup to_in_f_3l{sfx} {rl}' lookup to_in_f_3m{sfx} {rl}' lookup to_in_f_3r{sfx};")
        else:
            lines.append(f"  sub F{dot_tag}' lookup to_enc_cfg{sfx} R{dot_tag}' lookup to_in_f_tl{sfx} O{dot_tag}' lookup to_in_f_tr{sfx} M{dot_tag}' lookup to_in_f_b{sfx};")
            lines.append(f"  sub {ef}' lookup to_enc_cfg{sfx} {rl}' lookup to_in_f_t{sfx} {rl}' lookup to_in_f_bl{sfx} {rl}' lookup to_in_f_br{sfx};")
        # Default G2: G / H / M / O + I + Y + Z (GIVE / GIRL / GIFT / HIDE / HIGH / MIND / MINE / OILY) -> X[ I | (Y/Z) ]!
        lines.append(f"  sub {eg}' lookup to_enc_cfg{sfx} {ch_i}' lookup to_in_g_gi{sfx} {rl}' lookup to_in_g_gyt{sfx} {rl}' lookup to_in_g_gyb{sfx};")
        lines.append(f"  sub {eg}' lookup to_enc_cfg{sfx} {rl}' lookup to_in_g_t{sfx} {rl}' lookup to_in_g_bl{sfx} {rl}' lookup to_in_g_br{sfx};")
        lines.append(f"  sub {el}' lookup to_enc_l{sfx} {ch_i}' lookup to_in_l_i1{sfx} {rl}' lookup to_in_l_i2{sfx} {rl}' lookup to_in_l_i3{sfx};")
        if seal_tricol:
            lines.append(f"  sub {el}' lookup to_enc_l{sfx} {rl}' lookup to_in_l_3l{sfx} {rl}' lookup to_in_l_3m{sfx} {rl}' lookup to_in_l_3r{sfx};")
        else:
            lines.append(f"  sub {el}' lookup to_enc_l{sfx} {rl}' lookup to_in_l_t{sfx} {rl}' lookup to_in_l_bl{sfx} {rl}' lookup to_in_l_br{sfx};")
        lines.append(f"  sub {eh}' lookup to_enc_h{sfx} {ch_i}' lookup to_in_h_gi{sfx} {rl}' lookup to_in_h_gyt{sfx} {rl}' lookup to_in_h_gyb{sfx};")
        lines.append(f"  sub {eh}' lookup to_enc_h{sfx} {rl}' lookup to_in_h_t{sfx} {rl}' lookup to_in_h_bl{sfx} {rl}' lookup to_in_h_br{sfx};")
        lines.append(f"  sub {eo}' lookup to_enc_o{sfx} {ch_i}' lookup to_in_o_gi{sfx} {rl}' lookup to_in_o_gyt{sfx} {rl}' lookup to_in_o_gyb{sfx};")
        lines.append(f"  sub {eo}' lookup to_enc_o{sfx} {rl}' lookup to_in_o_t{sfx} {rl}' lookup to_in_o_bl{sfx} {rl}' lookup to_in_o_br{sfx};")
        lines.append(f"  sub {ep}' lookup to_enc_p{sfx} {rl}' lookup to_in_p_b1{sfx} {rl}' lookup to_in_p_b2{sfx} {rl}' lookup to_in_p_b3{sfx};")
        lines.append(f"  sub {eu}' lookup to_q2_tl{sfx} {rl}' lookup to_q2_tr{sfx} {rl}' lookup to_q2_bl{sfx} {rl}' lookup to_q2_br{sfx};")
        # v8.2 Anti-Void I Rules (4C: I-lead 4-letter ICON/IRON/IDLE; 2B: TALL_NO_I + I + Y + Z -> X | I | Y/Z BIRD/KING/SIDE!)
        lines.append(f"  sub {ch_i}' lookup to_i4_l4{sfx} {rl}' lookup to_i4_rt{sfx} {rl}' lookup to_i4_rbl{sfx} {rl}' lookup to_i4_rbr{sfx};")
        lines.append(f"  sub {tni}' lookup to_i2b_l{sfx} {ch_i}' lookup to_i2b_i{sfx} {rl}' lookup to_i2b_rt{sfx} {rl}' lookup to_i2b_rb{sfx};")
        # Unify all TALL_LEFT + O + O + Y (BOOL, BOOT, BOOK, DOOR, ROOM, SOON, ROOT, ROOF, NOON, DOOM, BOOM) to O1 `X | O/O | Y`!
        lines.append(f"  sub {tl}' lookup to_lcr_l{sfx} {ch_o}' lookup to_lcr_omt{sfx} {ch_o}' lookup to_lcr_omb{sfx} {rl}' lookup to_lcr_r{sfx};")
        lines.append(f"  sub {tl}' lookup to_lr_l{sfx} {rl}' lookup to_lr_rt{sfx} {rl}' lookup to_lr_rbl{sfx} {rl}' lookup to_lr_rbr{sfx};")
        # v8.1 Restrained Optical Crowns (A/V/Y) paired with uniform balanced 3-column bottom!
        ch_a, ch_y, ch_v = f"A{dot_tag}", f"Y{dot_tag}", f"V{dot_tag}"
        for top_ch, top_slot in ((ch_a, "a3_top"), (ch_v, "v3_top"), (ch_y, "y3_top")):
            lines.append(f"  sub {top_ch}' lookup to_{top_slot}{sfx} {rl}' lookup to_tb_b3l{sfx} {rl}' lookup to_tb_b3m{sfx} {rl}' lookup to_tb_b3r{sfx};")
        lines.append(f"  sub {tc}' lookup to_tb_t{sfx} {rl}' lookup to_tb_b3l{sfx} {rl}' lookup to_tb_b3m{sfx} {rl}' lookup to_tb_b3r{sfx};")
        lines.append(f"}} shape4_{tag_name};")

        lines.append(f"lookup bespoke3_{tag_name} {{")
        for w3 in bw_w3:
            seq = " ".join(_c(ch) for ch in w3)
            lines.append(f"  sub {seq} by w_{w3}{sfx};")
        lines.append(f"}} bespoke3_{tag_name};")

        lines.append(f"lookup shape3_{tag_name} {{")
        if roman_g6:
            # Group 6B (Roman-only): Enc + I + X -> crisp Didone narrow I + wide companion (FIT/FIX/HIT/LID/MIX/PIN!)
            lines.append(f"  sub {ec}' lookup to_enc_cfg{sfx} {ch_i}' lookup to_in_c_i6l{sfx} {rl}' lookup to_in_c_i6r{sfx};")
            lines.append(f"  sub {ef}' lookup to_enc_cfg{sfx} {ch_i}' lookup to_in_f_i6l{sfx} {rl}' lookup to_in_f_i6r{sfx};")
            lines.append(f"  sub {eg}' lookup to_enc_cfg{sfx} {ch_i}' lookup to_in_g_i6l{sfx} {rl}' lookup to_in_g_i6r{sfx};")
            lines.append(f"  sub {el}' lookup to_enc_l{sfx} {ch_i}' lookup to_in_l_i6l{sfx} {rl}' lookup to_in_l_i6r{sfx};")
            lines.append(f"  sub {eh}' lookup to_enc_h{sfx} {ch_i}' lookup to_in_h_i6l{sfx} {rl}' lookup to_in_h_i6r{sfx};")
            lines.append(f"  sub {eo}' lookup to_enc_o{sfx} {ch_i}' lookup to_in_o_i6l{sfx} {rl}' lookup to_in_o_i6r{sfx};")
            lines.append(f"  sub {ep}' lookup to_enc_p{sfx} {ch_i}' lookup to_in_p_i6l{sfx} {rl}' lookup to_in_p_i6r{sfx};")
            lines.append(f"  sub {eu}' lookup to_enc_u{sfx} {ch_i}' lookup to_in_u_i6l{sfx} {rl}' lookup to_in_u_i6r{sfx};")
        lines.append(f"  sub {ec}' lookup to_enc_cfg{sfx} {rl}' lookup to_in_c_l{sfx} {rl}' lookup to_in_c_r{sfx};")
        lines.append(f"  sub {ef}' lookup to_enc_cfg{sfx} {rl}' lookup to_in_f_l{sfx} {rl}' lookup to_in_f_r{sfx};")
        lines.append(f"  sub {eg}' lookup to_enc_cfg{sfx} {rl}' lookup to_in_g_l{sfx} {rl}' lookup to_in_g_r{sfx};")
        lines.append(f"  sub {el}' lookup to_enc_l{sfx} {rl}' lookup to_in_l_l{sfx} {rl}' lookup to_in_l_r{sfx};")
        lines.append(f"  sub {eh}' lookup to_enc_h{sfx} {rl}' lookup to_in_h_l{sfx} {rl}' lookup to_in_h_r{sfx};")
        lines.append(f"  sub {eo}' lookup to_enc_o{sfx} {rl}' lookup to_in_o_l{sfx} {rl}' lookup to_in_o_r{sfx};")
        lines.append(f"  sub {ep}' lookup to_enc_p{sfx} {rl}' lookup to_in_p_l{sfx} {rl}' lookup to_in_p_r{sfx};")
        lines.append(f"  sub {eu}' lookup to_enc_u{sfx} {rl}' lookup to_in_u_l{sfx} {rl}' lookup to_in_u_r{sfx};")
        # v8.2 Anti-Void I Rules (4B: I-lead ICE/INK/ILL; 1A: BIT/BIG/SIT -> X|I|Y; 5B: SKI/KOI -> X|Y|I!)
        lines.append(f"  sub {ch_i}' lookup to_i4_l3{sfx} {rl}' lookup to_i4_rt{sfx} {rl}' lookup to_i4_rb{sfx};")
        lines.append(f"  sub {tni}' lookup to_i1a_l{sfx} {ch_i}' lookup to_i1a_i{sfx} {rl}' lookup to_i1a_r{sfx};")
        lines.append(f"  sub {tni}' lookup to_i1a_l{sfx} {noi}' lookup to_i5b_m{sfx} {ch_i}' lookup to_i5b_i{sfx};")
        lines.append(f"  sub {tl}' lookup to_lr_l{sfx} {rl}' lookup to_lr_rt{sfx} {rl}' lookup to_lr_rb{sfx};")
        if roman_g6:
            # Group 6A (Roman-only): TOP_CAP + I + X -> narrow bottom-left I + wide right X (TIE/TIN/TIP/AIR/AIM/WIN!)
            lines.append(f"  sub {ch_a}' lookup to_a3_top{sfx} {ch_i}' lookup to_tb_i6a_l{sfx} {rl}' lookup to_tb_i6a_r{sfx};")
            lines.append(f"  sub {ch_v}' lookup to_v3_top{sfx} {ch_i}' lookup to_tb_i6a_l{sfx} {rl}' lookup to_tb_i6a_r{sfx};")
            lines.append(f"  sub {ch_y}' lookup to_y3_top{sfx} {ch_i}' lookup to_tb_i6a_l{sfx} {rl}' lookup to_tb_i6a_r{sfx};")
            lines.append(f"  sub {tc}' lookup to_tb_t{sfx} {ch_i}' lookup to_tb_i6a_l{sfx} {rl}' lookup to_tb_i6a_r{sfx};")
        # Clean proportioned non-pancake triangular crowns for A/V/Y with tight cohesive bottom pair!
        lines.append(f"  sub {ch_a}' lookup to_a3_top{sfx} {rl}' lookup to_tb_bl{sfx} {rl}' lookup to_tb_br{sfx};")
        lines.append(f"  sub {ch_v}' lookup to_v3_top{sfx} {rl}' lookup to_tb_bl{sfx} {rl}' lookup to_tb_br{sfx};")
        lines.append(f"  sub {ch_y}' lookup to_y3_top{sfx} {rl}' lookup to_tb_bl{sfx} {rl}' lookup to_tb_br{sfx};")
        lines.append(f"  sub {tc}' lookup to_tb_t{sfx} {rl}' lookup to_tb_bl{sfx} {rl}' lookup to_tb_br{sfx};")
        lines.append(f"}} shape3_{tag_name};")

        if allow_apos:
            lines.append(f"lookup contr2_{tag_name} {{")
            lines.append(f"  sub apos.contr {fl}' lookup to_l2_ap{ap_sfx} {rl}' lookup to_r2_ap{ap_sfx};")
            lines.append(f"}} contr2_{tag_name};")

        lines.append(f"lookup bespoke2_{tag_name} {{")
        for w2 in bw_w2:
            seq = " ".join(_c(ch) for ch in w2)
            lines.append(f"  sub {seq} by w_{w2}{sfx};")
        lines.append(f"}} bespoke2_{tag_name};")

        lines.append(f"lookup shape2_{tag_name} {{")
        lines.append(f"  sub {ec}' lookup to_enc2_cfg{sfx} {rl}' lookup to_in_c_1{sfx};")
        lines.append(f"  sub {ef}' lookup to_enc2_cfg{sfx} {rl}' lookup to_in_f_1{sfx};")
        lines.append(f"  sub {eg}' lookup to_enc2_cfg{sfx} {rl}' lookup to_in_g_1{sfx};")
        lines.append(f"  sub {el}' lookup to_enc2_l{sfx} {rl}' lookup to_in_l_1{sfx};")
        lines.append(f"  sub {ep}' lookup to_enc2_p{sfx} {rl}' lookup to_in_p_1{sfx};")
        lines.append(f"  sub {eu}' lookup to_enc2_u{sfx} {rl}' lookup to_in_u_1{sfx};")
        # v8.2 Anti-Void 2-letter I Rules (4A: I+X ID/IO -> narrow I + wide X; 5A: X+I AI/BI/DI/TI/WI -> wide X + narrow I!)
        lines.append(f"  sub {ch_i}' lookup to_i4_l2{sfx} {noi}' lookup to_i4_r2{sfx};")
        lines.append(f"  sub {noi}' lookup to_xi2_l{sfx} {ch_i}' lookup to_xi2_r{sfx};")
        lines.append(f"  sub {tc}' lookup to_t2{sfx} {rl}' lookup to_b2{sfx};")
        lines.append(f"  sub {fl}' lookup to_l2{sfx} {rl}' lookup to_r2{sfx};")
        lines.append(f"}} shape2_{tag_name};")

        lines.append(f"lookup shape1_{tag_name} {{")
        if tag_name == "lk1":
            # Compact 1-letter CamelCase prefix (iPhone, iPad, iOS, eBay, xRay!)
            lines.append(f"  sub {fl}' lookup to_camel1_k1;")
        else:
            if allow_apos:
                lines.append(f"  sub apos.contr {fl}' lookup to_apos_1{ap_sfx};")
                lines.append(f"  sub {fl}' lookup to_apos_pre{ap_sfx} apos.contr;")
                lines.append(f"  sub {fl}' lookup to_alnum_1{ap_sfx} [@DIGITS hyphen];")
                lines.append(f"  sub [@DIGITS hyphen] {fl}' lookup to_alnum_1{ap_sfx};")
            lines.append(f"  sub {fl}' lookup to_solo{sfx};")
        lines.append(f"}} shape1_{tag_name};")

        refs_here = [
            f"shape6_{tag_name}", f"shape5_{tag_name}",
            f"bespoke4_{tag_name}", f"shape4_{tag_name}",
            f"bespoke3_{tag_name}", f"shape3_{tag_name}",
        ]
        if allow_apos:
            refs_here.append(f"contr2_{tag_name}")
        refs_here.extend([f"bespoke2_{tag_name}", f"shape2_{tag_name}", f"shape1_{tag_name}"])
        calt_refs.extend(refs_here)

    emit_shape("lk1", "_LK1", "@LK1", "_k1")
    emit_shape("lk2", "_LK2", "@LK2", "_k2")
    emit_shape("ac", "_AC", "@AC", "_ac", allow_apos=True)
    emit_shape("std", "", "@L", "", allow_apos=True)

    lines.append("")
    for feat_tag in ("ccmp", "rclt", "liga", "calt"):
        lines.append(f"feature {feat_tag} {{")
        for ref in calt_refs:
            lines.append(f"  lookup {ref};")
        lines.append(f"}} {feat_tag};")
        lines.append("")

    # Named Stylistic Set lookups in exact execution order:
    # 1) ss03_unbold_ac -> 2) ss04 (O/U non-enclosed) -> 3) ss06 (Two-Sided Enclosures Only: no O/U/C/G/H/M, uses O1 & G1!) -> 4) ss01_decay -> 5) ss05_sq_nums
    ss06_words = bw.get_ss06_expand_words("seal" if seal_tricol else "shu")

    lines.append("lookup ss03_unbold_ac {")
    for sname, (kind, _, _, letters, _) in specs.items():
        if kind == "digit" or not sname.endswith("_ac"):
            continue
        base_s = sname[:-3]
        if base_s in specs:
            for ch in letters:
                lines.append(f"  sub {ch}.{sname} by {ch}.{base_s};")
    for w in bw_all:
        lines.append(f"  sub w_{w}_ac by w_{w};")
    lines.append("} ss03_unbold_ac;")
    lines.append("")

    # Helper single-substitution target lookups shared by ss04 (O+I+YZ -> G1) and ss06 (Two-Sided Enclosures Only)!
    for sfx in ("", "_k1", "_k2", "_ac"):
        lines.append(f"lookup s6_to_lcr_l{sfx} {{")
        lines.append(f"  sub G.enc_cfg{sfx} by G.lcr_l{sfx};")
        lines.append(f"  sub M.enc_h{sfx} by M.lcr_l{sfx};")
        lines.append(f"  sub C.enc_cfg{sfx} by C.lcr_l{sfx};")
        lines.append(f"  sub L.lr_l{sfx} by L.lcr_l{sfx};")
        lines.append(f"}} s6_to_lcr_l{sfx};")

        lines.append(f"lookup s6_to_lcr_omt{sfx} {{")
        lines.append(f"  sub O.in_g_ot{sfx} by O.lcr_omt{sfx};")
        lines.append(f"  sub O.in_h_tl{sfx} by O.lcr_omt{sfx};")
        lines.append(f"  sub O.in_c_tl{sfx} by O.lcr_omt{sfx};")
        lines.append(f"  sub O.lr_rtl{sfx} by O.lcr_omt{sfx};")
        lines.append(f"}} s6_to_lcr_omt{sfx};")

        lines.append(f"lookup s6_to_lcr_omb{sfx} {{")
        lines.append(f"  sub O.in_g_ob{sfx} by O.lcr_omb{sfx};")
        lines.append(f"  sub O.in_h_tr{sfx} by O.lcr_omb{sfx};")
        lines.append(f"  sub O.in_c_tr{sfx} by O.lcr_omb{sfx};")
        lines.append(f"  sub O.lr_rtr{sfx} by O.lcr_omb{sfx};")
        lines.append(f"}} s6_to_lcr_omb{sfx};")

        lines.append(f"lookup s6_to_lcr_r{sfx} {{")
        lines.append(f"  sub D.in_g_r2{sfx} by D.lcr_r{sfx};")
        lines.append(f"  sub D.in_h_b{sfx} by D.lcr_r{sfx};")
        lines.append(f"  sub L.in_c_b{sfx} by L.lcr_r{sfx};")
        lines.append(f"  sub K.lr_rb{sfx} by K.lcr_r{sfx};")
        lines.append(f"}} s6_to_lcr_r{sfx};")

        lines.append(f"lookup s6_to_i2b_l{sfx} {{")
        for ch_s, src_s in (("C", "enc_cfg"), ("G", "enc_cfg"), ("H", "enc_h"), ("M", "enc_h"), ("O", "enc_o")):
            lines.append(f"  sub {ch_s}.{src_s}{sfx} by {ch_s}.i2b_l{sfx};")
        lines.append(f"}} s6_to_i2b_l{sfx};")

        lines.append(f"lookup s6_to_i2b_i{sfx} {{")
        for src_s in ("in_g_gi", "in_h_gi", "in_o_gi", "in_c_i1"):
            lines.append(f"  sub I.{src_s}{sfx} by I.i2b_i{sfx};")
        lines.append(f"}} s6_to_i2b_i{sfx};")

        lines.append(f"lookup s6_to_i2b_rt{sfx} {{")
        for src_s in ("in_g_gyt", "in_h_gyt", "in_o_gyt", "in_c_i2"):
            for ch in ALPHA:
                lines.append(f"  sub {ch}.{src_s}{sfx} by {ch}.i2b_rt{sfx};")
        lines.append(f"}} s6_to_i2b_rt{sfx};")

        lines.append(f"lookup s6_to_i2b_rb{sfx} {{")
        for src_s in ("in_g_gyb", "in_h_gyb", "in_o_gyb", "in_c_i3"):
            for ch in ALPHA:
                lines.append(f"  sub {ch}.{src_s}{sfx} by {ch}.i2b_rb{sfx};")
        lines.append(f"}} s6_to_i2b_rb{sfx};")

        lines.append(f"lookup s6_to_i1a_l{sfx} {{")
        for ch_s, src_s in (("C", "enc_cfg"), ("G", "enc_cfg"), ("H", "enc_h"), ("M", "enc_h"), ("O", "enc_o"), ("U", "enc_u")):
            lines.append(f"  sub {ch_s}.{src_s}{sfx} by {ch_s}.i1a_l{sfx};")
        lines.append(f"}} s6_to_i1a_l{sfx};")

        lines.append(f"lookup s6_to_i1a_i{sfx} {{")
        for pfx3 in ("c", "g", "h", "o", "u"):
            lines.append(f"  sub I.in_{pfx3}_l{sfx} by I.i1a_i{sfx};")
            if f"in_{pfx3}_i6l{sfx}" in specs:
                lines.append(f"  sub I.in_{pfx3}_i6l{sfx} by I.i1a_i{sfx};")
        lines.append(f"}} s6_to_i1a_i{sfx};")

        lines.append(f"lookup s6_to_i1a_r{sfx} {{")
        for pfx3 in ("c", "g", "h", "o", "u"):
            for ch in ALPHA:
                lines.append(f"  sub {ch}.in_{pfx3}_r{sfx} by {ch}.i1a_r{sfx};")
                if f"in_{pfx3}_i6r{sfx}" in specs:
                    lines.append(f"  sub {ch}.in_{pfx3}_i6r{sfx} by {ch}.i1a_r{sfx};")
        lines.append(f"}} s6_to_i1a_r{sfx};")

        lines.append(f"lookup s6_to_i5b_m{sfx} {{")
        for pfx3 in ("c", "g", "h", "o", "u"):
            for ch in NO_I:
                lines.append(f"  sub {ch}.in_{pfx3}_l{sfx} by {ch}.i5b_m{sfx};")
        lines.append(f"}} s6_to_i5b_m{sfx};")

        lines.append(f"lookup s6_to_i5b_i{sfx} {{")
        for pfx3 in ("c", "g", "h", "o", "u"):
            lines.append(f"  sub I.in_{pfx3}_r{sfx} by I.i5b_i{sfx};")
        lines.append(f"}} s6_to_i5b_i{sfx};")

        lines.append(f"lookup s6_to_xi2_l{sfx} {{")
        for ch_s, src_s in (("C", "enc2_cfg"), ("G", "enc2_cfg"), ("U", "enc2_u")):
            lines.append(f"  sub {ch_s}.{src_s}{sfx} by {ch_s}.xi2_l{sfx};")
        lines.append(f"}} s6_to_xi2_l{sfx};")

        lines.append(f"lookup s6_to_xi2_r{sfx} {{")
        for pfx2 in ("c", "g", "u"):
            lines.append(f"  sub I.in_{pfx2}_1{sfx} by I.xi2_r{sfx};")
        lines.append(f"}} s6_to_xi2_r{sfx};")

    lines.append("")

    # ss04: Non-Enclosed O & U (contextual O+I+YZ -> G1 first, then general O/U left-right!)
    lines.append("lookup ss04_o_i4_to_g1 {")
    for sfx in ("", "_k1", "_k2", "_ac"):
        cls_rt = " ".join(f"{c}.in_o_gyt{sfx}" for c in ALPHA)
        cls_rb = " ".join(f"{c}.in_o_gyb{sfx}" for c in ALPHA)
        lines.append(f"  sub O.enc_o{sfx}' lookup s6_to_i2b_l{sfx} I.in_o_gi{sfx}' lookup s6_to_i2b_i{sfx} [{cls_rt}]' lookup s6_to_i2b_rt{sfx} [{cls_rb}]' lookup s6_to_i2b_rb{sfx};")
    lines.append("} ss04_o_i4_to_g1;")
    lines.append("")

    ou_slot_map = [
        ("enc2_u",   "l2"),
        ("in_u_1",   "r2"),
        ("enc_u",    "lr_l"),
        ("in_u_l",   "lr_rt"),
        ("in_u_r",   "lr_rb"),
        ("in_u_i6l", "lr_rt"),
        ("in_u_i6r", "lr_rb"),
        ("enc_o",    "lr_l"),
        ("in_o_l",   "lr_rt"),
        ("in_o_r",   "lr_rb"),
        ("in_o_i6l", "lr_rt"),
        ("in_o_i6r", "lr_rb"),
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
        for w in sorted(bw.SS04_EXPAND_WORDS):
            lines.append(f"  sub w_{w}{sfx} by w_{w}{sfx}.ss04;")
    lines.append("} ss04_no_ou_enc;")
    lines.append("")

    # ss06: Two-Sided Enclosures Only (仅两面包围) — cancels ALL >=3-sided enclosures (O/U/C/G/H/M; preserves 2-sided P/F/L)!
    #   1) GOOD/MOOD/COOL/LOOK -> O1 (`X | O/O | Y`)
    #   2) G/H/M/O/C + I + Y + Z -> G1 (`X | I | Y/Z`)
    #   3) 3-letter C/G/H/M/O/U + I + Y -> 1A (`X | I | Y`) & + X + I -> 5B (`X | Y | I`)
    #   4) 2-letter C/G/U + I -> weighted `xi2`
    #   5) All remaining C/G/H/M/O/U 2/3/4/5/6-letter enclosures + bespoke words -> clean non-enclosed layouts!
    lines.append("lookup ss06_oo_to_o1 {")
    for sfx in ("", "_k1", "_k2", "_ac"):
        lines.append(f"  sub G.enc_cfg{sfx}' lookup s6_to_lcr_l{sfx} O.in_g_ot{sfx}' lookup s6_to_lcr_omt{sfx} O.in_g_ob{sfx}' lookup s6_to_lcr_omb{sfx} D.in_g_r2{sfx}' lookup s6_to_lcr_r{sfx};")
        lines.append(f"  sub M.enc_h{sfx}' lookup s6_to_lcr_l{sfx} O.in_h_tl{sfx}' lookup s6_to_lcr_omt{sfx} O.in_h_tr{sfx}' lookup s6_to_lcr_omb{sfx} D.in_h_b{sfx}' lookup s6_to_lcr_r{sfx};")
        lines.append(f"  sub C.enc_cfg{sfx}' lookup s6_to_lcr_l{sfx} O.in_c_tl{sfx}' lookup s6_to_lcr_omt{sfx} O.in_c_tr{sfx}' lookup s6_to_lcr_omb{sfx} L.in_c_b{sfx}' lookup s6_to_lcr_r{sfx};")
        lines.append(f"  sub L.lr_l{sfx}' lookup s6_to_lcr_l{sfx} O.lr_rtl{sfx}' lookup s6_to_lcr_omt{sfx} O.lr_rtr{sfx}' lookup s6_to_lcr_omb{sfx} K.lr_rb{sfx}' lookup s6_to_lcr_r{sfx};")
    lines.append("} ss06_oo_to_o1;")
    lines.append("")

    lines.append("lookup ss06_i4_to_g1 {")
    for sfx in ("", "_k1", "_k2", "_ac"):
        for lead_g, gi_s, rt_s, rb_s in (
            (f"G.enc_cfg{sfx}", f"in_g_gi{sfx}", f"in_g_gyt{sfx}", f"in_g_gyb{sfx}"),
            (f"[H.enc_h{sfx} M.enc_h{sfx}]", f"in_h_gi{sfx}", f"in_h_gyt{sfx}", f"in_h_gyb{sfx}"),
            (f"O.enc_o{sfx}", f"in_o_gi{sfx}", f"in_o_gyt{sfx}", f"in_o_gyb{sfx}"),
            (f"C.enc_cfg{sfx}", f"in_c_i1{sfx}", f"in_c_i2{sfx}", f"in_c_i3{sfx}"),
        ):
            cls_rt = " ".join(f"{c}.{rt_s}" for c in ALPHA)
            cls_rb = " ".join(f"{c}.{rb_s}" for c in ALPHA)
            lines.append(f"  sub {lead_g}' lookup s6_to_i2b_l{sfx} I.{gi_s}' lookup s6_to_i2b_i{sfx} [{cls_rt}]' lookup s6_to_i2b_rt{sfx} [{cls_rb}]' lookup s6_to_i2b_rb{sfx};")
    lines.append("} ss06_i4_to_g1;")
    lines.append("")

    lines.append("lookup ss06_i3_to_1a5b {")
    for sfx in ("", "_k1", "_k2", "_ac"):
        for lead_g, pfx3 in (
            (f"C.enc_cfg{sfx}", "c"),
            (f"G.enc_cfg{sfx}", "g"),
            (f"[H.enc_h{sfx} M.enc_h{sfx}]", "h"),
            (f"O.enc_o{sfx}", "o"),
            (f"U.enc_u{sfx}", "u"),
        ):
            cls_r = " ".join(f"{c}.in_{pfx3}_r{sfx}" for c in ALPHA)
            cls_l_noi = " ".join(f"{c}.in_{pfx3}_l{sfx}" for c in NO_I)
            lines.append(f"  sub {lead_g}' lookup s6_to_i1a_l{sfx} I.in_{pfx3}_l{sfx}' lookup s6_to_i1a_i{sfx} [{cls_r}]' lookup s6_to_i1a_r{sfx};")
            if f"in_{pfx3}_i6l{sfx}" in specs:
                cls_i6r = " ".join(f"{c}.in_{pfx3}_i6r{sfx}" for c in ALPHA)
                lines.append(f"  sub {lead_g}' lookup s6_to_i1a_l{sfx} I.in_{pfx3}_i6l{sfx}' lookup s6_to_i1a_i{sfx} [{cls_i6r}]' lookup s6_to_i1a_r{sfx};")
            lines.append(f"  sub {lead_g}' lookup s6_to_i1a_l{sfx} [{cls_l_noi}]' lookup s6_to_i5b_m{sfx} I.in_{pfx3}_r{sfx}' lookup s6_to_i5b_i{sfx};")
    lines.append("} ss06_i3_to_1a5b;")
    lines.append("")

    lines.append("lookup ss06_i2_to_xi2 {")
    for sfx in ("", "_k1", "_k2", "_ac"):
        lines.append(f"  sub C.enc2_cfg{sfx}' lookup s6_to_xi2_l{sfx} I.in_c_1{sfx}' lookup s6_to_xi2_r{sfx};")
        lines.append(f"  sub G.enc2_cfg{sfx}' lookup s6_to_xi2_l{sfx} I.in_g_1{sfx}' lookup s6_to_xi2_r{sfx};")
        lines.append(f"  sub U.enc2_u{sfx}' lookup s6_to_xi2_l{sfx} I.in_u_1{sfx}' lookup s6_to_xi2_r{sfx};")
    lines.append("} ss06_i2_to_xi2;")
    lines.append("")

    ss06_slot_map = [
        # Strictly C/G/H/M/O/U ONLY — NEVER F, L, or P (2-sided enclosures preserved!)
        ("enc2_cfg", "l2",  ("C", "G")),
        ("enc2_u",   "l2",  ("U",)),
        ("enc_cfg",  "lr_l", ("C", "G")),
        ("enc_h",    "lr_l", ("H", "M")),
        ("enc_o",    "lr_l", ("O",)),
        ("enc_u",    "lr_l", ("U",)),
        ("enc6_cfg", "lr_l", ("C", "G")),
        ("enc6_h",   "lr_l", ("H", "M")),
        ("enc6_o",   "lr_l", ("O",)),
        ("in_cl_enc", "lr_rt",  ("L",)),
        ("in_cl_l",   "lr_rbl", None),
        ("in_cl_r",   "lr_rbr", None),
        ("in_c_3l",   "lr_rt",  None),
        ("in_c_3m",   "lr_rbl", None),
        ("in_c_3r",   "lr_rbr", None),
    ]
    for pfx6 in ("c", "g", "h", "o", "u"):
        ss06_slot_map.extend([
            (f"in_{pfx6}_1",   "r2",      None),
            (f"in_{pfx6}_l",   "lr_rt",   None),
            (f"in_{pfx6}_r",   "lr_rb",   None),
            (f"in_{pfx6}_i6l", "lr_rt",   None),
            (f"in_{pfx6}_i6r", "lr_rb",   None),
            (f"in_{pfx6}_t",   "lr_rt",   None),
            (f"in_{pfx6}_bl",  "lr_rbl",  None),
            (f"in_{pfx6}_br",  "lr_rbr",  None),
            (f"in_{pfx6}_tl",  "lr_rtl",  None),
            (f"in_{pfx6}_tr",  "lr_rtr",  None),
            (f"in6_{pfx6}_tl", "lr6_rtl", None),
            (f"in6_{pfx6}_tr", "lr6_rtr", None),
            (f"in6_{pfx6}_b1", "lr6_rb1", None),
            (f"in6_{pfx6}_b2", "lr6_rb2", None),
            (f"in6_{pfx6}_b3", "lr6_rb3", None),
        ])

    lines.append("lookup ss06_general {")
    for sfx in ("", "_k1", "_k2", "_ac"):
        for src_base, dst_base, filt in ss06_slot_map:
            src_s, dst_s = f"{src_base}{sfx}", f"{dst_base}{sfx}"
            if src_s in specs and dst_s in specs:
                chs = filt if filt is not None else specs[src_s][3]
                for ch in chs:
                    if ch in specs[src_s][3]:
                        lines.append(f"  sub {ch}.{src_s} by {ch}.{dst_s};")
        for w in sorted(bw.SS04_EXPAND_WORDS):
            lines.append(f"  sub w_{w}{sfx} by w_{w}{sfx}.ss04;")
        for w in sorted(ss06_words):
            lines.append(f"  sub w_{w}{sfx} by w_{w}{sfx}.ss06;")
    lines.append("} ss06_general;")
    lines.append("")

    lines.append("lookup ss01_decay {")
    for sname, (kind, _, _, letters, _) in specs.items():
        if kind == "digit" or sname.endswith(("_d", "_dk1", "_dk2", "_ac")):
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
    for w in bw_all:
        lines.append(f"  sub w_{w} by w_{w}_d;")
        lines.append(f"  sub w_{w}_k1 by w_{w}_dk1;")
        lines.append(f"  sub w_{w}_k2 by w_{w}_dk2;")
        if w in bw.SS04_EXPAND_WORDS:
            lines.append(f"  sub w_{w}.ss04 by w_{w}_d.ss04;")
            lines.append(f"  sub w_{w}_k1.ss04 by w_{w}_dk1.ss04;")
            lines.append(f"  sub w_{w}_k2.ss04 by w_{w}_dk2.ss04;")
        if w in ss06_words:
            lines.append(f"  sub w_{w}.ss06 by w_{w}_d.ss06;")
            lines.append(f"  sub w_{w}_k1.ss06 by w_{w}_dk1.ss06;")
            lines.append(f"  sub w_{w}_k2.ss06 by w_{w}_dk2.ss06;")
    lines.append("} ss01_decay;")
    lines.append("")

    # Optional ss05: Squared Numerals (2-digit, 3-digit, 4-digit standalone numbers -> 1:1 square blocks!)
    # Strictly ignores decimals (3.14), versions (v7.2), times (12:30), 5+ digit numbers, and alnum runs (1080p, 2nd)!
    alnum_guard = [f"{c}.alnum_1" for c in ALPHA] + [f"{c}.alnum_1_ac" for c in ALPHA]
    lines.append(f"@NUM_GUARD = [period period.west colon colon.num {' '.join(alnum_guard)}];")
    lines.append("lookup ss05_sq4 {")
    lines.append("  ignore sub @DIGITS @DIGITS' @DIGITS @DIGITS @DIGITS;")
    lines.append("  ignore sub @DIGITS' @DIGITS @DIGITS @DIGITS @DIGITS;")
    lines.append("  ignore sub @NUM_GUARD @DIGITS' @DIGITS @DIGITS @DIGITS;")
    lines.append("  ignore sub @DIGITS' @DIGITS @DIGITS @DIGITS @NUM_GUARD;")
    lines.append("  sub @DIGITS' lookup to_num_q_tl @DIGITS' lookup to_num_q_tr @DIGITS' lookup to_num_q_bl @DIGITS' lookup to_num_q_br;")
    lines.append("} ss05_sq4;")
    lines.append("lookup ss05_sq3 {")
    lines.append("  ignore sub @DIGITS @DIGITS' @DIGITS @DIGITS;")
    lines.append("  ignore sub @DIGITS' @DIGITS @DIGITS @DIGITS;")
    lines.append("  ignore sub @NUM_GUARD @DIGITS' @DIGITS @DIGITS;")
    lines.append("  ignore sub @DIGITS' @DIGITS @DIGITS @NUM_GUARD;")
    lines.append("  sub @DIGITS' lookup to_num_d3l @DIGITS' lookup to_num_d3m @DIGITS' lookup to_num_d3r;")
    lines.append("} ss05_sq3;")
    lines.append("lookup ss05_sq2 {")
    lines.append("  ignore sub @DIGITS @DIGITS' @DIGITS;")
    lines.append("  ignore sub @DIGITS' @DIGITS @DIGITS;")
    lines.append("  ignore sub @NUM_GUARD @DIGITS' @DIGITS;")
    lines.append("  ignore sub @DIGITS' @DIGITS @NUM_GUARD;")
    lines.append("  sub @DIGITS' lookup to_num_d2l @DIGITS' lookup to_num_d2r;")
    lines.append("} ss05_sq2;")
    lines.append("")

    lines.append("feature ss01 {")
    lines.append('  featureNames { name 3 1 0x0409 "Progressive Intra-Word Weight Decay"; };')
    lines.append("  lookup ss01_decay;")
    lines.append("} ss01;")
    lines.append("")

    lines.append("feature ss02 {")
    lines.append('  featureNames { name 3 1 0x0409 "Chinese-Grid Tight Spacing"; };')
    lines.append("  sub space by space.tight;")
    lines.append("} ss02;")
    lines.append("")

    lines.append("feature ss03 {")
    lines.append('  featureNames { name 3 1 0x0409 "Uniform Case Weight (No ALL-CAPS Bold)"; };')
    lines.append("  lookup ss03_unbold_ac;")
    lines.append("} ss03;")
    lines.append("")

    lines.append("feature ss04 {")
    lines.append('  featureNames { name 3 1 0x0409 "Non-Enclosed O & U (Left-Right Layout)"; };')
    lines.append("  lookup ss04_o_i4_to_g1;")
    lines.append("  lookup ss04_no_ou_enc;")
    lines.append("} ss04;")
    lines.append("")

    lines.append("feature ss05 {")
    lines.append('  featureNames { name 3 1 0x0409 "Squared Numerals (2027 -> 2x2 Stamp)"; };')
    lines.append("  lookup ss05_sq4;")
    lines.append("  lookup ss05_sq3;")
    lines.append("  lookup ss05_sq2;")
    lines.append("} ss05;")
    lines.append("")

    lines.append("feature ss06 {")
    lines.append('  featureNames { name 3 1 0x0409 "Two-Sided Enclosures Only"; };')
    lines.append("  lookup ss06_oo_to_o1;")
    lines.append("  lookup ss06_i4_to_g1;")
    lines.append("  lookup ss06_i3_to_1a5b;")
    lines.append("  lookup ss06_i2_to_xi2;")
    lines.append("  lookup ss06_general;")
    lines.append("} ss06;")
    lines.append("")

    # Native Vertical Typesetting GSUB (`vert` & `vrt2`) — authentic rotated vertical punctuation!
    lines.append("lookup vert_punct_sub {")
    for base_gn, vert_gn in extra_glyphs.VERT_PUNCT_MAP:
        lines.append(f"  sub {base_gn} by {vert_gn};")
    lines.append("} vert_punct_sub;")
    lines.append("")
    for vtag in ("vert", "vrt2"):
        lines.append(f"feature {vtag} {{")
        lines.append("  lookup vert_punct_sub;")
        lines.append(f"}} {vtag};")
        lines.append("")

    # =====================================================================
    # GPOS: Horizontal Multi-Block Coupling (`kern`) + Vertical Alignment (`vert`/`vkrn`)
    # =====================================================================
    lines.append("lookup kern_link_tight {")
    lines.append("  pos _LINK_ <0 0 -92 0>;")
    lines.append("} kern_link_tight;")
    lines.append("")
    lines.append("feature kern {")
    lines.append("  lookup kern_link_tight;")
    lines.append("} kern;")
    lines.append("")

    # Group all zero-xAdvance overlay glyphs by their exact block horizontal advance so HarfBuzz
    # vertical centering (`v_origin_x = xAdv/2`) aligns every overlay glyph to 0.0-unit precision!
    by_shift: dict[int, list[str]] = {}
    lr_l_fix_pairs = []  # (lr_l_slot, lr6_rtl_slot, extra_shift)
    for sname, blk_adv in vshift_map.items():
        half = int(round(blk_adv * 0.5))
        kind, _rect, _adv, letters, _wm = specs[sname]
        pfx = "digit_" if kind == "digit" else ""
        glist = [f"{pfx}{ch}.{sname}" for ch in letters]
        by_shift.setdefault(half, []).extend(glist)
        if sname.startswith("lr_l") and ("lr6_rtl" + sname[4:]) in specs:
            sfx = sname[4:]
            w6_adv = specs["lr6_rb3" + sfx][2]
            extra_dx = int(round(blk_adv * 0.5)) - int(round(w6_adv * 0.5))
            if extra_dx != 0:
                lr_l_fix_pairs.append((sname, "lr6_rtl" + sfx, extra_dx))

    lines.append("lookup vert_center_overlays {")
    for half, glist in sorted(by_shift.items()):
        lines.append(f"  pos [{' '.join(glist)}] <-{half} 0 0 0>;")
    lines.append("} vert_center_overlays;")

    if lr_l_fix_pairs:
        lines.append("lookup vert_center_lr6_fix {")
        for l_slot, r6_slot, edx in lr_l_fix_pairs:
            lg = " ".join(f"{ch}.{l_slot}" for ch in specs[l_slot][3])
            rg = " ".join(f"{ch}.{r6_slot}" for ch in specs[r6_slot][3])
            lines.append(f"  pos [{lg}]' <{edx} 0 0 0> [{rg}];")
        lines.append("} vert_center_lr6_fix;")

    lines.append("lookup vkrn_link_tight {")
    lines.append("  pos _LINK_ <0 0 0 -92>;")
    lines.append("} vkrn_link_tight;")
    lines.append("")

    for vtag in ("vert", "vrt2"):
        lines.append(f"feature {vtag} {{")
        lines.append("  lookup vert_center_overlays;")
        if lr_l_fix_pairs:
            lines.append("  lookup vert_center_lr6_fix;")
        lines.append(f"}} {vtag};")
        lines.append("")

    lines.append("feature vkrn {")
    lines.append("  lookup vkrn_link_tight;")
    lines.append("} vkrn;")
    lines.append("")

    return "\n".join(lines)


def deduplicate_composites(glyph_order: list[str], glyphs: dict[str, Glyph]) -> tuple[int, int]:
    """
    Replace exact translation-equivalent simple glyphs with compact TrueType Composite Glyphs!
    Never chains composites (always references the original simple base glyph).
    """
    seen: dict[tuple, tuple[str, int, int]] = {}
    simple_cnt = 0
    comp_cnt = 0

    for gn in glyph_order:
        g = glyphs[gn]
        if g.numberOfContours <= 0:
            continue
        coords = list(g.coordinates)
        xs = [c[0] for c in coords]
        ys = [c[1] for c in coords]
        xmin, ymin = min(xs), min(ys)
        norm = tuple((x - xmin, y - ymin) for x, y in coords)
        sig = (norm, tuple(g.endPtsOfContours), bytes(g.flags))
        hit = seen.get(sig)
        if hit is None:
            seen[sig] = (gn, xmin, ymin)
            simple_cnt += 1
        else:
            base_gn, b_xmin, b_ymin = hit
            dx = int(xmin - b_xmin)
            dy = int(ymin - b_ymin)
            comp = GlyphComponent()
            comp.glyphName = base_gn
            comp.x = dx
            comp.y = dy
            comp.flags = 0x0002  # ARGS_ARE_XY_VALUES
            cg = Glyph()
            cg.numberOfContours = -1
            cg.components = [comp]
            cg.program = ttProgram.Program()
            glyphs[gn] = cg
            comp_cnt += 1
    return simple_cnt, comp_cnt


def build_font(
    out_path: Path,
    engine_mode: str = "shu",
    family_name: str = "Tsquare Press",
    style_name: str = "Regular",
    weight_class: int = 400,
    weight_boost: float = 1.00,
    fit_curves: bool = True,
):
    t0 = time.time()
    if engine_mode == "pixel":
        import pixel_engine as eng
        fit_curves = False
    elif engine_mode == "seal":
        import seal_engine as eng
    else:
        eng = {"shu": shu_eng, "hei": hei_eng, "slab": slab_eng, "roman": roman_eng}[engine_mode]

    specs, vshift_map, slot_ref_boxes = build_v30_slots(engine_mode=engine_mode, weight_boost=weight_boost)

    glyph_order = [".notdef", "space", "space.tight", "_LINK_"]
    cmap = {0x20: "space"}
    glyphs: dict[str, Glyph] = {}
    metrics: dict[str, tuple[int, int]] = {}
    vert_adv_override: dict[str, int] = {"space": 240, "space.tight": 30, "_LINK_": 0}

    def to_g(path):
        return shu_eng.skia_path_to_ttglyph(path, fit_curves=fit_curves)

    glyphs[".notdef"] = to_g(eng.draw_enclosure("O", (150, -24, 850, 726), weight_boost=weight_boost))
    metrics[".notdef"] = (1000, 150)

    glyphs["space"] = to_g(None)
    metrics["space"] = (ADV_SPACE, 0)

    glyphs["space.tight"] = to_g(None)
    metrics["space.tight"] = (30, 0)

    glyphs["_LINK_"] = to_g(None)
    metrics["_LINK_"] = (ADV_LINK, 0)

    for ch in ALPHA:
        glyph_order.append(ch)
        cmap[ord(ch)] = ch
        glyphs[ch] = to_g(eng.draw_letter(ch, (135, -38, 865, 774), weight_boost=weight_boost))
        metrics[ch] = (ADV_SQ, 135)

    for ch in LOWER:
        glyph_order.append(ch)
        cmap[ord(ch)] = ch
        glyphs[ch] = to_g(eng.draw_letter(ch.upper(), (135, -38, 865, 774), weight_boost=weight_boost))
        metrics[ch] = (ADV_SQ, 135)

    # Lossless Latin-1 Supplement accented glyph aliases (auto-deduplicated to tiny composites!)
    for cp, gn, base_ch in ACCENT_UPPER + ACCENT_LOWER:
        glyph_order.append(gn)
        cmap[cp] = gn
        glyphs[gn] = to_g(eng.draw_letter(base_ch.upper(), (135, -38, 865, 774), weight_boost=weight_boost))
        metrics[gn] = (ADV_SQ, 135)

    for ch in ALPHA:
        for tag in ("ac", "lk1", "lk2"):
            gn = f"{ch}.{tag}"
            glyph_order.append(gn)
            glyphs[gn] = to_g(eng.draw_letter(ch, (135, -38, 865, 774), weight_boost=weight_boost))
            metrics[gn] = (ADV_SQ, 135)

    for d in DIGITS:
        gn = f"digit_{d}"
        glyph_order.append(gn)
        cmap[ord(d)] = gn
        glyphs[gn] = to_g(eng.draw_digit(d, weight_boost=weight_boost))
        metrics[gn] = (580, 52)
        vert_adv_override[gn] = 880

    punct_paths: dict[str, skia.Path] = {}
    for ch, gn in PUNCT_SPECS:
        glyph_order.append(gn)
        cmap[ord(ch)] = gn
        p, adv = _draw_shu_cjk_punct(ch, weight_boost) if engine_mode == "shu" else eng.draw_punctuation(ch, weight_boost, cjk_mode=True)
        punct_paths[gn] = p
        glyphs[gn] = to_g(p)
        metrics[gn] = (adv, 80)
        vert_adv_override[gn] = 680 if adv < 700 else 920

    # Extra high-frequency currency & typographic symbols (€ £ ¥ © ® ™ ° × ÷ ± → ← ↑ ↓)
    for ch, gn in extra_glyphs.EXTRA_SYMBOLS:
        glyph_order.append(gn)
        cmap[ord(ch)] = gn
        p, adv = extra_glyphs.draw_extra_symbol(ch, engine_mode, eng, weight_boost=weight_boost)
        glyphs[gn] = to_g(p)
        metrics[gn] = (adv, 80)
        vert_adv_override[gn] = 920

    # Solid decimal point (`3.14`) & optical numeric colon (`12:30`)
    for ch, gn in [(".", "period.west")]:
        glyph_order.append(gn)
        p, adv = shu_eng.draw_punctuation(ch, weight_boost) if engine_mode == "shu" else eng.draw_punctuation(ch, weight_boost, cjk_mode=False)
        glyphs[gn] = to_g(p)
        metrics[gn] = (adv, 80)
        vert_adv_override[gn] = 460

    glyph_order.append("colon.num")
    p_cn, adv_cn = extra_glyphs.draw_colon_num(engine_mode, eng, weight_boost)
    glyphs["colon.num"] = to_g(p_cn)
    metrics["colon.num"] = (adv_cn, 80)
    vert_adv_override["colon.num"] = 480

    # Dedicated contraction apostrophe glyph (auto-deduplicated to a composite of quotesingle!)
    glyph_order.append("apos.contr")
    glyphs["apos.contr"] = to_g(punct_paths["quotesingle"])
    metrics["apos.contr"] = metrics["quotesingle"]
    vert_adv_override["apos.contr"] = 360

    # Authentic vertical punctuation alternates (.vert)
    for base_gn, vert_gn in extra_glyphs.VERT_PUNCT_MAP:
        glyph_order.append(vert_gn)
        pv, hadv_v, vadv_v = extra_glyphs.draw_vert_punct(base_gn, punct_paths[base_gn], engine_mode, weight_boost)
        glyphs[vert_gn] = to_g(pv)
        metrics[vert_gn] = (hadv_v, 80)
        vert_adv_override[vert_gn] = vadv_v

    # Parametric word & numeral slot glyphs
    for sname, (kind, rect, adv, letters, wm) in specs.items():
        for ch in letters:
            gn = f"digit_{ch}.{sname}" if kind == "digit" else f"{ch}.{sname}"
            glyph_order.append(gn)
            if kind == "enclosure":
                p = eng.draw_enclosure(ch, frame=rect, weight_boost=wm)
            elif kind == "digit":
                p = eng.draw_digit(ch, box=rect, weight_boost=wm)
            elif ch == "I" and sname in slot_ref_boxes:
                ref_list = slot_ref_boxes[sname]
                if engine_mode == "seal":
                    sw_t = sum(eng.calc_seal_w(*rb, role="letter", weight_boost=wm) for rb in ref_list) / len(ref_list)
                    p = eng.draw_letter(ch, rect, weight_boost=wm, sw_target=sw_t)
                else:
                    aw = sum(rb[2] - rb[0] for rb in ref_list) / len(ref_list)
                    ah = sum(rb[3] - rb[1] for rb in ref_list) / len(ref_list)
                    p = eng.draw_letter(ch, rect, weight_boost=wm, ref_box=(0.0, 0.0, aw, ah))
            else:
                p = eng.draw_letter(ch, rect, weight_boost=wm)
            glyphs[gn] = to_g(p)
            metrics[gn] = (adv, int(rect[0]))

    # v8.2 Whole-Word Bespoke Architectural Glyphs (40 words in Latin families, 44 in Seal incl. WHO/WHY/WHOM/DO!)
    bw_w4, bw_w3, bw_w2 = bw.get_bespoke_words(engine_mode)
    bw_all = bw_w4 + bw_w3 + bw_w2
    ss06_words = bw.get_ss06_expand_words(engine_mode)
    bespoke_variants = [
        ("",     "uni",  1.0,  ADV_SQ),
        ("_k1",  "uni",  0.84, ADV_K),
        ("_k2",  "uni",  0.84, ADV_K),
        ("_ac",  "caps", 1.0,  1010),
        ("_d",   "std",  1.0,  ADV_SQ),
        ("_dk1", "lead", 0.84, ADV_K),
        ("_dk2", "cont", 0.84, ADV_K),
    ]
    for w in bw_all:
        for sfx, role, sx_v, adv_v in bespoke_variants:
            gn = f"w_{w}{sfx}"
            glyph_order.append(gn)
            p = bw.draw_bespoke_word(w, engine_mode, eng, weight_boost=weight_boost, role=role, sx=sx_v, ss04=False, ss06=False)
            glyphs[gn] = to_g(p)
            metrics[gn] = (adv_v, 80)
            if w in bw.SS04_EXPAND_WORDS:
                gn4 = f"w_{w}{sfx}.ss04"
                glyph_order.append(gn4)
                p4 = bw.draw_bespoke_word(w, engine_mode, eng, weight_boost=weight_boost, role=role, sx=sx_v, ss04=True, ss06=False)
                glyphs[gn4] = to_g(p4)
                metrics[gn4] = (adv_v, 80)
            if w in ss06_words:
                gn6 = f"w_{w}{sfx}.ss06"
                glyph_order.append(gn6)
                p6 = bw.draw_bespoke_word(w, engine_mode, eng, weight_boost=weight_boost, role=role, sx=sx_v, ss04=False, ss06=True)
                glyphs[gn6] = to_g(p6)
                metrics[gn6] = (adv_v, 80)

    # Deduplicate translation-equivalent outlines into TrueType Composite Glyphs!
    simple_cnt, comp_cnt = deduplicate_composites(glyph_order, glyphs)

    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(glyph_order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)

    glyf_tbl = fb.font["glyf"]
    # Recalc simple glyphs FIRST so composite bounds resolve accurately!
    for gn in glyph_order:
        g = glyf_tbl[gn]
        if g.numberOfContours >= 0:
            g.recalcBounds(glyf_tbl)
    for gn in glyph_order:
        g = glyf_tbl[gn]
        if g.numberOfContours < 0:
            g.recalcBounds(glyf_tbl)
        adv, _ = metrics[gn]
        has_ink = g.numberOfContours != 0
        metrics[gn] = (adv, g.xMin if has_ink else 0)

    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=880, descent=-120, lineGap=0)

    # Setup native Vertical Header (vhea) & Vertical Metrics (vmtx) for authentic top-to-bottom layout!
    v_metrics: dict[str, tuple[int, int]] = {}
    for gn in glyph_order:
        g = glyf_tbl[gn]
        hadv, _ = metrics[gn]
        has_ink = g.numberOfContours != 0
        ymax = g.yMax if has_ink else 0
        if gn in vert_adv_override:
            vadv = vert_adv_override[gn]
        elif hadv == 0:
            vadv = 0
        elif hadv <= 700:
            vadv = 860
        else:
            vadv = 1000
        tsb = int(880 - ymax) if has_ink else 0
        v_metrics[gn] = (vadv, tsb)

    vhea = newTable("vhea")
    vhea.tableVersion = 0x00010000
    vhea.ascent = 500
    vhea.descent = -500
    vhea.lineGap = 0
    vhea.advanceHeightMax = max(v[0] for v in v_metrics.values())
    vhea.minTopSideBearing = min(v[1] for v in v_metrics.values())
    vhea.minBottomSideBearing = 0
    vhea.yMaxExtent = 1000
    vhea.caretSlopeRise = 0
    vhea.caretSlopeRun = 1
    vhea.caretOffset = 0
    vhea.reserved0 = vhea.reserved1 = vhea.reserved2 = vhea.reserved3 = vhea.reserved4 = 0
    vhea.metricDataFormat = 0
    vhea.numberOfVMetrics = len(glyph_order)
    fb.font["vhea"] = vhea

    vmtx = newTable("vmtx")
    vmtx.metrics = v_metrics
    fb.font["vmtx"] = vmtx

    is_bold = weight_class >= 700
    ps_name = f"{family_name.replace(' ', '')}-{style_name}"
    tag_map = {
        "shu": ("TSPR", "词方刻本"),
        "hei": ("TSMT", "词方尺规"),
        "slab": ("TSSL", "词方圆衬"),
        "roman": ("TSRM", "词方刊本"),
        "pixel": ("TSPX", "词方像素"),
        "seal": ("TSSL", "词方篆印"),
    }
    tag_id, zh_desc = tag_map[engine_mode]
    fb.setupNameTable({
        "familyName": family_name,
        "styleName": style_name,
        "uniqueFontIdentifier": f"8.200;{tag_id};{ps_name}",
        "fullName": f"{family_name} {style_name}",
        "version": "Version 8.200",
        "psName": ps_name,
        "copyright": f"{family_name} ({zh_desc}, English Squared.) v8.2 — Automated English Square Word Typeface. SIL OFL 1.1.",
        "licenseDescription": "This Font Software is licensed under the SIL Open Font License, Version 1.1.",
        "licenseInfoURL": "https://scripts.sil.org/OFL",
    })
    fb.setupOS2(
        version=4,
        usWeightClass=weight_class,
        fsSelection=(0x0020 if is_bold else 0x0040) | 0x0080,
        sTypoAscender=880,
        sTypoDescender=-120,
        sTypoLineGap=0,
        usWinAscent=940,
        usWinDescent=200,
        sxHeight=560,
        sCapHeight=788,
        fsType=0,
        achVendID="TSQR",
        ulCodePageRange1=0x00000003,
        ulCodePageRange2=0x00000000,
    )
    fb.font["OS/2"].recalcUnicodeRanges(fb.font)
    fb.font["head"].macStyle = 0x01 if is_bold else 0x00
    fb.setupPost()

    gasp = newTable("gasp")
    gasp.gaspRange = {0xFFFF: 0x000F}
    fb.font["gasp"] = gasp

    dsig = newTable("DSIG")
    dsig.ulVersion = 1
    dsig.usFlag = 0
    dsig.usNumSigs = 0
    dsig.signatureRecords = []
    fb.font["DSIG"] = dsig

    t_g = time.time()
    fea = generate_v30_fea(specs, vshift_map, seal_tricol=(engine_mode == "seal"), roman_g6=(engine_mode == "roman"))
    addOpenTypeFeaturesFromString(fb.font, fea)
    t_f = time.time()
    print(f"  [timing] glyphs+composites={t_g-t0:.1f}s, feaLib={t_f-t_g:.1f}s", flush=True)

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
    fb.font.flavor = "woff2"
    woff2_path = WOFF_DIR / out_path.with_suffix(".woff2").name
    fb.font.save(str(woff2_path))
    fb.font.flavor = None
    print(
        f"Built {out_path.name} ({len(glyph_order)} glyphs: {simple_cnt} simple + {comp_cnt} composites) | "
        f"TTF {out_path.stat().st_size/1024:.0f} KB | WOFF {woff_path.stat().st_size/1024:.0f} KB | "
        f"WOFF2 {woff2_path.stat().st_size/1024:.0f} KB in {time.time()-t0:.1f}s",
        flush=True,
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--families", default="all", help="Comma-separated: press,metric,slab,roman,seal or all (5 families)")
    args = ap.parse_args()
    sel = {"press", "metric", "slab", "roman", "seal"} if args.families == "all" else {s.strip().lower() for s in args.families.split(",")}

    if "press" in sel:
        build_font(OUT_DIR / "TsquarePress-Regular.ttf",  engine_mode="shu",   family_name="Tsquare Press",  style_name="Regular", weight_class=400, weight_boost=1.00)
        build_font(OUT_DIR / "TsquarePress-Bold.ttf",     engine_mode="shu",   family_name="Tsquare Press",  style_name="Bold",    weight_class=700, weight_boost=1.28)
    if "metric" in sel:
        build_font(OUT_DIR / "TsquareMetric-Regular.ttf", engine_mode="hei",   family_name="Tsquare Metric", style_name="Regular", weight_class=400, weight_boost=1.055)
        build_font(OUT_DIR / "TsquareMetric-Bold.ttf",    engine_mode="hei",   family_name="Tsquare Metric", style_name="Bold",    weight_class=700, weight_boost=1.30)
    if "slab" in sel:
        build_font(OUT_DIR / "TsquareSlab-Regular.ttf",   engine_mode="slab",  family_name="Tsquare Slab",   style_name="Regular", weight_class=400, weight_boost=1.00)
        build_font(OUT_DIR / "TsquareSlab-Bold.ttf",      engine_mode="slab",  family_name="Tsquare Slab",   style_name="Bold",    weight_class=700, weight_boost=1.22)
    if "roman" in sel:
        build_font(OUT_DIR / "TsquareRoman-Regular.ttf",  engine_mode="roman", family_name="Tsquare Roman",  style_name="Regular", weight_class=400, weight_boost=1.00)
        build_font(OUT_DIR / "TsquareRoman-Bold.ttf",     engine_mode="roman", family_name="Tsquare Roman",  style_name="Bold",    weight_class=700, weight_boost=1.26)
    if "pixel" in sel:
        build_font(OUT_DIR / "TsquarePixel-Regular.ttf",  engine_mode="pixel", family_name="Tsquare Pixel",  style_name="Regular", weight_class=400, weight_boost=1.00, fit_curves=False)
    if "seal" in sel:
        build_font(OUT_DIR / "TsquareSeal-Regular.ttf",   engine_mode="seal",  family_name="Tsquare Seal",   style_name="Regular", weight_class=400, weight_boost=1.00)
