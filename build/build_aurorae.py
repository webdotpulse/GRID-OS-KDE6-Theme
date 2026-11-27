#!/usr/bin/env python3
"""Generate KDE Plasma 6 / KWin 6 Aurorae Window Decorations for GRID OS Material You (Light & Dark).

v1.1.0:
- Adds `hint-stretch-borders` so KWin stretches `decoration-top` & `decoration-maximized-top`
  as a single seamless quad (eliminates vertical tiling lines across wide titlebars!)
- 100% fill-only cubic Bezier corners & 1px filled rim paths (ZERO `<line>`/stroke seams!)
- Authentic GRID OS 12px rounded top corners, flush square maximized state, right-aligned
  circular-wash titlebar buttons (`—`, `□`, `×`)
"""

import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AURORAE_DIR = os.path.join(BASE_DIR, "aurorae", "themes")

KAPPA = 0.55228475

PAD_L = 18
PAD_R = 18
PAD_T = 14
PAD_B = 22
BORDER_L = 1
BORDER_R = 1
BORDER_B = 1
TITLE_H = 28
TITLE_TOP = 6
TITLE_BOT = 6
BORDER_TOP = TITLE_H + TITLE_TOP + TITLE_BOT  # 40px
CORNER_R = 12
BOT_FILL = 12  # Solid interior backing behind bottom rim (prevents transparent gap at any KWin BorderSize)

THEMES = {
    "GridOS-Material-Light": {
        "name": "GRID OS Material Light",
        "desc": "Modern GRID OS Material You light window decoration for KWin 6",
        "title_active": "#edf2fa",
        "title_inactive": "#f1f3f4",
        "window_bg": "#f1f3f4",
        "border_active": "#7baaf7",
        "border_inactive": "#dadce0",
        "inner_highlight": "#ffffff",
        "inner_highlight_op": "0.75",
        "text_active": "32,33,36,255",
        "text_inactive": "95,99,104,255",
        "icon_active": "#3c4043",
        "icon_inactive": "#80868b",
        "icon_disabled": "#bdc1c6",
        "hover_bg": "#202124",
        "hover_op": "0.09",
        "pressed_bg": "#202124",
        "pressed_op": "0.16",
        "close_hover_bg": "#d93025",
        "close_hover_op": "0.14",
        "close_hover_icon": "#c5221f",
        "close_pressed_bg": "#d93025",
        "close_pressed_op": "0.92",
        "close_pressed_icon": "#ffffff",
        "shadow_color": "#0d1526",
        "shadow_active": 0.22,
        "shadow_inactive": 0.12,
    },
    "GridOS-Material-Dark": {
        "name": "GRID OS Material Dark",
        "desc": "Modern GRID OS Material You dark window decoration for KWin 6",
        "title_active": "#282a2e",
        "title_inactive": "#202124",
        "window_bg": "#202124",
        "border_active": "#6b93d6",
        "border_inactive": "#35373b",
        "inner_highlight": "#8ab4f8",
        "inner_highlight_op": "0.18",
        "text_active": "232,234,237,255",
        "text_inactive": "154,160,166,255",
        "icon_active": "#e8eaed",
        "icon_inactive": "#9aa0a6",
        "icon_disabled": "#5f6368",
        "hover_bg": "#e8eaed",
        "hover_op": "0.11",
        "pressed_bg": "#e8eaed",
        "pressed_op": "0.20",
        "close_hover_bg": "#f28b82",
        "close_hover_op": "0.20",
        "close_hover_icon": "#f28b82",
        "close_pressed_bg": "#ea4335",
        "close_pressed_op": "0.92",
        "close_pressed_icon": "#ffffff",
        "shadow_color": "#000000",
        "shadow_active": 0.46,
        "shadow_inactive": 0.25,
    },
}


