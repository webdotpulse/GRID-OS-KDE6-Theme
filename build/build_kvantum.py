#!/usr/bin/env python3
"""
Generate GRID OS Material You Kvantum Widget Themes (Light & Dark x 5 Material You Accents = 10 themes).

v3.0.0 — Complete Material 3 Expressive 9-Slice Architecture (Zero Default.svg Fallbacks):
- Every framed Kvantum element provides ALL 9 explicit SVG slices:
  <elem>-<state> (center fill) + -topleft, -top, -topright, -left, -right,
  -bottomleft, -bottom, -bottomright (fill-only cubic Bezier corners, zero stroke bbox artifacts).
- Defines ALL Kvantum interactive states including menuitem-normal (transparent, zero double-box!),
  menuitem-focused/toggled/pressed (smooth flat Material 3 pills — zero 2010 glossy Default.svg fallback!),
  menubaritem-*, itemview-normal/focused/toggled/pressed, combo-*, header-*, common-*, focus-*,
  separators, submenu chevrons, spin controls, and tree expanders.
- Generates all 10 variants: Blue (default), Sage, Lavender, Coral, Amber in Light & Dark.
"""

import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KV_ROOT = os.path.join(ROOT, "kvantum")
KAPPA = 0.55228475

ACCENTS = {
    "": {  # Default Grid Blue
        "label": "Grid Blue",
        "light": ("#1a73e8", "#1765cc", "#d3e3fd", "#041e49", "#edf2fa", "#e8f0fe"),
        "dark":  ("#8ab4f8", "#aecbfa", "#1e3a5f", "#d2e3fc", "#282a2e", "#2d3b4e"),
    },
    "Sage": {
        "label": "Sage Green",
        "light": ("#1e8e3e", "#188038", "#ceead6", "#072711", "#ebf5ee", "#e6f4ea"),
        "dark":  ("#81c995", "#a8dab5", "#1c4532", "#d1fae5", "#252b27", "#263a2f"),
    },
    "Lavender": {
        "label": "Lavender",
        "light": ("#7b4ce2", "#683acc", "#e9ddff", "#25005a", "#f3eefc", "#f0e8ff"),
        "dark":  ("#c58af9", "#d7aefb", "#3f2766", "#f0dbff", "#2a2730", "#352b46"),
    },
    "Coral": {
        "label": "Coral Rose",
        "light": ("#d93025", "#c5221f", "#fad2cf", "#410002", "#fcf0ef", "#fce8e6"),
        "dark":  ("#f28b82", "#f6aea9", "#5c2624", "#ffdad6", "#2e2627", "#422b2b"),
    },
    "Amber": {
        "label": "Warm Amber",
        "light": ("#c26401", "#b05a00", "#feefc3", "#381e00", "#fdf6e9", "#fef7e0"),
        "dark":  ("#fdd663", "#fde293", "#4f3a0e", "#fff0c2", "#2d2a24", "#3d3320"),
    },
}


def make_palette(mode: str, accent_slug: str) -> dict:
    acc, acc_hov, cont, on_cont, hdr, menu_hov = ACCENTS[accent_slug][mode]
    if mode == "light":
        return {
            "mode": "light",
            "label": ACCENTS[accent_slug]["label"],
            "bg": "#f1f3f4",
            "base": "#ffffff",
            "alt_base": "#f8f9fa",
            "header": hdr,
            "btn": "#f8f9fa",
            "btn_hover": "#e8eaed",
            "btn_press": cont,
            "btn_border": "#dadce0",
            "text": "#202124",
            "text_muted": "#5f6368",
            "accent": acc,
            "accent_hover": acc_hov,
            "accent_text": "#ffffff",
            "container": cont,
            "on_container": on_cont,
            "menu_bg": "#ffffff",
            "menu_border": "#dadce0",
            "menu_hover": menu_hov,
            "menu_press": cont,
            "menu_sep": "#e8eaed",
            "tooltip_bg": "#292a2d",
            "tooltip_border": "#3c4043",
            "tooltip_fg": "#e8eaed",
            "scroll_bg": "#bdc1c6",
            "scroll_hover": "#80868b",
            "groove": "#dadce0",
            "row_hover": "#eef1f4",
        }
    return {
        "mode": "dark",
        "label": ACCENTS[accent_slug]["label"],
        "bg": "#202124",
        "base": "#1b1c1f",
        "alt_base": "#232528",
        "header": hdr,
        "btn": "#2c2e33",
        "btn_hover": "#363940",
        "btn_press": cont,
        "btn_border": "#3f4249",
        "text": "#e8eaed",
        "text_muted": "#9aa0a6",
        "accent": acc,
        "accent_hover": acc_hov,
        "accent_text": "#202124",
        "container": cont,
        "on_container": on_cont,
        "menu_bg": "#292b2f",
        "menu_border": "#3f434a",
        "menu_hover": menu_hov,
        "menu_press": cont,
        "menu_sep": "#383b41",
        "tooltip_bg": "#2d2f34",
        "tooltip_border": "#484c54",
        "tooltip_fg": "#e8eaed",
        "scroll_bg": "#5f6368",
        "scroll_hover": "#9aa0a6",
        "groove": "#383b40",
        "row_hover": "#2d3036",
    }