def make_decoration_svg(t: dict) -> str:
    wl = PAD_L + CORNER_R   # 30
    wr = PAD_R + CORNER_R   # 30
    ht = PAD_T + BORDER_TOP # 54
    hb = PAD_B + BOT_FILL   # 34
    cw = 100
    ch = 60

    def shadow_defs(uid: str, s: float) -> str:
        a0 = round(s, 3)
        a1 = round(s * 0.44, 3)
        a2 = round(s * 0.14, 3)
        ab0 = round(min(0.70, s * 1.2), 3)
        c = t["shadow_color"]
        return f'''    <linearGradient id="gt_{uid}" x1="0" y1="1" x2="0" y2="0">
      <stop offset="0%" stop-color="{c}" stop-opacity="{a0}"/>
      <stop offset="45%" stop-color="{c}" stop-opacity="{a1}"/>
      <stop offset="78%" stop-color="{c}" stop-opacity="{a2}"/>
      <stop offset="100%" stop-color="{c}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="gb_{uid}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{c}" stop-opacity="{ab0}"/>
      <stop offset="40%" stop-color="{c}" stop-opacity="{a1}"/>
      <stop offset="75%" stop-color="{c}" stop-opacity="{a2}"/>
      <stop offset="100%" stop-color="{c}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="gl_{uid}" x1="1" y1="0" x2="0" y2="0">
      <stop offset="0%" stop-color="{c}" stop-opacity="{a0}"/>
      <stop offset="42%" stop-color="{c}" stop-opacity="{a1}"/>
      <stop offset="76%" stop-color="{c}" stop-opacity="{a2}"/>
      <stop offset="100%" stop-color="{c}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="gr_{uid}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{c}" stop-opacity="{a0}"/>
      <stop offset="42%" stop-color="{c}" stop-opacity="{a1}"/>
      <stop offset="76%" stop-color="{c}" stop-opacity="{a2}"/>
      <stop offset="100%" stop-color="{c}" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="gtl_{uid}" cx="1" cy="1" r="1">
      <stop offset="0%" stop-color="{c}" stop-opacity="{a0}"/>
      <stop offset="43%" stop-color="{c}" stop-opacity="{a0}"/>
      <stop offset="69%" stop-color="{c}" stop-opacity="{a1}"/>
      <stop offset="87%" stop-color="{c}" stop-opacity="{a2}"/>
      <stop offset="100%" stop-color="{c}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="gtr_{uid}" cx="0" cy="1" r="1">
      <stop offset="0%" stop-color="{c}" stop-opacity="{a0}"/>
      <stop offset="43%" stop-color="{c}" stop-opacity="{a0}"/>
      <stop offset="69%" stop-color="{c}" stop-opacity="{a1}"/>
      <stop offset="87%" stop-color="{c}" stop-opacity="{a2}"/>
      <stop offset="100%" stop-color="{c}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="gbl_{uid}" cx="1" cy="0" r="1">
      <stop offset="0%" stop-color="{c}" stop-opacity="{ab0}"/>
      <stop offset="42%" stop-color="{c}" stop-opacity="{a1}"/>
      <stop offset="75%" stop-color="{c}" stop-opacity="{a2}"/>
      <stop offset="100%" stop-color="{c}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="gbr_{uid}" cx="0" cy="0" r="1">
      <stop offset="0%" stop-color="{c}" stop-opacity="{ab0}"/>
      <stop offset="42%" stop-color="{c}" stop-opacity="{a1}"/>
      <stop offset="75%" stop-color="{c}" stop-opacity="{a2}"/>
      <stop offset="100%" stop-color="{c}" stop-opacity="0"/>
    </radialGradient>
'''

    def floating_frame(prefix: str, x0: int, y0: int, bg: str, win_bg: str, bd: str, uid: str) -> str:
        x1 = x0 + wl
        x2 = x1 + cw
        y1 = y0 + ht
        y2 = y1 + ch
        r = CORNER_R
        k = round(KAPPA * r, 4)
        k1 = round(KAPPA * (r - 1), 4)
        wx_l = x0 + PAD_L
        wy_t = y0 + PAD_T
        wx_r = x2 + CORNER_R
        wy_b = y2 + BOT_FILL

        # Pure fill-only rounded titlebar corners + 1px filled rim (ZERO strokes!)
        tl_fill = f"M {wx_l+r},{wy_t} L {x1},{wy_t} L {x1},{y1} L {wx_l},{y1} L {wx_l},{wy_t+r} C {wx_l},{wy_t+r-k} {wx_l+r-k},{wy_t} {wx_l+r},{wy_t} Z"
        tl_rim  = f"M {wx_l+r},{wy_t} C {wx_l+r-k},{wy_t} {wx_l},{wy_t+r-k} {wx_l},{wy_t+r} L {wx_l},{y1} L {wx_l+1},{y1} L {wx_l+1},{wy_t+r} C {wx_l+1},{wy_t+r-k1} {wx_l+r-k1},{wy_t+1} {wx_l+r},{wy_t+1} Z"

        tr_fill = f"M {x2},{wy_t} C {x2+k},{wy_t} {wx_r},{wy_t+r-k} {wx_r},{wy_t+r} L {wx_r},{y1} L {x2},{y1} Z"
        tr_rim  = f"M {x2},{wy_t} C {x2+k},{wy_t} {wx_r},{wy_t+r-k} {wx_r},{wy_t+r} L {wx_r},{y1} L {wx_r-1},{y1} L {wx_r-1},{wy_t+r} C {wx_r-1},{wy_t+r-k1} {x2+k1},{wy_t+1} {x2},{wy_t+1} Z"

        return f'''  <!-- {prefix} -->
  <g id="{prefix}-topleft">
    <rect x="{x0}" y="{y0}" width="{wl}" height="{ht}" fill="#000000" fill-opacity="0.001"/>
    <rect x="{x0}" y="{y0}" width="{PAD_L+r}" height="{PAD_T+r}" fill="url(#gtl_{uid})"/>
    <rect x="{x0}" y="{wy_t+r}" width="{PAD_L}" height="{BORDER_TOP-r}" fill="url(#gl_{uid})"/>
    <path d="{tl_fill}" fill="{bg}"/>
    <path d="{tl_rim}" fill="{bd}"/>
  </g>
  <g id="{prefix}-top">
    <rect x="{x1}" y="{y0}" width="{cw}" height="{ht}" fill="#000000" fill-opacity="0.001"/>
    <rect x="{x1}" y="{y0}" width="{cw}" height="{PAD_T}" fill="url(#gt_{uid})"/>
    <rect x="{x1}" y="{wy_t}" width="{cw}" height="{BORDER_TOP}" fill="{bg}"/>
    <rect x="{x1}" y="{wy_t}" width="{cw}" height="1" fill="{bd}"/>
    <rect x="{x1}" y="{wy_t+1}" width="{cw}" height="1" fill="{t['inner_highlight']}" fill-opacity="{t['inner_highlight_op']}"/>
  </g>
  <g id="{prefix}-topright">
    <rect x="{x2}" y="{y0}" width="{wr}" height="{ht}" fill="#000000" fill-opacity="0.001"/>
    <rect x="{x2}" y="{y0}" width="{PAD_R+r}" height="{PAD_T+r}" fill="url(#gtr_{uid})"/>
    <rect x="{wx_r}" y="{wy_t+r}" width="{PAD_R}" height="{BORDER_TOP-r}" fill="url(#gr_{uid})"/>
    <path d="{tr_fill}" fill="{bg}"/>
    <path d="{tr_rim}" fill="{bd}"/>
  </g>
  <g id="{prefix}-left">
    <rect x="{x0}" y="{y1}" width="{wl}" height="{ch}" fill="#000000" fill-opacity="0.001"/>
    <rect x="{x0}" y="{y1}" width="{PAD_L}" height="{ch}" fill="url(#gl_{uid})"/>
    <rect x="{wx_l}" y="{y1}" width="{CORNER_R}" height="{ch}" fill="{win_bg}"/>
    <rect x="{wx_l}" y="{y1}" width="1" height="{ch}" fill="{bd}"/>
  </g>
  <rect id="{prefix}-center" x="{x1}" y="{y1}" width="{cw}" height="{ch}" fill="{win_bg}"/>
  <g id="{prefix}-right">
    <rect x="{x2}" y="{y1}" width="{wr}" height="{ch}" fill="#000000" fill-opacity="0.001"/>
    <rect x="{wx_r}" y="{y1}" width="{PAD_R}" height="{ch}" fill="url(#gr_{uid})"/>
    <rect x="{x2}" y="{y1}" width="{CORNER_R}" height="{ch}" fill="{win_bg}"/>
    <rect x="{wx_r-1}" y="{y1}" width="1" height="{ch}" fill="{bd}"/>
  </g>
  <g id="{prefix}-bottomleft">
    <rect x="{x0}" y="{y2}" width="{wl}" height="{hb}" fill="#000000" fill-opacity="0.001"/>
    <rect x="{x0}" y="{y2}" width="{PAD_L}" height="{BOT_FILL}" fill="url(#gl_{uid})"/>
    <rect x="{x0}" y="{wy_b}" width="{PAD_L}" height="{PAD_B}" fill="url(#gbl_{uid})"/>
    <rect x="{wx_l}" y="{wy_b}" width="{CORNER_R}" height="{PAD_B}" fill="url(#gb_{uid})"/>
    <rect x="{wx_l}" y="{y2}" width="{CORNER_R}" height="{BOT_FILL}" fill="{win_bg}"/>
    <rect x="{wx_l}" y="{y2}" width="1" height="{BOT_FILL}" fill="{bd}"/>
    <rect x="{wx_l}" y="{wy_b-1}" width="{CORNER_R}" height="1" fill="{bd}"/>
  </g>
  <g id="{prefix}-bottom">
    <rect x="{x1}" y="{y2}" width="{cw}" height="{hb}" fill="#000000" fill-opacity="0.001"/>
    <rect x="{x1}" y="{wy_b}" width="{cw}" height="{PAD_B}" fill="url(#gb_{uid})"/>
    <rect x="{x1}" y="{y2}" width="{cw}" height="{BOT_FILL}" fill="{win_bg}"/>
    <rect x="{x1}" y="{wy_b-1}" width="{cw}" height="1" fill="{bd}"/>
  </g>
  <g id="{prefix}-bottomright">
    <rect x="{x2}" y="{y2}" width="{wr}" height="{hb}" fill="#000000" fill-opacity="0.001"/>
    <rect x="{wx_r}" y="{y2}" width="{PAD_R}" height="{BOT_FILL}" fill="url(#gr_{uid})"/>
    <rect x="{wx_r}" y="{wy_b}" width="{PAD_R}" height="{PAD_B}" fill="url(#gbr_{uid})"/>
    <rect x="{x2}" y="{wy_b}" width="{CORNER_R}" height="{PAD_B}" fill="url(#gb_{uid})"/>
    <rect x="{x2}" y="{y2}" width="{CORNER_R}" height="{BOT_FILL}" fill="{win_bg}"/>
    <rect x="{wx_r-1}" y="{y2}" width="1" height="{BOT_FILL}" fill="{bd}"/>
    <rect x="{x2}" y="{wy_b-1}" width="{CORNER_R}" height="1" fill="{bd}"/>
  </g>'''

    def maximized_frame(prefix: str, x0: int, y0: int, bg: str) -> str:
        return f'''  <!-- {prefix} -->
  <rect id="{prefix}-topleft" x="{x0}" y="{y0}" width="8" height="{BORDER_TOP}" fill="{bg}"/>
  <rect id="{prefix}-top" x="{x0+8}" y="{y0}" width="80" height="{BORDER_TOP}" fill="{bg}"/>
  <rect id="{prefix}-topright" x="{x0+88}" y="{y0}" width="8" height="{BORDER_TOP}" fill="{bg}"/>
  <rect id="{prefix}-left" x="{x0}" y="{y0+BORDER_TOP}" width="8" height="20" fill="{bg}"/>
  <rect id="{prefix}-center" x="{x0+8}" y="{y0+BORDER_TOP}" width="80" height="20" fill="{bg}"/>
  <rect id="{prefix}-right" x="{x0+88}" y="{y0+BORDER_TOP}" width="8" height="20" fill="{bg}"/>
  <rect id="{prefix}-bottomleft" x="{x0}" y="{y0+BORDER_TOP+20}" width="8" height="2" fill="{bg}"/>
  <rect id="{prefix}-bottom" x="{x0+8}" y="{y0+BORDER_TOP+20}" width="80" height="2" fill="{bg}"/>
  <rect id="{prefix}-bottomright" x="{x0+88}" y="{y0+BORDER_TOP+20}" width="8" height="2" fill="{bg}"/>'''

    def mask_frame(x0: int, y0: int) -> str:
        x1 = x0 + wl
        x2 = x1 + cw
        y1 = y0 + ht
        y2 = y1 + ch
        r = CORNER_R
        k = round(KAPPA * r, 4)
        wx_l = x0 + PAD_L
        wy_t = y0 + PAD_T
        wx_r = x2 + CORNER_R
        tl_m = f"M {wx_l+r},{wy_t} L {x1},{wy_t} L {x1},{y1} L {wx_l},{y1} L {wx_l},{wy_t+r} C {wx_l},{wy_t+r-k} {wx_l+r-k},{wy_t} {wx_l+r},{wy_t} Z"
        tr_m = f"M {x2},{wy_t} C {x2+k},{wy_t} {wx_r},{wy_t+r-k} {wx_r},{wy_t+r} L {wx_r},{y1} L {x2},{y1} Z"
        return f'''  <!-- mask -->
  <g id="mask-topleft">
    <rect x="{x0}" y="{y0}" width="{wl}" height="{ht}" fill="#000000" fill-opacity="0.001"/>
    <path d="{tl_m}" fill="#000000"/>
  </g>
  <g id="mask-top">
    <rect x="{x1}" y="{y0}" width="{cw}" height="{ht}" fill="#000000" fill-opacity="0.001"/>
    <rect x="{x1}" y="{wy_t}" width="{cw}" height="{BORDER_TOP}" fill="#000000"/>
  </g>
  <g id="mask-topright">
    <rect x="{x2}" y="{y0}" width="{wr}" height="{ht}" fill="#000000" fill-opacity="0.001"/>
    <path d="{tr_m}" fill="#000000"/>
  </g>
  <g id="mask-left">
    <rect x="{x0}" y="{y1}" width="{wl}" height="{ch}" fill="#000000" fill-opacity="0.001"/>
    <rect x="{wx_l}" y="{y1}" width="{CORNER_R}" height="{ch}" fill="#000000"/>
  </g>
  <rect id="mask-center" x="{x1}" y="{y1}" width="{cw}" height="{ch}" fill="#000000"/>
  <g id="mask-right">
    <rect x="{x2}" y="{y1}" width="{wr}" height="{ch}" fill="#000000" fill-opacity="0.001"/>
    <rect x="{x2}" y="{y1}" width="{CORNER_R}" height="{ch}" fill="#000000"/>
  </g>
  <g id="mask-bottomleft">
    <rect x="{x0}" y="{y2}" width="{wl}" height="{hb}" fill="#000000" fill-opacity="0.001"/>
    <rect x="{wx_l}" y="{y2}" width="{CORNER_R}" height="{BOT_FILL}" fill="#000000"/>
  </g>
  <g id="mask-bottom">
    <rect x="{x1}" y="{y2}" width="{cw}" height="{hb}" fill="#000000" fill-opacity="0.001"/>
    <rect x="{x1}" y="{y2}" width="{cw}" height="{BOT_FILL}" fill="#000000"/>
  </g>
  <g id="mask-bottomright">
    <rect x="{x2}" y="{y2}" width="{wr}" height="{hb}" fill="#000000" fill-opacity="0.001"/>
    <rect x="{x2}" y="{y2}" width="{CORNER_R}" height="{BOT_FILL}" fill="#000000"/>
  </g>'''

    defs = shadow_defs("act", t["shadow_active"]) + shadow_defs("inact", t["shadow_inactive"])
    body = "\n".join([
        '  <!-- Stretch borders smoothly as a single quad — prevents vertical tile seams on wide titlebars! -->',
        '  <rect id="hint-stretch-borders" x="0" y="0" width="2" height="2" fill="#00ff00" fill-opacity="0.001"/>',
        floating_frame("decoration", 10, 10, t["title_active"], t["window_bg"], t["border_active"], "act"),
        floating_frame("decoration-inactive", 200, 10, t["title_inactive"], t["window_bg"], t["border_inactive"], "inact"),
        mask_frame(390, 10),
        maximized_frame("decoration-maximized", 10, 175, t["title_active"]),
        maximized_frame("decoration-maximized-inactive", 130, 175, t["title_inactive"]),
    ])
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="580" height="260" viewBox="0 0 580 260">
  <defs>
{defs}  </defs>
{body}
</svg>
'''


def make_button_svg(kind: str, t: dict) -> str:
    states = ["active", "hover", "pressed", "inactive", "deactivated"]
    groups = []

    for idx, st in enumerate(states):
        x0 = idx * 32
        cx = x0 + 14
        cy = 14

        bg_circle = ""
        if st == "hover":
            if kind == "close":
                bg_circle = f'    <circle cx="{cx}" cy="{cy}" r="12" fill="{t["close_hover_bg"]}" fill-opacity="{t["close_hover_op"]}"/>\n'
            else:
                bg_circle = f'    <circle cx="{cx}" cy="{cy}" r="12" fill="{t["hover_bg"]}" fill-opacity="{t["hover_op"]}"/>\n'
        elif st == "pressed":
            if kind == "close":
                bg_circle = f'    <circle cx="{cx}" cy="{cy}" r="12" fill="{t["close_pressed_bg"]}" fill-opacity="{t["close_pressed_op"]}"/>\n'
            else:
                bg_circle = f'    <circle cx="{cx}" cy="{cy}" r="12" fill="{t["pressed_bg"]}" fill-opacity="{t["pressed_op"]}"/>\n'

        if st == "active":
            ic = t["icon_active"]
        elif st == "hover":
            ic = t["close_hover_icon"] if kind == "close" else t["icon_active"]
        elif st == "pressed":
            ic = t["close_pressed_icon"] if kind == "close" else t["icon_active"]
        elif st == "inactive":
            ic = t["icon_inactive"]
        else:
            ic = t["icon_disabled"]

        if kind == "close":
            glyph = (
                f'    <path d="M {cx-4.2},{cy-4.2} L {cx+4.2},{cy+4.2} M {cx+4.2},{cy-4.2} L {cx-4.2},{cy+4.2}" '
                f'fill="none" stroke="{ic}" stroke-width="1.65" stroke-linecap="round"/>'
            )
        elif kind == "minimize":
            glyph = (
                f'    <line x1="{cx-4.8}" y1="{cy+3.5}" x2="{cx+4.8}" y2="{cy+3.5}" '
                f'stroke="{ic}" stroke-width="1.65" stroke-linecap="round"/>'
            )
        elif kind == "maximize":
            glyph = (
                f'    <rect x="{cx-4.5}" y="{cy-4.5}" width="9" height="9" rx="1.6" ry="1.6" '
                f'fill="none" stroke="{ic}" stroke-width="1.6"/>'
            )
        elif kind == "restore":
            glyph = (
                f'    <rect x="{cx-4.5}" y="{cy-2.2}" width="7.2" height="7.2" rx="1.4" '
                f'fill="none" stroke="{ic}" stroke-width="1.5"/>\n'
                f'    <path d="M {cx-2.0},{cy-2.2} L {cx-2.0},{cy-3.8} A 1.3,1.3 0 0,1 {cx-0.7},{cy-5.1} '
                f'L {cx+3.8},{cy-5.1} A 1.3,1.3 0 0,1 {cx+5.1},{cy-3.8} L {cx+5.1},{cy+0.7} '
                f'A 1.3,1.3 0 0,1 {cx+3.8},{cy+2.0} L {cx+2.7},{cy+2.0}" '
                f'fill="none" stroke="{ic}" stroke-width="1.5" stroke-linecap="round"/>'
            )
        elif kind == "keepabove":
            glyph = (
                f'    <path d="M {cx-4.2},{cy+1.5} L {cx},{cy-2.8} L {cx+4.2},{cy+1.5}" '
                f'fill="none" stroke="{ic}" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"/>\n'
                f'    <line x1="{cx-4.2}" y1="{cy+4.5}" x2="{cx+4.2}" y2="{cy+4.5}" '
                f'stroke="{ic}" stroke-width="1.5" stroke-linecap="round"/>'
            )
        elif kind == "keepbelow":
            glyph = (
                f'    <path d="M {cx-4.2},{cy-1.5} L {cx},{cy+2.8} L {cx+4.2},{cy-1.5}" '
                f'fill="none" stroke="{ic}" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"/>\n'
                f'    <line x1="{cx-4.2}" y1="{cy-4.5}" x2="{cx+4.2}" y2="{cy-4.5}" '
                f'stroke="{ic}" stroke-width="1.5" stroke-linecap="round"/>'
            )
        else:
            glyph = (
                f'    <circle cx="{cx}" cy="{cy}" r="3.6" fill="none" stroke="{ic}" stroke-width="1.6"/>\n'
                f'    <circle cx="{cx}" cy="{cy}" r="1.2" fill="{ic}"/>'
            )

        groups.append(
            f'  <g id="{st}-center">\n'
            f'    <rect x="{x0}" y="0" width="28" height="28" fill="#000000" fill-opacity="0.001"/>\n'
            f'{bg_circle}{glyph}\n'
            f'  </g>'
        )

    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="160" height="28" viewBox="0 0 160 28">
{chr(10).join(groups)}
</svg>
'''