def nine_slice(prefix: str, ox: int, oy: int, cw: int, ch: int, r: int,
               fill: str, border: str | None = None, bw: int = 1, fill_op: float = 1.0,
               border_op: float = 1.0) -> str:
    """Emit exact 9-slice Kvantum SVG parts: center + 4 edges + 4 rounded cubic-Bezier corners.
    All coordinates are strictly fill-only (ZERO stroke bbox mismatch!).
    """
    k = r * KAPPA
    ri = max(0, r - bw)
    ki = ri * KAPPA
    fo = f' fill-opacity="{fill_op}"' if fill_op < 1.0 else ""
    bo = f' fill-opacity="{border_op}"' if border_op < 1.0 else ""

    def corner(cid: str, tx: int, ty: int, which: str) -> str:
        if which == "tl":
            outer = f"M {r},0 L {r},{r} L 0,{r} C 0,{r-k:.3f} {r-k:.3f},0 {r},0 Z"
            inner = f"M {r},{bw} L {r},{r} L {bw},{r} C {bw},{r-ki:.3f} {r-ki:.3f},{bw} {r},{bw} Z" if ri > 0 else ""
        elif which == "tr":
            outer = f"M 0,0 L 0,{r} L {r},{r} C {r},{r-k:.3f} {k:.3f},0 0,0 Z"
            inner = f"M 0,{bw} L 0,{r} L {r-bw},{r} C {r-bw},{r-ki:.3f} {ki:.3f},{bw} 0,{bw} Z" if ri > 0 else ""
        elif which == "bl":
            outer = f"M 0,0 L {r},0 L {r},{r} C {r-k:.3f},{r} 0,{k:.3f} 0,0 Z"
            inner = f"M {bw},0 L {r},0 L {r},{r-bw} C {r-ki:.3f},{r-bw} {bw},{ki:.3f} {bw},0 Z" if ri > 0 else ""
        else:  # br
            outer = f"M 0,0 L {r},0 C {r},{k:.3f} {k:.3f},{r} 0,{r} Z"
            inner = f"M 0,0 L {r-bw},0 C {r-bw},{ki:.3f} {ki:.3f},{r-bw} 0,{r-bw} Z" if ri > 0 else ""

        if border and bw > 0:
            in_el = f'\n    <path d="{inner}" fill="{fill}"{fo}/>' if inner else ""
            return f'  <g id="{cid}" transform="translate({tx},{ty})">\n    <path d="{outer}" fill="{border}"{bo}/>{in_el}\n  </g>'
        return f'  <g id="{cid}" transform="translate({tx},{ty})">\n    <path d="{outer}" fill="{fill}"{fo}/>\n  </g>'

    def edge(eid: str, tx: int, ty: int, ew: int, eh: int, side: str) -> str:
        if not border or bw <= 0:
            return f'  <rect id="{eid}" x="{tx}" y="{ty}" width="{ew}" height="{eh}" fill="{fill}"{fo}/>'
        if side == "top":
            b_rect = f'<rect x="0" y="0" width="{ew}" height="{bw}" fill="{border}"{bo}/>'
            f_rect = f'<rect x="0" y="{bw}" width="{ew}" height="{eh-bw}" fill="{fill}"{fo}/>' if eh > bw else ""
        elif side == "bottom":
            b_rect = f'<rect x="0" y="{eh-bw}" width="{ew}" height="{bw}" fill="{border}"{bo}/>'
            f_rect = f'<rect x="0" y="0" width="{ew}" height="{eh-bw}" fill="{fill}"{fo}/>' if eh > bw else ""
        elif side == "left":
            b_rect = f'<rect x="0" y="0" width="{bw}" height="{eh}" fill="{border}"{bo}/>'
            f_rect = f'<rect x="{bw}" y="0" width="{ew-bw}" height="{eh}" fill="{fill}"{fo}/>' if ew > bw else ""
        else:  # right
            b_rect = f'<rect x="{ew-bw}" y="0" width="{bw}" height="{eh}" fill="{border}"{bo}/>'
            f_rect = f'<rect x="0" y="0" width="{ew-bw}" height="{eh}" fill="{fill}"{fo}/>' if ew > bw else ""
        return f'  <g id="{eid}" transform="translate({tx},{ty})">\n    {f_rect}\n    {b_rect}\n  </g>'

    parts = [
        f'  <rect id="{prefix}" x="{ox + r}" y="{oy + r}" width="{cw}" height="{ch}" fill="{fill}"{fo}/>',
        corner(f"{prefix}-topleft",     ox,          oy,          "tl"),
        edge(  f"{prefix}-top",         ox + r,      oy,          cw, r, "top"),
        corner(f"{prefix}-topright",    ox + r + cw, oy,          "tr"),
        edge(  f"{prefix}-left",        ox,          oy + r,      r, ch, "left"),
        edge(  f"{prefix}-right",       ox + r + cw, oy + r,      r, ch, "right"),
        corner(f"{prefix}-bottomleft",  ox,          oy + r + ch, "bl"),
        edge(  f"{prefix}-bottom",      ox + r,      oy + r + ch, cw, r, "bottom"),
        corner(f"{prefix}-bottomright", ox + r + cw, oy + r + ch, "br"),
    ]
    return "\n".join(parts)


def nine_slice_transparent(prefix: str, ox: int, oy: int, cw: int, ch: int, r: int) -> str:
    """Emit a completely transparent 9-slice element (opacity=0) so Kvantum NEVER falls back to Default.svg."""
    return nine_slice(prefix, ox, oy, cw, ch, r, "#000000", None, 0, 0.0)


def menu_shadow_slices(ox: int, oy: int, cw: int, ch: int, f: int, s: int,
                       fill: str, border: str, bw: int, is_dark: bool) -> tuple[str, str]:
    """Emit exact 1:1 Kvantum menu-shadow-* + menu-shadow-hint-* slices (ZERO Default.svg fallback!).

    Each corner tile is (f + s) x (f + s) where:
      - s = menu_shadow_depth (pure outer drop shadow, matching menu-shadow-hint-*)
      - f = [Menu] frame.* (rounded menu corner radius r=f + 1px hairline border + inner fill)
    """
    t = f + s
    r = f
    ri = max(0, r - bw)
    kr = r * KAPPA
    ki = ri * KAPPA
    kt = t * KAPPA

    s0 = 0.44 if is_dark else 0.20
    s1 = round(s0 * 0.44, 3)
    s2 = round(s0 * 0.13, 3)

    p0 = round(r / t, 4)
    p1 = round((r + s * 0.35) / t, 4)
    p2 = round((r + s * 0.72) / t, 4)

    defs = f'''  <defs>
    <linearGradient id="msh_t" x1="0" y1="1" x2="0" y2="0">
      <stop offset="0%" stop-color="#000000" stop-opacity="{s0}"/>
      <stop offset="35%" stop-color="#000000" stop-opacity="{s1}"/>
      <stop offset="72%" stop-color="#000000" stop-opacity="{s2}"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="msh_b" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#000000" stop-opacity="{s0}"/>
      <stop offset="35%" stop-color="#000000" stop-opacity="{s1}"/>
      <stop offset="72%" stop-color="#000000" stop-opacity="{s2}"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="msh_l" x1="1" y1="0" x2="0" y2="0">
      <stop offset="0%" stop-color="#000000" stop-opacity="{s0}"/>
      <stop offset="35%" stop-color="#000000" stop-opacity="{s1}"/>
      <stop offset="72%" stop-color="#000000" stop-opacity="{s2}"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="msh_r" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#000000" stop-opacity="{s0}"/>
      <stop offset="35%" stop-color="#000000" stop-opacity="{s1}"/>
      <stop offset="72%" stop-color="#000000" stop-opacity="{s2}"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="msh_tl" cx="1" cy="1" r="1">
      <stop offset="0" stop-color="#000000" stop-opacity="0"/>
      <stop offset="{p0}" stop-color="#000000" stop-opacity="{s0}"/>
      <stop offset="{p1}" stop-color="#000000" stop-opacity="{s1}"/>
      <stop offset="{p2}" stop-color="#000000" stop-opacity="{s2}"/>
      <stop offset="1" stop-color="#000000" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="msh_tr" cx="0" cy="1" r="1">
      <stop offset="0" stop-color="#000000" stop-opacity="0"/>
      <stop offset="{p0}" stop-color="#000000" stop-opacity="{s0}"/>
      <stop offset="{p1}" stop-color="#000000" stop-opacity="{s1}"/>
      <stop offset="{p2}" stop-color="#000000" stop-opacity="{s2}"/>
      <stop offset="1" stop-color="#000000" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="msh_bl" cx="1" cy="0" r="1">
      <stop offset="0" stop-color="#000000" stop-opacity="0"/>
      <stop offset="{p0}" stop-color="#000000" stop-opacity="{s0}"/>
      <stop offset="{p1}" stop-color="#000000" stop-opacity="{s1}"/>
      <stop offset="{p2}" stop-color="#000000" stop-opacity="{s2}"/>
      <stop offset="1" stop-color="#000000" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="msh_br" cx="0" cy="0" r="1">
      <stop offset="0" stop-color="#000000" stop-opacity="0"/>
      <stop offset="{p0}" stop-color="#000000" stop-opacity="{s0}"/>
      <stop offset="{p1}" stop-color="#000000" stop-opacity="{s1}"/>
      <stop offset="{p2}" stop-color="#000000" stop-opacity="{s2}"/>
      <stop offset="1" stop-color="#000000" stop-opacity="0"/>
    </radialGradient>
  </defs>'''

    tl_ring = f"M {t},0 C {t-kt:.3f},0 0,{t-kt:.3f} 0,{t} L {s},{t} C {s},{t-kr:.3f} {t-kr:.3f},{s} {t},{s} Z"
    tl_bdr  = f"M {t},{s} L {t},{t} L {s},{t} C {s},{t-kr:.3f} {t-kr:.3f},{s} {t},{s} Z"
    tl_fill = f"M {t},{s+bw} L {t},{t} L {s+bw},{t} C {s+bw},{t-ki:.3f} {t-ki:.3f},{s+bw} {t},{s+bw} Z"

    tr_ring = f"M 0,0 C {kt:.3f},0 {t},{t-kt:.3f} {t},{t} L {r},{t} C {r},{t-kr:.3f} {kr:.3f},{s} 0,{s} Z"
    tr_bdr  = f"M 0,{s} C {kr:.3f},{s} {r},{t-kr:.3f} {r},{t} L 0,{t} Z"
    tr_fill = f"M 0,{s+bw} C {ki:.3f},{s+bw} {ri},{t-ki:.3f} {ri},{t} L 0,{t} Z"

    bl_ring = f"M 0,0 C 0,{kt:.3f} {t-kt:.3f},{t} {t},{t} L {t},{r} C {t-kr:.3f},{r} {s},{kr:.3f} {s},0 Z"
    bl_bdr  = f"M {s},0 L {t},0 L {t},{r} C {t-kr:.3f},{r} {s},{kr:.3f} {s},0 Z"
    bl_fill = f"M {s+bw},0 L {t},0 L {t},{ri} C {t-ki:.3f},{ri} {s+bw},{ki:.3f} {s+bw},0 Z"

    br_ring = f"M {t},0 C {t},{kt:.3f} {kt:.3f},{t} 0,{t} L 0,{r} C {kr:.3f},{r} {r},{kr:.3f} {r},0 Z"
    br_bdr  = f"M 0,0 L {r},0 C {r},{kr:.3f} {kr:.3f},{r} 0,{r} Z"
    br_fill = f"M 0,0 L {ri},0 C {ri},{ki:.3f} {ki:.3f},{ri} 0,{ri} Z"

    hx = ox + 2 * t + cw + 14
    body = "\n".join([
        f'  <g id="menu-shadow-topleft" transform="translate({ox},{oy})">',
        f'    <rect x="0" y="0" width="{t}" height="{t}" fill="#000000" fill-opacity="0"/>',
        f'    <path d="{tl_ring}" fill="url(#msh_tl)"/>',
        f'    <path d="{tl_bdr}" fill="{border}"/>',
        f'    <path d="{tl_fill}" fill="{fill}"/>',
        '  </g>',
        f'  <g id="menu-shadow-top" transform="translate({ox+t},{oy})">',
        f'    <rect x="0" y="0" width="{cw}" height="{s}" fill="url(#msh_t)"/>',
        f'    <rect x="0" y="{s}" width="{cw}" height="{bw}" fill="{border}"/>',
        f'    <rect x="0" y="{s+bw}" width="{cw}" height="{f-bw}" fill="{fill}"/>',
        '  </g>',
        f'  <g id="menu-shadow-topright" transform="translate({ox+t+cw},{oy})">',
        f'    <rect x="0" y="0" width="{t}" height="{t}" fill="#000000" fill-opacity="0"/>',
        f'    <path d="{tr_ring}" fill="url(#msh_tr)"/>',
        f'    <path d="{tr_bdr}" fill="{border}"/>',
        f'    <path d="{tr_fill}" fill="{fill}"/>',
        '  </g>',
        f'  <g id="menu-shadow-left" transform="translate({ox},{oy+t})">',
        f'    <rect x="0" y="0" width="{s}" height="{ch}" fill="url(#msh_l)"/>',
        f'    <rect x="{s}" y="0" width="{bw}" height="{ch}" fill="{border}"/>',
        f'    <rect x="{s+bw}" y="0" width="{f-bw}" height="{ch}" fill="{fill}"/>',
        '  </g>',
        f'  <g id="menu-shadow-right" transform="translate({ox+t+cw},{oy+t})">',
        f'    <rect x="0" y="0" width="{f-bw}" height="{ch}" fill="{fill}"/>',
        f'    <rect x="{f-bw}" y="0" width="{bw}" height="{ch}" fill="{border}"/>',
        f'    <rect x="{f}" y="0" width="{s}" height="{ch}" fill="url(#msh_r)"/>',
        '  </g>',
        f'  <g id="menu-shadow-bottomleft" transform="translate({ox},{oy+t+ch})">',
        f'    <rect x="0" y="0" width="{t}" height="{t}" fill="#000000" fill-opacity="0"/>',
        f'    <path d="{bl_ring}" fill="url(#msh_bl)"/>',
        f'    <path d="{bl_bdr}" fill="{border}"/>',
        f'    <path d="{bl_fill}" fill="{fill}"/>',
        '  </g>',
        f'  <g id="menu-shadow-bottom" transform="translate({ox+t},{oy+t+ch})">',
        f'    <rect x="0" y="0" width="{cw}" height="{f-bw}" fill="{fill}"/>',
        f'    <rect x="0" y="{f-bw}" width="{cw}" height="{bw}" fill="{border}"/>',
        f'    <rect x="0" y="{f}" width="{cw}" height="{s}" fill="url(#msh_b)"/>',
        '  </g>',
        f'  <g id="menu-shadow-bottomright" transform="translate({ox+t+cw},{oy+t+ch})">',
        f'    <rect x="0" y="0" width="{t}" height="{t}" fill="#000000" fill-opacity="0"/>',
        f'    <path d="{br_ring}" fill="url(#msh_br)"/>',
        f'    <path d="{br_bdr}" fill="{border}"/>',
        f'    <path d="{br_fill}" fill="{fill}"/>',
        '  </g>',
        f'  <rect id="menu-shadow-hint-top"    x="{hx}" y="{oy}"      width="2" height="{s}" fill="#b74aff"/>',
        f'  <rect id="menu-shadow-hint-bottom" x="{hx+6}" y="{oy}"    width="2" height="{s}" fill="#b74aff"/>',
        f'  <rect id="menu-shadow-hint-left"   x="{hx}" y="{oy+s+6}"  width="{s}" height="2" fill="#b74aff"/>',
        f'  <rect id="menu-shadow-hint-right"  x="{hx}" y="{oy+s+12}" width="{s}" height="2" fill="#b74aff"/>',
    ])
    return defs, body