def build_aurorae(theme_id: str, t: dict) -> None:
    adir = os.path.join(AURORAE_DIR, theme_id)
    os.makedirs(adir, exist_ok=True)

    meta = {
        "KPackageStructure": "KWin/Aurorae",
        "KPlugin": {
            "Authors": [{"Name": "GRID OS KDE 6 Theme", "Email": "theme@gridos-kde6.local"}],
            "Category": "Plasma 6 Window Decorations",
            "Description": t["desc"],
            "EnabledByDefault": True,
            "Id": theme_id,
            "License": "GPL-3.0-or-later",
            "Name": t["name"],
            "ServiceTypes": ["KWin/Aurorae"],
            "Version": "1.1.0",
            "X-KDE-PluginInfo-blur": False,
        },
    }
    with open(os.path.join(adir, "metadata.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=4)

    desktop = f"""[Desktop Entry]
Name={t['name']}
Comment={t['desc']}

X-KDE-PluginInfo-Author=GRID OS KDE 6 Theme
X-KDE-PluginInfo-Email=theme@gridos-kde6.local
X-KDE-PluginInfo-Name={theme_id}
X-KDE-PluginInfo-Version=1.1.0
X-KDE-PluginInfo-License=GPL-3.0-or-later
X-KDE-PluginInfo-EnabledByDefault=true
"""
    with open(os.path.join(adir, "metadata.desktop"), "w", encoding="utf-8") as f:
        f.write(desktop)

    rc = f"""[General]
ActiveTextColor={t['text_active']}
InactiveTextColor={t['text_inactive']}
TitleAlignment=Left
TitleVerticalAlignment=Center
UseTextShadow=false
ActiveTextShadowColor=0,0,0,0
InactiveTextShadowColor=0,0,0,0
TextShadowOffsetX=0
TextShadowOffsetY=0
LeftButtons=
RightButtons=IAX
Shadow=true
Animation=120

[Layout]
BorderLeft={BORDER_L}
BorderRight={BORDER_R}
BorderBottom={BORDER_B}
TitleEdgeTop={TITLE_TOP}
TitleEdgeBottom={TITLE_BOT}
TitleEdgeLeft=14
TitleEdgeRight=8
TitleBorderLeft=8
TitleBorderRight=8
TitleHeight={TITLE_H}
TitleEdgeTopMaximized={TITLE_TOP}
TitleEdgeBottomMaximized={TITLE_BOT}
TitleEdgeLeftMaximized=14
TitleEdgeRightMaximized=8
ButtonWidth=28
ButtonHeight=28
ButtonSpacing=4
ButtonMarginTop=0
ButtonMarginLeft=0
ButtonMarginRight=0
ExplicitButtonSpacer=4
PaddingTop={PAD_T}
PaddingLeft={PAD_L}
PaddingRight={PAD_R}
PaddingBottom={PAD_B}
"""
    with open(os.path.join(adir, f"{theme_id}rc"), "w", encoding="utf-8") as f:
        f.write(rc)

    with open(os.path.join(adir, "decoration.svg"), "w", encoding="utf-8") as f:
        f.write(make_decoration_svg(t))

    for btn in ("close", "maximize", "minimize", "restore", "keepabove", "keepbelow", "alldesktops"):
        with open(os.path.join(adir, f"{btn}.svg"), "w", encoding="utf-8") as f:
            f.write(make_button_svg(btn, t))

    print(f"Built Aurorae KWin 6 Window Decoration (v1.1.0 seamless stretch): {theme_id}")


def main() -> None:
    for tid, cfg in THEMES.items():
        build_aurorae(tid, cfg)


if __name__ == "__main__":
    main()