def build_svg(p: dict) -> str:
    # Organized neatly on a 1400x1200 canvas with zero overlap
    msh_defs, msh_body = menu_shadow_slices(
        840, 10, 28, 28, f=4, s=6,
        fill=p["menu_bg"], border=p["menu_border"], bw=1,
        is_dark=(p["mode"] == "dark"),
    )
    chunks = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="1200" viewBox="0 0 1400 1200">',
        msh_defs,

        # --- Row 1 (y=10): Window, Menubar, Toolbar, Panel, Common Frame, Focus, Menu, Tooltip ---
        f'  <rect id="window-normal" x="10" y="10" width="32" height="32" fill="{p["bg"]}"/>',
        f'  <rect id="menubar-normal" x="56" y="10" width="32" height="32" fill="{p["header"]}"/>',
        f'  <rect id="toolbar-normal" x="102" y="10" width="32" height="32" fill="{p["header"]}"/>',
        f'  <rect id="titlebar-normal" x="148" y="10" width="32" height="32" fill="{p["header"]}"/>',
        f'  <rect id="titlebar-focused" x="192" y="10" width="32" height="32" fill="{p["header"]}"/>',
        nine_slice("panel-normal",   240, 10, 24, 24, 8,  p["base"],       p["btn_border"], 1),
        nine_slice("common-normal",  310, 10, 24, 24, 8,  p["base"],       p["btn_border"], 1, 0.0),
        nine_slice("common-focused", 380, 10, 24, 24, 8,  p["base"],       p["accent"], 1, 0.0),
        nine_slice("focus",          450, 10, 20, 20, 6,  p["accent"],     p["accent"], 1, 0.0, 0.75),
        # Ultra-compact Material 3 Popup Menu (r=4 corners matching frame.*=4, 1px hairline border + custom menu-shadow-*)
        nine_slice("menu-normal",    520, 10, 28, 28, 4,  p["menu_bg"],    p["menu_border"], 1),
        # Elevated Material 3 Tooltip (r=10)
        nine_slice("tooltip-normal", 600, 10, 28, 28, 10, p["tooltip_bg"], p["tooltip_border"], 1),
        # Dock frame
        nine_slice("dock-normal",    680, 10, 20, 20, 6,  p["bg"],         p["btn_border"], 1),
        nine_slice("dock-focused",   740, 10, 20, 20, 6,  p["bg"],         p["accent"], 1),
        # Composited Popup Menu Shadow + Frame (exact 1:1 f=4 + s=6, eliminates Default.svg translucent border)
        msh_body,

        # --- Row 2 (y=90): Push Buttons (r=10 crisp Material 3 rounded buttons) ---
        nine_slice("button-normal",   10,  90, 24, 16, 10, p["btn"],       p["btn_border"], 1),
        nine_slice("button-focused",  76,  90, 24, 16, 10, p["btn_hover"], p["accent"], 1),
        nine_slice("button-pressed",  142, 90, 24, 16, 10, p["btn_press"], p["accent"], 1),
        nine_slice("button-toggled",  208, 90, 24, 16, 10, p["container"], p["accent"], 1),
        nine_slice("button-disabled", 274, 90, 24, 16, 10, p["bg"],        p["btn_border"], 1, 0.55),

        # --- Row 3 (y=165): Flat Toolbar Buttons (r=8) ---
        nine_slice_transparent("tbutton-normal", 10, 165, 20, 16, 8),
        nine_slice("tbutton-focused",  60,  165, 20, 16, 8, p["btn_hover"], None, 0),
        nine_slice("tbutton-pressed",  110, 165, 20, 16, 8, p["container"], None, 0),
        nine_slice("tbutton-toggled",  160, 165, 20, 16, 8, p["container"], None, 0),
        nine_slice_transparent("tbutton-disabled", 210, 165, 20, 16, 8),

        # --- Row 4 (y=235): LineEdit / ComboBox (r=10 crisp GRID OS rounded input!) ---
        nine_slice("lineedit-normal",   10,  235, 28, 14, 10, p["base"], p["btn_border"], 1),
        nine_slice("lineedit-focused",  80,  235, 28, 14, 10, p["base"], p["accent"], 2),
        nine_slice("lineedit-disabled", 150, 235, 28, 14, 10, p["bg"],   p["btn_border"], 1, 0.6),
        nine_slice("combo-normal",      230, 235, 28, 14, 10, p["btn"],       p["btn_border"], 1),
        nine_slice("combo-focused",     300, 235, 28, 14, 10, p["btn_hover"], p["accent"], 1),
        nine_slice("combo-pressed",     370, 235, 28, 14, 10, p["container"], p["accent"], 1),
        nine_slice("combo-toggled",     440, 235, 28, 14, 10, p["container"], p["accent"], 1),

        # --- Row 5 (y=310): Ultra-Compact Density MenuItem & MenuBarItem (ALL states! Zero Default.svg fallback!) ---
        # CRITICAL: menuitem-normal MUST be transparent so QMenu has ZERO double border!
        nine_slice_transparent("menuitem-normal", 10, 310, 24, 14, 3),
        nine_slice("menuitem-focused",  70,  310, 24, 14, 3, p["menu_hover"], None, 0),
        nine_slice("menuitem-toggled",  130, 310, 24, 14, 3, p["menu_hover"], None, 0),
        nine_slice("menuitem-pressed",  190, 310, 24, 14, 3, p["menu_press"], None, 0),
        nine_slice_transparent("menubaritem-normal", 260, 310, 20, 14, 3),
        nine_slice("menubaritem-focused", 316, 310, 20, 14, 3, p["btn_hover"], None, 0),
        nine_slice("menubaritem-toggled", 372, 310, 20, 14, 3, p["menu_hover"], None, 0),
        nine_slice("menubaritem-pressed", 428, 310, 20, 14, 3, p["menu_press"], None, 0),
        # Menu separator (crisp 1px hairline inside 3px transparent spacer matching menu_separator_height=3)
        f'  <g id="menuitem-separator" transform="translate(500,319)"><rect x="0" y="0" width="40" height="3" fill="#000000" fill-opacity="0"/><rect x="0" y="1" width="40" height="1" fill="{p["menu_sep"]}"/></g>',
        f'  <g id="menuitem-right-normal" transform="translate(560,316)"><path d="M3.5,2 L7.5,5.5 L3.5,9" fill="none" stroke="{p["text_muted"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>',
        f'  <g id="menuitem-right-focused" transform="translate(580,316)"><path d="M3.5,2 L7.5,5.5 L3.5,9" fill="none" stroke="{p["on_container"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>',
        f'  <g id="menuitem-left-normal" transform="translate(600,316)"><path d="M7.5,2 L3.5,5.5 L7.5,9" fill="none" stroke="{p["text_muted"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>',
        f'  <g id="menuitem-left-focused" transform="translate(620,316)"><path d="M7.5,2 L3.5,5.5 L7.5,9" fill="none" stroke="{p["on_container"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>',

        # --- Row 6 (y=385): ItemView & HeaderSection (r=8 smooth Places/List selection pills!) ---
        nine_slice_transparent("itemview-normal", 10, 385, 24, 14, 8),
        nine_slice("itemview-focused",  70,  385, 24, 14, 8, p["row_hover"], None, 0),
        nine_slice("itemview-toggled",  130, 385, 24, 14, 8, p["container"], None, 0),
        nine_slice("itemview-pressed",  190, 385, 24, 14, 8, p["container"], None, 0),
        nine_slice("header-normal",     260, 385, 24, 14, 2, p["header"],    p["btn_border"], 1),
        nine_slice("header-focused",    310, 385, 24, 14, 2, p["btn_hover"], p["btn_border"], 1),
        nine_slice("header-pressed",    360, 385, 24, 14, 2, p["container"], p["accent"], 1),
        nine_slice("header-toggled",    410, 385, 24, 14, 2, p["btn_hover"], p["accent"], 1),

        # --- Row 7 (y=460): Tabs & TabFrame (r=10) ---
        nine_slice_transparent("tab-normal", 10, 460, 24, 14, 10),
        nine_slice("tab-focused",      76,  460, 24, 14, 10, p["btn_hover"], None, 0),
        nine_slice("tab-toggled",      142, 460, 24, 14, 10, p["container"], None, 0),
        nine_slice("tabframe-normal",  208, 460, 24, 24, 10, p["base"],      p["btn_border"], 1),

        # --- Row 8 (y=545): Progressbar / Capacity Bar & Sliders (r=3 crisp flat pill!) ---
        nine_slice("progress-normal",           10,  545, 24, 4, 3, p["groove"], None, 0),
        nine_slice("progress-pattern-normal",   60,  545, 24, 4, 3, p["accent"], None, 0),
        nine_slice("progress-pattern-disabled", 110, 545, 24, 4, 3, p["scroll_bg"], None, 0),
        nine_slice("slider-normal",             160, 545, 24, 4, 3, p["groove"], None, 0),
        nine_slice("slider-toggled",            210, 545, 24, 4, 3, p["accent"], None, 0),

        # Slider cursor (18x18 Material You dot)
        f'  <g id="slidercursor-normal" transform="translate(270,540)"><circle cx="9" cy="9" r="7" fill="{p["accent"]}"/></g>',
        f'  <g id="slidercursor-focused" transform="translate(300,540)"><circle cx="9" cy="9" r="8" fill="{p["accent_hover"]}" stroke="{p["container"]}" stroke-width="2"/></g>',
        f'  <g id="slidercursor-disabled" transform="translate(330,540)"><circle cx="9" cy="9" r="6.5" fill="{p["scroll_bg"]}"/></g>',

        # --- Row 9 (y=600): Overlay Pill Scrollbar Slider (r=4) ---
        nine_slice("scrollbarslider-normal",  10, 600, 2, 20, 4, p["scroll_bg"],    None, 0, 0.58),
        nine_slice("scrollbarslider-focused", 34, 600, 2, 20, 4, p["scroll_hover"], None, 0, 0.88),
        nine_slice("scrollbarslider-pressed", 58, 600, 2, 20, 4, p["accent"],       None, 0, 1.00),

        # --- Row 10 (y=670): Material 3 Checkboxes & Radio Buttons (18x18 — exact Kvantum IDs!) ---
        f'  <g id="checkbox-normal" transform="translate(10,670)"><rect x="1.5" y="1.5" width="15" height="15" rx="4" fill="none" stroke="{p["text_muted"]}" stroke-width="1.8"/></g>',
        f'  <g id="checkbox-focused" transform="translate(40,670)"><rect x="1.5" y="1.5" width="15" height="15" rx="4" fill="none" stroke="{p["accent"]}" stroke-width="1.8"/></g>',
        f'  <g id="checkbox-disabled" transform="translate(330,670)" opacity="0.45"><rect x="1.5" y="1.5" width="15" height="15" rx="4" fill="none" stroke="{p["text_muted"]}" stroke-width="1.8"/></g>',
        f'  <g id="checkbox-checked-normal" transform="translate(70,670)"><rect x="1" y="1" width="16" height="16" rx="4.5" fill="{p["accent"]}"/><path d="M4.8 9.2 L7.8 12.2 L13.5 6.2" fill="none" stroke="{p["accent_text"]}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/></g>',
        f'  <g id="checkbox-checked-focused" transform="translate(100,670)"><rect x="1" y="1" width="16" height="16" rx="4.5" fill="{p["accent_hover"]}"/><path d="M4.8 9.2 L7.8 12.2 L13.5 6.2" fill="none" stroke="{p["accent_text"]}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/></g>',
        f'  <g id="checkbox-checked-disabled" transform="translate(360,670)" opacity="0.45"><rect x="1" y="1" width="16" height="16" rx="4.5" fill="{p["text_muted"]}"/><path d="M4.8 9.2 L7.8 12.2 L13.5 6.2" fill="none" stroke="{p["accent_text"]}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/></g>',
        f'  <g id="checkbox-tristate-normal" transform="translate(130,670)"><rect x="1" y="1" width="16" height="16" rx="4.5" fill="{p["accent"]}"/><line x1="5" y1="9" x2="13" y2="9" stroke="{p["accent_text"]}" stroke-width="2.2" stroke-linecap="round"/></g>',
        f'  <g id="checkbox-tristate-focused" transform="translate(160,670)"><rect x="1" y="1" width="16" height="16" rx="4.5" fill="{p["accent_hover"]}"/><line x1="5" y1="9" x2="13" y2="9" stroke="{p["accent_text"]}" stroke-width="2.2" stroke-linecap="round"/></g>',
        f'  <g id="radio-normal" transform="translate(200,670)"><circle cx="9" cy="9" r="7.2" fill="none" stroke="{p["text_muted"]}" stroke-width="1.8"/></g>',
        f'  <g id="radio-focused" transform="translate(230,670)"><circle cx="9" cy="9" r="7.2" fill="none" stroke="{p["accent"]}" stroke-width="1.8"/></g>',
        f'  <g id="radio-disabled" transform="translate(390,670)" opacity="0.45"><circle cx="9" cy="9" r="7.2" fill="none" stroke="{p["text_muted"]}" stroke-width="1.8"/></g>',
        f'  <g id="radio-checked-normal" transform="translate(260,670)"><circle cx="9" cy="9" r="7.2" fill="none" stroke="{p["accent"]}" stroke-width="1.8"/><circle cx="9" cy="9" r="4" fill="{p["accent"]}"/></g>',
        f'  <g id="radio-checked-focused" transform="translate(290,670)"><circle cx="9" cy="9" r="7.2" fill="none" stroke="{p["accent_hover"]}" stroke-width="1.8"/><circle cx="9" cy="9" r="4.2" fill="{p["accent_hover"]}"/></g>',
        f'  <g id="radio-checked-disabled" transform="translate(420,670)" opacity="0.45"><circle cx="9" cy="9" r="7.2" fill="none" stroke="{p["text_muted"]}" stroke-width="1.8"/><circle cx="9" cy="9" r="4" fill="{p["text_muted"]}"/></g>',

        # --- Row 11 (y=720): Crisp Material Arrows, Spinners & Tree Expanders ---
        f'  <g id="arrow-up-normal" transform="translate(10,720)"><path d="M2,7 L5,3.5 L8,7" fill="none" stroke="{p["text"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>',
        f'  <g id="arrow-up-focused" transform="translate(30,720)"><path d="M2,7 L5,3.5 L8,7" fill="none" stroke="{p["accent"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>',
        f'  <g id="arrow-up-disabled" transform="translate(50,720)"><path d="M2,7 L5,3.5 L8,7" fill="none" stroke="{p["text_muted"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>',
        f'  <g id="arrow-down-normal" transform="translate(80,720)"><path d="M2,3.5 L5,7 L8,3.5" fill="none" stroke="{p["text"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>',
        f'  <g id="arrow-down-focused" transform="translate(100,720)"><path d="M2,3.5 L5,7 L8,3.5" fill="none" stroke="{p["accent"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>',
        f'  <g id="arrow-down-disabled" transform="translate(120,720)"><path d="M2,3.5 L5,7 L8,3.5" fill="none" stroke="{p["text_muted"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>',
        f'  <g id="arrow-left-normal" transform="translate(150,720)"><path d="M7,2 L3.5,5 L7,8" fill="none" stroke="{p["text"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>',
        f'  <g id="arrow-left-focused" transform="translate(170,720)"><path d="M7,2 L3.5,5 L7,8" fill="none" stroke="{p["accent"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>',
        f'  <g id="arrow-left-disabled" transform="translate(190,720)"><path d="M7,2 L3.5,5 L7,8" fill="none" stroke="{p["text_muted"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>',
        f'  <g id="arrow-right-normal" transform="translate(220,720)"><path d="M3.5,2 L7,5 L3.5,8" fill="none" stroke="{p["text"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>',
        f'  <g id="arrow-right-focused" transform="translate(240,720)"><path d="M3.5,2 L7,5 L3.5,8" fill="none" stroke="{p["accent"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>',
        f'  <g id="arrow-right-disabled" transform="translate(260,720)"><path d="M3.5,2 L7,5 L3.5,8" fill="none" stroke="{p["text_muted"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>',
        # Transparent toolbar popup-arrow stubs (keeps Dolphin/KDE toolbars minimal without Default.svg fallback)
        '  <rect id="tarrow-down-normal"   x="280" y="720" width="1" height="1" fill="#000000" fill-opacity="0"/>',
        '  <rect id="tarrow-down-focused"  x="282" y="720" width="1" height="1" fill="#000000" fill-opacity="0"/>',
        '  <rect id="tarrow-down-pressed"  x="284" y="720" width="1" height="1" fill="#000000" fill-opacity="0"/>',
        '  <rect id="tarrow-down-toggled"  x="286" y="720" width="1" height="1" fill="#000000" fill-opacity="0"/>',
        '  <rect id="tarrow-down-disabled" x="288" y="720" width="1" height="1" fill="#000000" fill-opacity="0"/>',
        '  <rect id="tarrow-normal"        x="290" y="720" width="1" height="1" fill="#000000" fill-opacity="0"/>',
        '  <rect id="tarrow-focused"       x="292" y="720" width="1" height="1" fill="#000000" fill-opacity="0"/>',
        '  <rect id="tarrow-pressed"       x="294" y="720" width="1" height="1" fill="#000000" fill-opacity="0"/>',
        '  <rect id="tarrow-disabled"      x="296" y="720" width="1" height="1" fill="#000000" fill-opacity="0"/>',

        # SpinBox +/- indicators
        f'  <g id="spin-plus-normal" transform="translate(300,720)"><path d="M5,2 L5,8 M2,5 L8,5" stroke="{p["text"]}" stroke-width="1.6" stroke-linecap="round"/></g>',
        f'  <g id="spin-plus-focused" transform="translate(320,720)"><path d="M5,2 L5,8 M2,5 L8,5" stroke="{p["accent"]}" stroke-width="1.6" stroke-linecap="round"/></g>',
        f'  <g id="spin-plus-pressed" transform="translate(340,720)"><path d="M5,2 L5,8 M2,5 L8,5" stroke="{p["accent_hover"]}" stroke-width="1.6" stroke-linecap="round"/></g>',
        f'  <g id="spin-plus-disabled" transform="translate(360,720)"><path d="M5,2 L5,8 M2,5 L8,5" stroke="{p["text_muted"]}" stroke-width="1.6" stroke-linecap="round"/></g>',
        f'  <g id="spin-minus-normal" transform="translate(390,720)"><path d="M2,5 L8,5" stroke="{p["text"]}" stroke-width="1.6" stroke-linecap="round"/></g>',
        f'  <g id="spin-minus-focused" transform="translate(410,720)"><path d="M2,5 L8,5" stroke="{p["accent"]}" stroke-width="1.6" stroke-linecap="round"/></g>',
        f'  <g id="spin-minus-pressed" transform="translate(430,720)"><path d="M2,5 L8,5" stroke="{p["accent_hover"]}" stroke-width="1.6" stroke-linecap="round"/></g>',
        f'  <g id="spin-minus-disabled" transform="translate(450,720)"><path d="M2,5 L8,5" stroke="{p["text_muted"]}" stroke-width="1.6" stroke-linecap="round"/></g>',
        f'  <g id="spin-up-normal" transform="translate(480,720)"><path d="M2,7 L5,3.5 L8,7" fill="none" stroke="{p["text"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>',
        f'  <g id="spin-up-focused" transform="translate(500,720)"><path d="M2,7 L5,3.5 L8,7" fill="none" stroke="{p["accent"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>',
        f'  <g id="spin-up-pressed" transform="translate(520,720)"><path d="M2,7 L5,3.5 L8,7" fill="none" stroke="{p["accent_hover"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>',
        f'  <g id="spin-up-disabled" transform="translate(540,720)"><path d="M2,7 L5,3.5 L8,7" fill="none" stroke="{p["text_muted"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>',
        f'  <g id="spin-down-normal" transform="translate(570,720)"><path d="M2,3.5 L5,7 L8,3.5" fill="none" stroke="{p["text"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>',
        f'  <g id="spin-down-focused" transform="translate(590,720)"><path d="M2,3.5 L5,7 L8,3.5" fill="none" stroke="{p["accent"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>',
        f'  <g id="spin-down-pressed" transform="translate(610,720)"><path d="M2,3.5 L5,7 L8,3.5" fill="none" stroke="{p["accent_hover"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>',
        f'  <g id="spin-down-disabled" transform="translate(630,720)"><path d="M2,3.5 L5,7 L8,3.5" fill="none" stroke="{p["text_muted"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>',

        # Tree expanders (clean Material chevrons)
        f'  <g id="tree-plus-normal" transform="translate(670,719)"><path d="M4,2.5 L8,6 L4,9.5" fill="none" stroke="{p["text_muted"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>',
        f'  <g id="tree-plus-focused" transform="translate(690,719)"><path d="M4,2.5 L8,6 L4,9.5" fill="none" stroke="{p["accent"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>',
        f'  <g id="tree-plus-disabled" transform="translate(710,719)"><path d="M4,2.5 L8,6 L4,9.5" fill="none" stroke="{p["groove"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>',
        f'  <g id="tree-minus-normal" transform="translate(740,719)"><path d="M2.5,4 L6,8 L9.5,4" fill="none" stroke="{p["text_muted"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>',
        f'  <g id="tree-minus-focused" transform="translate(760,719)"><path d="M2.5,4 L6,8 L9.5,4" fill="none" stroke="{p["accent"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>',
        f'  <g id="tree-minus-disabled" transform="translate(780,719)"><path d="M2.5,4 L6,8 L9.5,4" fill="none" stroke="{p["groove"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>',

        # Tab close button (clean x)
        f'  <g id="tab-close-normal" transform="translate(820,719)"><path d="M3,3 L9,9 M9,3 L3,9" stroke="{p["text_muted"]}" stroke-width="1.6" stroke-linecap="round"/></g>',
        f'  <g id="tab-close-focused" transform="translate(840,719)"><circle cx="6" cy="6" r="6" fill="{p["btn_hover"]}"/><path d="M3.5,3.5 L8.5,8.5 M8.5,3.5 L3.5,8.5" stroke="{p["text"]}" stroke-width="1.6" stroke-linecap="round"/></g>',
        f'  <g id="tab-close-pressed" transform="translate(860,719)"><circle cx="6" cy="6" r="6" fill="{p["container"]}"/><path d="M3.5,3.5 L8.5,8.5 M8.5,3.5 L3.5,8.5" stroke="{p["on_container"]}" stroke-width="1.6" stroke-linecap="round"/></g>',
        f'  <g id="tab-close-disabled" transform="translate(880,719)"><path d="M3,3 L9,9 M9,3 L3,9" stroke="{p["groove"]}" stroke-width="1.5" stroke-linecap="round"/></g>',

        '</svg>\n',
    ]
    return "\n".join(chunks)


def build_kvconfig(p: dict) -> str:
    return f'''[%General]
author=GRID OS KDE 6 Theme
comment=GRID OS Material You {p['mode'].title()} ({p['label']}) — Expressive Material 3 Kvantum Style
translucent_windows=false
blurring=true
popup_blurring=false
animate_states=true
animation_duration=160
click_behavior=0
composite=true
group_toolbar_buttons=false
merge_menubar_with_toolbar=true
menubar_mouse_tracking=true
no_window_pattern=true
respect_DE=true
scroll_width=9
scroll_arrows=false
scroll_min_extent=44
scrollbar_in_view=true
transient_scrollbar=true
transient_groove=false
slider_width=6
slider_handle_width=18
slider_handle_length=18
small_icon_size=16
large_icon_size=32
button_icon_size=16
toolbar_icon_size=22
layout_spacing=6
layout_margin=8
submenu_overlap=2
submenu_delay=180
tooltip_delay=350
tree_branch_line=false
x11drag=menubar_and_primary_toolbar
check_size=18
textless_progressbar=false
progressbar_thickness=6
menu_separator_height=3
menu_shadow_depth=6
tooltip_shadow_depth=6
combo_as_lineedit=true
combo_menu=true
hide_combo_checkboxes=true
combo_focus_rect=false
inline_spin_indicators=true
vertical_spin_indicators=false
spin_button_width=24

[GeneralColors]
window.color={p['bg']}
base.color={p['base']}
alt.base.color={p['alt_base']}
button.color={p['btn']}
light.color={p['base']}
mid.light.color={p['btn_hover']}
dark.color={p['btn_border']}
mid.color={p['groove']}
highlight.color={p['accent']}
inactive.highlight.color={p['container']}
text.color={p['text']}
window.text.color={p['text']}
button.text.color={p['text']}
disabled.text.color={p['text_muted']}
tooltip.text.color={p['tooltip_fg']}
highlight.text.color={p['accent_text']}
link.color={p['accent']}
link.visited.color={p['accent_hover']}
progress.indicator.text.color={p['accent_text']}

[Hacks]
transparent_dolphin_view=false
transparent_pcmanfm_sidepane=false
transparent_pcmanfm_view=false
blur_translucent=true
transparent_ktitle_label=true
transparent_menutitle=true
kcapacitybar_as_progressbar=true
respect_darkness=true
force_size_grip=false
tint_on_mouseover=0
no_selection_tint=true
disabled_icon_opacity=55
normal_default_pushbutton=true
single_top_toolbar=true
middle_click_scroll=true
transparent_arrow_button=true

[PanelButtonCommand]
frame=true
frame.element=button
frame.top=10
frame.bottom=10
frame.left=10
frame.right=10
interior=true
interior.element=button
indicator.element=arrow
indicator.size=9
text.normal.color={p['text']}
text.focus.color={p['text']}
text.press.color={p['on_container']}
text.toggle.color={p['on_container']}
text.shadow=false
text.margin.left=8
text.margin.right=8
text.margin.top=3
text.margin.bottom=3
text.iconspacing=6
min_width=+0.3font
min_height=+0.3font
frame.expansion=0

[PanelButtonTool]
inherits=PanelButtonCommand
frame=true
frame.element=tbutton
frame.top=8
frame.bottom=8
frame.left=8
frame.right=8
interior=true
interior.element=tbutton

[ToolbarButton]
inherits=PanelButtonTool
indicator.element=tarrow
indicator.size=0
text.margin.left=6
text.margin.right=6

[GenericFrame]
inherits=PanelButtonCommand
frame=true
interior=false
frame.element=common
interior.element=common
frame.top=8
frame.bottom=8
frame.left=8
frame.right=8

[Focus]
inherits=PanelButtonCommand
frame=true
interior=false
frame.element=focus
frame.top=6
frame.bottom=6
frame.left=6
frame.right=6

[LineEdit]
inherits=PanelButtonCommand
frame=true
frame.element=lineedit
frame.top=10
frame.bottom=10
frame.left=10
frame.right=10
interior=true
interior.element=lineedit
text.normal.color={p['text']}
text.focus.color={p['text']}
text.margin.left=4
text.margin.right=4
text.margin.top=2
text.margin.bottom=2

[ComboBox]
inherits=PanelButtonCommand
frame=true
frame.element=combo
frame.top=10
frame.bottom=10
frame.left=10
frame.right=10
interior=true
interior.element=combo
indicator.element=arrow-down
indicator.size=10
text.margin.left=6
text.margin.right=6
text.margin.top=2
text.margin.bottom=2

[IndicatorSpinBox]
inherits=LineEdit
frame=true
frame.element=lineedit
interior=true
interior.element=lineedit
indicator.element=spin
indicator.size=8
text.margin.left=8
text.margin.right=8
text.margin.top=4
text.margin.bottom=4

[DropDownButton]
inherits=PanelButtonTool
indicator.element=tarrow-down
indicator.size=0

[IndicatorArrow]
indicator.element=arrow
indicator.size=10

[TreeExpander]
inherits=PanelButtonCommand
indicator.size=12
indicator.element=tree

[HeaderSection]
inherits=PanelButtonCommand
frame=true
frame.element=header
interior=true
interior.element=header
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2
text.normal.color={p['text_muted']}
text.focus.color={p['text']}
text.press.color={p['on_container']}
text.toggle.color={p['text']}

[Menu]
inherits=PanelButtonCommand
frame=true
frame.element=menu
frame.top=4
frame.bottom=4
frame.left=4
frame.right=4
interior=true
interior.element=menu
frame.expansion=0
text.normal.color={p['text']}
text.shadow=false
text.margin=0
text.margin.top=0
text.margin.bottom=0
text.margin.left=0
text.margin.right=0

[MenuItem]
inherits=PanelButtonCommand
frame=true
frame.element=menuitem
frame.top=2
frame.bottom=2
frame.left=3
frame.right=3
interior=true
interior.element=menuitem
indicator.element=menuitem
indicator.size=9
text.normal.color={p['text']}
text.focus.color={p['on_container']}
text.press.color={p['on_container']}
text.toggle.color={p['on_container']}
text.shadow=false
text.bold=false
text.margin=true
text.margin.top=0
text.margin.bottom=0
text.margin.left=3
text.margin.right=4
text.iconspacing=4
min_width=0
min_height=0
frame.expansion=0

[MenuBar]
inherits=PanelButtonCommand
frame=false
interior=true
interior.element=menubar
text.normal.color={p['text']}
text.focus.color={p['accent']}
frame.expansion=0

[MenuBarItem]
inherits=PanelButtonCommand
frame=true
frame.element=menubaritem
frame.top=2
frame.bottom=2
frame.left=4
frame.right=4
interior=true
interior.element=menubaritem
text.normal.color={p['text']}
text.focus.color={p['on_container']}
text.press.color={p['on_container']}
text.toggle.color={p['on_container']}
text.margin=true
text.margin.left=3
text.margin.right=3
text.margin.top=0
text.margin.bottom=0
min_width=0
min_height=0
frame.expansion=0

[Toolbar]
frame=false
interior=true
interior.element=toolbar

[ToolTip]
inherits=GenericFrame
frame=true
frame.element=tooltip
frame.top=10
frame.bottom=10
frame.left=10
frame.right=10
interior=true
interior.element=tooltip
text.normal.color={p['tooltip_fg']}
text.shadow=false
text.margin.top=2
text.margin.bottom=2
text.margin.left=4
text.margin.right=4
frame.expansion=0

[Tab]
inherits=PanelButtonCommand
frame=true
frame.element=tab
frame.top=10
frame.bottom=10
frame.left=10
frame.right=10
interior=true
interior.element=tab
indicator.element=tab
indicator.size=12
text.normal.color={p['text_muted']}
text.focus.color={p['text']}
text.toggle.color={p['on_container']}
text.margin.left=8
text.margin.right=8
text.margin.top=2
text.margin.bottom=2

[TabFrame]
inherits=PanelButtonCommand
frame=true
frame.element=tabframe
frame.top=10
frame.bottom=10
frame.left=10
frame.right=10
interior=true
interior.element=tabframe

[ItemView]
inherits=PanelButtonCommand
frame=true
frame.element=itemview
frame.top=8
frame.bottom=8
frame.left=8
frame.right=8
interior=true
interior.element=itemview
text.normal.color={p['text']}
text.focus.color={p['text']}
text.press.color={p['on_container']}
text.toggle.color={p['on_container']}
text.margin.top=3
text.margin.bottom=3
text.margin.left=6
text.margin.right=6

[Slider]
inherits=PanelButtonCommand
frame=true
frame.element=slider
frame.top=3
frame.bottom=3
frame.left=3
frame.right=3
interior=true
interior.element=slider
focusFrame=false

[SliderCursor]
inherits=PanelButtonCommand
frame=false
interior=true
interior.element=slidercursor

[Progressbar]
inherits=PanelButtonCommand
frame=true
frame.element=progress
frame.top=3
frame.bottom=3
frame.left=3
frame.right=3
interior=true
interior.element=progress
text.margin=0
text.normal.color={p['text']}
frame.expansion=0

[ProgressbarContents]
inherits=PanelButtonCommand
frame=true
frame.element=progress-pattern
frame.top=3
frame.bottom=3
frame.left=3
frame.right=3
interior=true
interior.element=progress-pattern

[Scrollbar]
inherits=PanelButtonCommand
indicator.element=arrow
indicator.size=0

[ScrollbarSlider]
inherits=PanelButtonCommand
frame=true
frame.element=scrollbarslider
frame.top=4
frame.bottom=4
frame.left=4
frame.right=4
interior=true
interior.element=scrollbarslider
indicator.size=0

[ScrollbarGroove]
frame=false
interior=false

[CheckBox]
inherits=PanelButtonCommand
frame=false
interior=true
interior.element=checkbox
indicator.size=18
text.normal.color={p['text']}
text.focus.color={p['text']}

[RadioButton]
inherits=PanelButtonCommand
frame=false
interior=true
interior.element=radio
indicator.size=18
text.normal.color={p['text']}
text.focus.color={p['text']}

[Dock]
inherits=PanelButtonCommand
frame=true
frame.element=dock
interior=true
interior.element=dock
frame.top=6
frame.bottom=6
frame.left=6
frame.right=6

[DockTitle]
inherits=PanelButtonCommand
frame=false
interior=false
text.normal.color={p['text_muted']}
text.focus.color={p['text']}

[TitleBar]
inherits=PanelButtonCommand
frame=false
interior=true
interior.element=titlebar

[GroupBox]
inherits=GenericFrame
frame=false
text.shadow=false
text.normal.color={p['text_muted']}
text.bold=true

[StatusBar]
inherits=GenericFrame
frame=false
interior=false

[Window]
interior=true
interior.element=window
frame=false

[Panel]
inherits=PanelButtonCommand
frame=true
frame.element=panel
frame.top=8
frame.bottom=8
frame.left=8
frame.right=8
interior=true
interior.element=panel
'''


def main():
    count = 0
    for mode in ("light", "dark"):
        mode_cap = "Light" if mode == "light" else "Dark"
        for slug in ACCENTS:
            name = f"GridOS-Material-{mode_cap}{slug}"
            p = make_palette(mode, slug)
            d = os.path.join(KV_ROOT, name)
            os.makedirs(d, exist_ok=True)
            with open(os.path.join(d, f"{name}.svg"), "w", encoding="utf-8") as f:
                f.write(build_svg(p))
            with open(os.path.join(d, f"{name}.kvconfig"), "w", encoding="utf-8") as f:
                f.write(build_kvconfig(p))
            count += 1
    print(f"Generated {count} Material 3 Kvantum themes (v3.0) in {KV_ROOT}")


if __name__ == "__main__":
    main()
