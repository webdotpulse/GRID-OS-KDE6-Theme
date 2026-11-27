#!/usr/bin/env python3
"""Generate KDE Plasma 6 GRID OS Material You Desktop Themes (Light & Dark).

Produces pixel-perfect KSvg / FrameSvg .svgz assets matching KDE Plasma 6's exact
Breeze/Nordic FrameSvg specification:
- 100% fill-only cubic Bezier quarter-circles & 1px filled rim paths (ZERO stroke
  bounding-box expansion, so corners align to 0.000px with edges and blur masks)
- Exact (S+R) x (S+R) hollow curved drop shadows wrapping cleanly around rounded corners
  with transparent inner overlap (opacity=0.001) + shadow-hint-*-margin & inset
- Clean Material You widgets: panel-background, dialogs, tooltip, tasks, tabbar,
  button, lineedit, switch, slider, bar_meter, plasmoidheading, viewitem, frame
"""

import gzip
import json
import os
import shutil

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DESKTOPTHEME_DIR = os.path.join(BASE_DIR, "plasma", "desktoptheme")

# Exact cubic Bezier approximation factor for a quarter circle
KAPPA = 0.55228475

THEMES = {
    "GridOS-Material-Light": {
        "name": "GRID OS Material Light",
        "description": "Modern GRID OS Material You frosted light desktop theme for KDE Plasma 6",
        "colors_src": os.path.join(BASE_DIR, "color-schemes", "GridOSMaterialLight.colors"),
        "wallpaper": "GridOS-Material-Day",
        "is_dark": False,
        "panel_bg": "#f1f5fa",
        "panel_alpha": "0.88",
        "panel_opaque": "#f1f5fa",
        "panel_border": "#ffffff",
        "panel_border_alpha": "0.78",
        "dialog_bg": "#f8fafd",
        "dialog_alpha": "0.95",
        "dialog_opaque": "#f8fafd",
        "dialog_border": "#c9d4e4",
        "dialog_border_alpha": "0.85",
        "tooltip_bg": "#ffffff",
        "tooltip_alpha": "0.96",
        "tooltip_border": "#d2d8e2",
        "header_bg": "#edf2fa",
        "header_alpha": "0.88",
        "header_line": "#dadce0",
        "accent": "#1a73e8",
        "accent_hover": "#1765cc",
        "accent_soft": "#d3e3fd",
        "text": "#202124",
        "text_muted": "#5f6368",
        "btn_bg": "#eef2f8",
        "btn_border": "#dadce0",
        "btn_hover_bg": "#e3ebf8",
        "btn_pressed_bg": "#d3e3fd",
        "input_bg": "#ffffff",
        "input_border": "#dadce0",
        "track_off": "#dadce0",
        "track_off_border": "#bdc1c6",
        "thumb_off": "#5f6368",
        "thumb_on": "#ffffff",
        "task_hover": "#202124",
        "task_hover_alpha": "0.08",
        "task_focus_bg": "#1a73e8",
        "task_focus_bg_alpha": "0.10",
        "task_dot_inactive": "#5f6368",
        "task_attention": "#d93025",
        "shadow_color": "#0d1526",
        "shadow_strength": 0.22,
        "view_hover": "#1a73e8",
        "view_hover_alpha": "0.10",
        "view_selected": "#d3e3fd",
        "view_selected_alpha": "0.85",
    },
    "GridOS-Material-Dark": {
        "name": "GRID OS Material Dark",
        "description": "Modern GRID OS Material You frosted dark desktop theme for KDE Plasma 6",
        "colors_src": os.path.join(BASE_DIR, "color-schemes", "GridOSMaterialDark.colors"),
        "wallpaper": "GridOS-Material-Night",
        "is_dark": True,
        "panel_bg": "#202124",
        "panel_alpha": "0.88",
        "panel_opaque": "#202124",
        "panel_border": "#ffffff",
        "panel_border_alpha": "0.14",
        "dialog_bg": "#24262a",
        "dialog_alpha": "0.95",
        "dialog_opaque": "#24262a",
        "dialog_border": "#5f6368",
        "dialog_border_alpha": "0.42",
        "tooltip_bg": "#292a2d",
        "tooltip_alpha": "0.96",
        "tooltip_border": "#5f6368",
        "header_bg": "#2b2d32",
        "header_alpha": "0.92",
        "header_line": "#3c4043",
        "accent": "#8ab4f8",
        "accent_hover": "#aecbfa",
        "accent_soft": "#004a77",
        "text": "#e8eaed",
        "text_muted": "#9aa0a6",
        "btn_bg": "#303236",
        "btn_border": "#4a4d52",
        "btn_hover_bg": "#3c4048",
        "btn_pressed_bg": "#004a77",
        "input_bg": "#1a1c1e",
        "input_border": "#4a4d52",
        "track_off": "#4a4d52",
        "track_off_border": "#5f6368",
        "thumb_off": "#bdc1c6",
        "thumb_on": "#1a1c1e",
        "task_hover": "#e8eaed",
        "task_hover_alpha": "0.10",
        "task_focus_bg": "#8ab4f8",
        "task_focus_bg_alpha": "0.14",
        "task_dot_inactive": "#9aa0a6",
        "task_attention": "#f28b82",
        "shadow_color": "#000000",
        "shadow_strength": 0.42,
        "view_hover": "#8ab4f8",
        "view_hover_alpha": "0.12",
        "view_selected": "#004a77",
        "view_selected_alpha": "0.85",
    },
}


def write_svgz(path: str, svg_content: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with gzip.open(path, "wb", compresslevel=6) as f:
        f.write(svg_content.encode("utf-8"))


def svg_wrap(width: int, height: int, body: str, defs: str = "", palette: dict | None = None) -> str:
    style_block = ""
    if palette:
        style_block = f"""  <style id="current-color-scheme" type="text/css">
    .ColorScheme-Text {{ color:{palette['text']}; stop-color:{palette['text']}; }}
    .ColorScheme-Background {{ color:{palette['dialog_opaque']}; stop-color:{palette['dialog_opaque']}; }}
    .ColorScheme-Highlight {{ color:{palette['accent']}; stop-color:{palette['accent']}; }}
    .ColorScheme-ButtonText {{ color:{palette['text']}; stop-color:{palette['text']}; }}
    .ColorScheme-ButtonBackground {{ color:{palette['btn_bg']}; stop-color:{palette['btn_bg']}; }}
  </style>
"""
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <defs>
{style_block}{defs}  </defs>
{body}
</svg>
'''


def _corner_fill_paths(x0: int, y0: int, r: int, c: int) -> dict[str, str]:
    """Exact fill-only cubic Bezier quarter-circles strictly inside each R x R tile."""
    k = round(KAPPA * r, 4)
    x1, x2, x3 = x0 + r, x0 + r + c, x0 + 2 * r + c
    y1, y2, y3 = y0 + r, y0 + r + c, y0 + 2 * r + c
    return {
        "topleft":     f"M {x1},{y0} L {x1},{y1} L {x0},{y1} C {x0},{y1-k} {x1-k},{y0} {x1},{y0} Z",
        "topright":    f"M {x2},{y0} C {x2+k},{y0} {x3},{y1-k} {x3},{y1} L {x2},{y1} Z",
        "bottomleft":  f"M {x0},{y2} L {x1},{y2} L {x1},{y3} C {x1-k},{y3} {x0},{y2+k} {x0},{y2} Z",
        "bottomright": f"M {x2},{y2} L {x3},{y2} C {x3},{y2+k} {x2+k},{y3} {x2},{y3} Z",
    }


def _corner_rim_paths(x0: int, y0: int, r: int, c: int, bw: float = 1.0) -> dict[str, str]:
    """Fill-only 1px border ribbon paths strictly inside each R x R tile (ZERO stroke bbox mismatch!)."""
    k = round(KAPPA * r, 4)
    ri = max(0.5, r - bw)
    ki = round(KAPPA * ri, 4)
    x1, x2, x3 = x0 + r, x0 + r + c, x0 + 2 * r + c
    y1, y2, y3 = y0 + r, y0 + r + c, y0 + 2 * r + c
    return {
        "topleft": (
            f"M {x1},{y0} C {x1-k},{y0} {x0},{y1-k} {x0},{y1} "
            f"L {x0+bw},{y1} C {x0+bw},{y1-ki} {x1-ki},{y0+bw} {x1},{y0+bw} Z"
        ),
        "topright": (
            f"M {x2},{y0} C {x2+k},{y0} {x3},{y1-k} {x3},{y1} "
            f"L {x3-bw},{y1} C {x3-bw},{y1-ki} {x2+ki},{y0+bw} {x2},{y0+bw} Z"
        ),
        "bottomleft": (
            f"M {x0},{y2} C {x0},{y2+k} {x1-k},{y3} {x1},{y3} "
            f"L {x1},{y3-bw} C {x1-ki},{y3-bw} {x0+bw},{y2+ki} {x0+bw},{y2} Z"
        ),
        "bottomright": (
            f"M {x3},{y2} C {x3},{y2+k} {x2+k},{y3} {x2},{y3} "
            f"L {x2},{y3-bw} C {x2+ki},{y3-bw} {x3-bw},{y2+ki} {x3-bw},{y2} Z"
        ),
    }


def nine_patch_rounded(
    prefix: str,
    x0: int,
    y0: int,
    r: int,
    c: int,
    fill: str,
    fill_opacity: str,
    border: str | None = None,
    border_opacity: str = "1",
    border_width: float = 1.0,
) -> str:
    """Emit exact fill-only 9-patch FrameSvg elements with ZERO stroke attributes."""
    p = f"{prefix}-" if prefix else ""
    parts = []
    fills = _corner_fill_paths(x0, y0, r, c)
    rims = _corner_rim_paths(x0, y0, r, c, border_width) if (border and border_width > 0) else None

    for name in ("topleft", "topright", "bottomleft", "bottomright"):
        if rims:
            parts.append(
                f'  <g id="{p}{name}">\n'
                f'    <path d="{fills[name]}" fill="{fill}" fill-opacity="{fill_opacity}"/>\n'
                f'    <path d="{rims[name]}" fill="{border}" fill-opacity="{border_opacity}"/>\n'
                f'  </g>'
            )
        else:
            parts.append(f'  <path id="{p}{name}" d="{fills[name]}" fill="{fill}" fill-opacity="{fill_opacity}"/>')

    bw = border_width
    edges = [
        ("top",    x0 + r,     y0,         c, r, x0 + r,          y0,               c,  bw),
        ("bottom", x0 + r,     y0 + r + c, c, r, x0 + r,          y0 + 2*r + c - bw, c, bw),
        ("left",   x0,         y0 + r,     r, c, x0,              y0 + r,           bw, c),
        ("right",  x0 + r + c, y0 + r,     r, c, x0 + 2*r + c - bw, y0 + r,         bw, c),
    ]
    for name, rx, ry, rw, rh, bx, by, bwi, bhi in edges:
        if border and border_width > 0:
            parts.append(
                f'  <g id="{p}{name}">\n'
                f'    <rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" fill="{fill}" fill-opacity="{fill_opacity}"/>\n'
                f'    <rect x="{bx}" y="{by}" width="{bwi}" height="{bhi}" fill="{border}" fill-opacity="{border_opacity}"/>\n'
                f'  </g>'
            )
        else:
            parts.append(f'  <rect id="{p}{name}" x="{rx}" y="{ry}" width="{rw}" height="{rh}" fill="{fill}" fill-opacity="{fill_opacity}"/>')

    parts.append(f'  <rect id="{p}center" x="{x0+r}" y="{y0+r}" width="{c}" height="{c}" fill="{fill}" fill-opacity="{fill_opacity}"/>')
    return "\n".join(parts)


def shadow_nine_patch(x0: int, y0: int, s: int, r: int, c: int, color: str, strength: float, uid: str) -> tuple[str, str]:
    """Exact Breeze/Nordic FrameSvg hollow curved shadow 9-patch.

    Each shadow corner is (s + r) x (s + r):
    - Inner r x r quarter-circle is transparent (opacity=0.001) so ZERO shadow bleeds inside
      frosted translucent dialogs or creates corner cutouts.
    - Outer s-thick band wraps smoothly around the rounded corner curve with a radial gradient
      starting cleanly at offset = r / (s + r) and fading to 0 at 100%.
    - Includes shadow-hint-*-margin = s AND shadow-hint-*-inset = s.
    """
    t = s + r
    a0 = round(strength, 3)
    a1 = round(strength * 0.44, 3)
    a2 = round(strength * 0.14, 3)
    ab0 = round(min(0.75, strength * 1.25), 3)
    ab1 = round(min(0.55, strength * 0.55), 3)

    # Radial gradient offsets aligned with outer curve radius r .. (r + s)
    p0 = round(r / t, 4)
    p1 = round((r + s * 0.35) / t, 4)
    p2 = round((r + s * 0.72) / t, 4)

    defs = f'''    <linearGradient id="sh_t_{uid}" x1="0" y1="1" x2="0" y2="0">
      <stop offset="0%" stop-color="{color}" stop-opacity="{a0}"/>
      <stop offset="35%" stop-color="{color}" stop-opacity="{a1}"/>
      <stop offset="72%" stop-color="{color}" stop-opacity="{a2}"/>
      <stop offset="100%" stop-color="{color}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="sh_b_{uid}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{color}" stop-opacity="{ab0}"/>
      <stop offset="35%" stop-color="{color}" stop-opacity="{ab1}"/>
      <stop offset="72%" stop-color="{color}" stop-opacity="{a2}"/>
      <stop offset="100%" stop-color="{color}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="sh_l_{uid}" x1="1" y1="0" x2="0" y2="0">
      <stop offset="0%" stop-color="{color}" stop-opacity="{a0}"/>
      <stop offset="35%" stop-color="{color}" stop-opacity="{a1}"/>
      <stop offset="72%" stop-color="{color}" stop-opacity="{a2}"/>
      <stop offset="100%" stop-color="{color}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="sh_r_{uid}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{color}" stop-opacity="{a0}"/>
      <stop offset="35%" stop-color="{color}" stop-opacity="{a1}"/>
      <stop offset="72%" stop-color="{color}" stop-opacity="{a2}"/>
      <stop offset="100%" stop-color="{color}" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="sh_tl_{uid}" cx="1" cy="1" r="1">
      <stop offset="0" stop-color="{color}" stop-opacity="0"/>
      <stop offset="{p0}" stop-color="{color}" stop-opacity="{a0}"/>
      <stop offset="{p1}" stop-color="{color}" stop-opacity="{a1}"/>
      <stop offset="{p2}" stop-color="{color}" stop-opacity="{a2}"/>
      <stop offset="1" stop-color="{color}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="sh_tr_{uid}" cx="0" cy="1" r="1">
      <stop offset="0" stop-color="{color}" stop-opacity="0"/>
      <stop offset="{p0}" stop-color="{color}" stop-opacity="{a0}"/>
      <stop offset="{p1}" stop-color="{color}" stop-opacity="{a1}"/>
      <stop offset="{p2}" stop-color="{color}" stop-opacity="{a2}"/>
      <stop offset="1" stop-color="{color}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="sh_bl_{uid}" cx="1" cy="0" r="1">
      <stop offset="0" stop-color="{color}" stop-opacity="0"/>
      <stop offset="{p0}" stop-color="{color}" stop-opacity="{ab0}"/>
      <stop offset="{p1}" stop-color="{color}" stop-opacity="{ab1}"/>
      <stop offset="{p2}" stop-color="{color}" stop-opacity="{a2}"/>
      <stop offset="1" stop-color="{color}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="sh_br_{uid}" cx="0" cy="0" r="1">
      <stop offset="0" stop-color="{color}" stop-opacity="0"/>
      <stop offset="{p0}" stop-color="{color}" stop-opacity="{ab0}"/>
      <stop offset="{p1}" stop-color="{color}" stop-opacity="{ab1}"/>
      <stop offset="{p2}" stop-color="{color}" stop-opacity="{a2}"/>
      <stop offset="1" stop-color="{color}" stop-opacity="0"/>
    </radialGradient>
'''

    kr = round(KAPPA * r, 4)
    kt = round(KAPPA * t, 4)

    # Outer bounding coordinates of the 9-patch:
    # X: x0 .. x1(=x0+t) .. x2(=x1+c) .. x3(=x2+t)
    # Y: y0 .. y1(=y0+t) .. y2(=y1+c) .. y3(=y2+t)
    x1, x2, x3 = x0 + t, x0 + t + c, x0 + 2 * t + c
    y1, y2, y3 = y0 + t, y0 + t + c, y0 + 2 * t + c

    # Hollow corner shadow ribbons (outer radius t, inner cutout radius r)
    # Plus transparent (0.001) rect covering the full t x t cell so QtSvg bbox is exact (t x t)
    tl_ring = (
        f"M {x1},{y0} C {x1-kt},{y0} {x0},{y1-kt} {x0},{y1} "
        f"L {x0+s},{y1} C {x0+s},{y1-kr} {x1-kr},{y0+s} {x1},{y0+s} Z"
    )
    tr_ring = (
        f"M {x2},{y0} C {x2+kt},{y0} {x3},{y1-kt} {x3},{y1} "
        f"L {x3-s},{y1} C {x3-s},{y1-kr} {x2+kr},{y0+s} {x2},{y0+s} Z"
    )
    bl_ring = (
        f"M {x0},{y2} C {x0},{y2+kt} {x1-kt},{y3} {x1},{y3} "
        f"L {x1},{y3-s} C {x1-kr},{y3-s} {x0+s},{y2+kr} {x0+s},{y2} Z"
    )
    br_ring = (
        f"M {x3},{y2} C {x3},{y2+kt} {x2+kt},{y3} {x2},{y3} "
        f"L {x2},{y3-s} C {x2+kr},{y3-s} {x3-s},{y2+kr} {x3-s},{y2} Z"
    )

    body = f'''  <g id="shadow-topleft">
    <rect x="{x0}" y="{y0}" width="{t}" height="{t}" fill="#000000" fill-opacity="0.001"/>
    <path d="{tl_ring}" fill="url(#sh_tl_{uid})"/>
  </g>
  <g id="shadow-top">
    <rect x="{x1}" y="{y0}" width="{c}" height="{s}" fill="url(#sh_t_{uid})"/>
    <rect x="{x1}" y="{y0+s}" width="{c}" height="{r}" fill="#000000" fill-opacity="0.001"/>
  </g>
  <g id="shadow-topright">
    <rect x="{x2}" y="{y0}" width="{t}" height="{t}" fill="#000000" fill-opacity="0.001"/>
    <path d="{tr_ring}" fill="url(#sh_tr_{uid})"/>
  </g>
  <g id="shadow-left">
    <rect x="{x0}" y="{y1}" width="{s}" height="{c}" fill="url(#sh_l_{uid})"/>
    <rect x="{x0+s}" y="{y1}" width="{r}" height="{c}" fill="#000000" fill-opacity="0.001"/>
  </g>
  <rect id="shadow-center" x="{x1}" y="{y1}" width="{c}" height="{c}" fill="#000000" fill-opacity="0.001"/>
  <g id="shadow-right">
    <rect x="{x2}" y="{y1}" width="{r}" height="{c}" fill="#000000" fill-opacity="0.001"/>
    <rect x="{x2+r}" y="{y1}" width="{s}" height="{c}" fill="url(#sh_r_{uid})"/>
  </g>
  <g id="shadow-bottomleft">
    <rect x="{x0}" y="{y2}" width="{t}" height="{t}" fill="#000000" fill-opacity="0.001"/>
    <path d="{bl_ring}" fill="url(#sh_bl_{uid})"/>
  </g>
  <g id="shadow-bottom">
    <rect x="{x1}" y="{y2}" width="{c}" height="{r}" fill="#000000" fill-opacity="0.001"/>
    <rect x="{x1}" y="{y2+r}" width="{c}" height="{s}" fill="url(#sh_b_{uid})"/>
  </g>
  <g id="shadow-bottomright">
    <rect x="{x2}" y="{y2}" width="{t}" height="{t}" fill="#000000" fill-opacity="0.001"/>
    <path d="{br_ring}" fill="url(#sh_br_{uid})"/>
  </g>
  <rect id="shadow-hint-top-margin" x="{x1+10}" y="{y0}" width="2" height="{s}" fill="#ff00ff" fill-opacity="0.001"/>
  <rect id="shadow-hint-bottom-margin" x="{x1+10}" y="{y2+r}" width="2" height="{s}" fill="#ff00ff" fill-opacity="0.001"/>
  <rect id="shadow-hint-left-margin" x="{x0}" y="{y1+10}" width="{s}" height="2" fill="#ff00ff" fill-opacity="0.001"/>
  <rect id="shadow-hint-right-margin" x="{x2+r}" y="{y1+10}" width="{s}" height="2" fill="#ff00ff" fill-opacity="0.001"/>
  <rect id="shadow-hint-top-inset" x="{x1+16}" y="{y0}" width="2" height="{s}" fill="#00ff00" fill-opacity="0.001"/>
  <rect id="shadow-hint-bottom-inset" x="{x1+16}" y="{y2+r}" width="2" height="{s}" fill="#00ff00" fill-opacity="0.001"/>
  <rect id="shadow-hint-left-inset" x="{x0}" y="{y1+16}" width="{s}" height="2" fill="#00ff00" fill-opacity="0.001"/>
  <rect id="shadow-hint-right-inset" x="{x2+r}" y="{y1+16}" width="{s}" height="2" fill="#00ff00" fill-opacity="0.001"/>'''
    return defs, body


def make_surface_svg(
    p: dict,
    bg: str,
    alpha: str,
    border: str,
    border_alpha: str,
    radius: int,
    margin: int,
    shadow_size: int,
    include_thick: bool = False,
    uid: str = "dlg",
) -> str:
    c = 32
    main_block = nine_patch_rounded("", 10, 10, radius, c, bg, alpha, border, border_alpha, 1.0)
    mask_x = 10 + 2 * radius + c + 24
    mask_block = nine_patch_rounded("mask", mask_x, 10, radius, c, "#000000", "1.0")
    sh_x = mask_x + 2 * radius + c + 24
    sh_defs, sh_block = shadow_nine_patch(sh_x, 10, shadow_size, radius, c, p["shadow_color"], p["shadow_strength"], uid)

    hints = f'''  <rect id="hint-stretch-borders" x="0" y="0" width="4" height="4" fill="#00ff00" fill-opacity="0.001"/>
  <rect id="hint-top-margin" x="{10+radius+10}" y="10" width="2" height="{margin}" fill="#ff00ff" fill-opacity="0.001"/>
  <rect id="hint-bottom-margin" x="{10+radius+10}" y="{10+2*radius+c-margin}" width="2" height="{margin}" fill="#ff00ff" fill-opacity="0.001"/>
  <rect id="hint-left-margin" x="10" y="{10+radius+10}" width="{margin}" height="2" fill="#ff00ff" fill-opacity="0.001"/>
  <rect id="hint-right-margin" x="{10+2*radius+c-margin}" y="{10+radius+10}" width="{margin}" height="2" fill="#ff00ff" fill-opacity="0.001"/>
  <rect id="hint-top-inset" x="{10+radius+16}" y="10" width="2" height="0.0001" fill="#00ff00" fill-opacity="0.001"/>
  <rect id="hint-bottom-inset" x="{10+radius+16}" y="{10+2*radius+c}" width="2" height="0.0001" fill="#00ff00" fill-opacity="0.001"/>
  <rect id="hint-left-inset" x="10" y="{10+radius+16}" width="0.0001" height="2" fill="#00ff00" fill-opacity="0.001"/>
  <rect id="hint-right-inset" x="{10+2*radius+c}" y="{10+radius+16}" width="0.0001" height="2" fill="#00ff00" fill-opacity="0.001"/>'''

    thick = ""
    if include_thick:
        tm = margin + 4
        ty = 10 + 2 * (shadow_size + radius) + c + 12
        thick = f'''
  <rect id="thick-center" x="10" y="{ty}" width="8" height="8" fill="{bg}" fill-opacity="{alpha}"/>
  <rect id="thick-hint-top-margin" x="24" y="{ty}" width="2" height="{tm}" fill="#00ffff" fill-opacity="0.001"/>
  <rect id="thick-hint-bottom-margin" x="30" y="{ty}" width="2" height="{tm}" fill="#00ffff" fill-opacity="0.001"/>
  <rect id="thick-hint-left-margin" x="36" y="{ty}" width="{tm}" height="2" fill="#00ffff" fill-opacity="0.001"/>
  <rect id="thick-hint-right-margin" x="36" y="{ty+8}" width="{tm}" height="2" fill="#00ffff" fill-opacity="0.001"/>'''

    total_w = sh_x + 2 * (shadow_size + radius) + c + 16
    total_h = 10 + 2 * (shadow_size + radius) + c + (38 if include_thick else 16)
    return svg_wrap(total_w, total_h, "\n".join([main_block, mask_block, sh_block, hints, thick]), sh_defs, p)


def make_tabbar_svg(p: dict) -> str:
    """GRID OS subtle rounded pill active indicator for panel applets (Clock, Launcher, Tray) and tabs.
    Replaces Breeze's harsh full-width blue top bar with a sleek Material You tonal pill + subtle rounded indicator.
    """
    r = 8
    c = 28
    step = 2 * r + c + 16
    parts = ['  <rect id="hint-stretch-borders" x="0" y="0" width="4" height="4" fill="#00ff00" fill-opacity="0.001"/>']

    def emit_tab(prefix: str, x0: int, y0: int, edge: str) -> str:
        base = nine_patch_rounded(prefix, x0, y0, r, c, p["accent"], "0.14")
        # Add subtle crisp rounded 2px GRID OS indicator inside the active edge
        if edge == "south":
            old = f'  <rect id="{prefix}-bottom" x="{x0+r}" y="{y0+r+c}" width="{c}" height="{r}" fill="{p["accent"]}" fill-opacity="0.14"/>'
            rep = (
                f'  <g id="{prefix}-bottom">\n'
                f'    <rect x="{x0+r}" y="{y0+r+c}" width="{c}" height="{r}" fill="{p["accent"]}" fill-opacity="0.14"/>\n'
                f'    <rect x="{x0+r+6}" y="{y0+2*r+c-3}" width="{c-12}" height="2.5" rx="1.25" fill="{p["accent"]}"/>\n'
                f'  </g>'
            )
            base = base.replace(old, rep)
        elif edge == "north":
            old = f'  <rect id="{prefix}-top" x="{x0+r}" y="{y0}" width="{c}" height="{r}" fill="{p["accent"]}" fill-opacity="0.14"/>'
            rep = (
                f'  <g id="{prefix}-top">\n'
                f'    <rect x="{x0+r}" y="{y0}" width="{c}" height="{r}" fill="{p["accent"]}" fill-opacity="0.14"/>\n'
                f'    <rect x="{x0+r+6}" y="{y0+0.5}" width="{c-12}" height="2.5" rx="1.25" fill="{p["accent"]}"/>\n'
                f'  </g>'
            )
            base = base.replace(old, rep)
        elif edge == "west":
            old = f'  <rect id="{prefix}-left" x="{x0}" y="{y0+r}" width="{r}" height="{c}" fill="{p["accent"]}" fill-opacity="0.14"/>'
            rep = (
                f'  <g id="{prefix}-left">\n'
                f'    <rect x="{x0}" y="{y0+r}" width="{r}" height="{c}" fill="{p["accent"]}" fill-opacity="0.14"/>\n'
                f'    <rect x="{x0+0.5}" y="{y0+r+6}" width="2.5" height="{c-12}" rx="1.25" fill="{p["accent"]}"/>\n'
                f'  </g>'
            )
            base = base.replace(old, rep)
        elif edge == "east":
            old = f'  <rect id="{prefix}-right" x="{x0+r+c}" y="{y0+r}" width="{r}" height="{c}" fill="{p["accent"]}" fill-opacity="0.14"/>'
            rep = (
                f'  <g id="{prefix}-right">\n'
                f'    <rect x="{x0+r+c}" y="{y0+r}" width="{r}" height="{c}" fill="{p["accent"]}" fill-opacity="0.14"/>\n'
                f'    <rect x="{x0+2*r+c-3}" y="{y0+r+6}" width="2.5" height="{c-12}" rx="1.25" fill="{p["accent"]}"/>\n'
                f'  </g>'
            )
            base = base.replace(old, rep)

        margins = (
            f'  <rect id="{prefix}-hint-top-margin" x="{x0+r+10}" y="{y0}" width="2" height="5" fill="#ff00ff" fill-opacity="0.001"/>\n'
            f'  <rect id="{prefix}-hint-bottom-margin" x="{x0+r+10}" y="{y0+2*r+c-5}" width="2" height="5" fill="#ff00ff" fill-opacity="0.001"/>\n'
            f'  <rect id="{prefix}-hint-left-margin" x="{x0}" y="{y0+r+10}" width="8" height="2" fill="#ff00ff" fill-opacity="0.001"/>\n'
            f'  <rect id="{prefix}-hint-right-margin" x="{x0+2*r+c-8}" y="{y0+r+10}" width="8" height="2" fill="#ff00ff" fill-opacity="0.001"/>'
        )
        return base + "\n" + margins

    for idx, (pref, edge) in enumerate([
        ("south-active-tab", "south"),
        ("north-active-tab", "north"),
        ("west-active-tab", "west"),
        ("east-active-tab", "east"),
    ]):
        parts.append(emit_tab(pref, 10 + idx * step, 10, edge))

    return svg_wrap(10 + 4 * step + 10, 2 * r + c + 24, "\n".join(parts), "", p)


def make_tasks_svg(p: dict) -> str:
    """Signature GRID OS Shelf task indicator SVG (stretched smoothly, never tiled!).
    - Focused app: crisp centered 12x2.5px Grid Blue pill at bottom edge
    - Open background app: compact centered 5x2.5px muted dot-pill
    - Minimized app: tiny 3.5px dot
    """
    parts = ['  <rect id="hint-stretch-borders" x="0" y="0" width="4" height="4" fill="#00ff00" fill-opacity="0.001"/>']
    r = 8
    c = 24

    def emit_task_state(prefix: str, x0: int, y0: int, edge: str, bg: str, bg_op: str, bar_color: str | None, bar_w: int, bar_op: str = "1.0") -> str:
        joined = nine_patch_rounded(prefix, x0, y0, r, c, bg, bg_op)
        if bar_color and bar_w > 0:
            if edge == "south":
                bx = x0 + r + (c - bar_w) / 2.0
                by = y0 + 2 * r + c - 3.5
                old = f'  <rect id="{prefix}-bottom" x="{x0+r}" y="{y0+r+c}" width="{c}" height="{r}" fill="{bg}" fill-opacity="{bg_op}"/>'
                pill = (
                    f'  <g id="{prefix}-bottom">\n'
                    f'    <rect x="{x0+r}" y="{y0+r+c}" width="{c}" height="{r}" fill="{bg}" fill-opacity="{bg_op}"/>\n'
                    f'    <rect x="{bx}" y="{by}" width="{bar_w}" height="2.5" rx="1.25" ry="1.25" fill="{bar_color}" fill-opacity="{bar_op}"/>\n'
                    f'  </g>'
                )
                return joined.replace(old, pill)
            elif edge == "north":
                bx = x0 + r + (c - bar_w) / 2.0
                by = y0 + 1.0
                old = f'  <rect id="{prefix}-top" x="{x0+r}" y="{y0}" width="{c}" height="{r}" fill="{bg}" fill-opacity="{bg_op}"/>'
                pill = (
                    f'  <g id="{prefix}-top">\n'
                    f'    <rect x="{x0+r}" y="{y0}" width="{c}" height="{r}" fill="{bg}" fill-opacity="{bg_op}"/>\n'
                    f'    <rect x="{bx}" y="{by}" width="{bar_w}" height="2.5" rx="1.25" ry="1.25" fill="{bar_color}" fill-opacity="{bar_op}"/>\n'
                    f'  </g>'
                )
                return joined.replace(old, pill)
            elif edge == "west":
                bx = x0 + 1.0
                by = y0 + r + (c - bar_w) / 2.0
                old = f'  <rect id="{prefix}-left" x="{x0}" y="{y0+r}" width="{r}" height="{c}" fill="{bg}" fill-opacity="{bg_op}"/>'
                pill = (
                    f'  <g id="{prefix}-left">\n'
                    f'    <rect x="{x0}" y="{y0+r}" width="{r}" height="{c}" fill="{bg}" fill-opacity="{bg_op}"/>\n'
                    f'    <rect x="{bx}" y="{by}" width="2.5" height="{bar_w}" rx="1.25" ry="1.25" fill="{bar_color}" fill-opacity="{bar_op}"/>\n'
                    f'  </g>'
                )
                return joined.replace(old, pill)
            elif edge == "east":
                bx = x0 + 2 * r + c - 3.5
                by = y0 + r + (c - bar_w) / 2.0
                old = f'  <rect id="{prefix}-right" x="{x0+r+c}" y="{y0+r}" width="{r}" height="{c}" fill="{bg}" fill-opacity="{bg_op}"/>'
                pill = (
                    f'  <g id="{prefix}-right">\n'
                    f'    <rect x="{x0+r+c}" y="{y0+r}" width="{r}" height="{c}" fill="{bg}" fill-opacity="{bg_op}"/>\n'
                    f'    <rect x="{bx}" y="{by}" width="2.5" height="{bar_w}" rx="1.25" ry="1.25" fill="{bar_color}" fill-opacity="{bar_op}"/>\n'
                    f'  </g>'
                )
                return joined.replace(old, pill)
        return joined

    states = [
        ("normal", p["task_hover"], "0.0", p["task_dot_inactive"], 5, "0.60"),
        ("hover", p["task_hover"], p["task_hover_alpha"], p["task_dot_inactive"], 7, "0.80"),
        ("focus", p["task_focus_bg"], p["task_focus_bg_alpha"], p["accent"], 12, "1.0"),
        ("minimized", p["task_hover"], "0.0", p["task_dot_inactive"], 3, "0.45"),
        ("attention", p["task_attention"], "0.18", p["task_attention"], 12, "1.0"),
        ("progress", p["accent"], "0.22", p["accent"], 16, "0.95"),
    ]

    orientations = [("", "south"), ("south-", "south"), ("north-", "north"), ("west-", "west"), ("east-", "east")]
    step_x = 2 * r + c + 12
    step_y = 2 * r + c + 12
    for row_i, (oprefix, edge) in enumerate(orientations):
        for col_i, (st, bg, bg_op, bar_c, bar_w, bar_op) in enumerate(states):
            x0 = 10 + col_i * step_x
            y0 = 10 + row_i * step_y
            parts.append(emit_task_state(f"{oprefix}{st}", x0, y0, edge, bg, bg_op, bar_c, bar_w, bar_op))

    parts.append('  <rect id="normal-hint-top-margin" x="28" y="10" width="2" height="4" fill="#ff00ff" fill-opacity="0.001"/>')
    parts.append('  <rect id="normal-hint-bottom-margin" x="28" y="46" width="2" height="5" fill="#ff00ff" fill-opacity="0.001"/>')
    parts.append('  <rect id="normal-hint-left-margin" x="10" y="28" width="5" height="2" fill="#ff00ff" fill-opacity="0.001"/>')
    parts.append('  <rect id="normal-hint-right-margin" x="45" y="28" width="5" height="2" fill="#ff00ff" fill-opacity="0.001"/>')

    gx = 10
    gy = 10 + len(orientations) * step_y + 8
    for i, d in enumerate(["top", "bottom", "left", "right"]):
        parts.append(f'  <circle id="group-expander-{d}" cx="{gx + i*16 + 4}" cy="{gy + 4}" r="2.2" fill="{p["accent"]}"/>')

    return svg_wrap(10 + len(states) * step_x + 10, gy + 24, "\n".join(parts), "", p)


def make_button_svg(p: dict) -> str:
    r = 10
    c = 20
    step = 2 * r + c + 14
    items = [
        ("normal", p["btn_bg"], "1.0", p["btn_border"], "0.85"),
        ("hover", p["btn_hover_bg"], "1.0", p["accent"], "0.65"),
        ("pressed", p["btn_pressed_bg"], "1.0", p["accent"], "0.95"),
        ("focus", p["btn_bg"], "1.0", p["accent"], "1.0"),
        ("toolbutton-hover", p["task_hover"], p["task_hover_alpha"], None, "0.0"),
        ("toolbutton-pressed", p["task_focus_bg"], "0.22", None, "0.0"),
        ("toolbutton-focus", p["task_focus_bg"], "0.14", p["accent"], "0.65"),
    ]
    parts = ['  <rect id="hint-tile-center" x="0" y="0" width="4" height="4" fill="#ff6600" fill-opacity="0.001"/>']
    for idx, (pref, bg, bg_op, st, st_op) in enumerate(items):
        x0 = 10 + idx * step
        y0 = 10
        parts.append(nine_patch_rounded(pref, x0, y0, r, c, bg, bg_op, st, st_op, 1.0))
        parts.append(f'  <rect id="{pref}-hint-top-margin" x="{x0+r+c//2}" y="{y0}" width="2" height="6" fill="#ff00ff" fill-opacity="0.001"/>')
        parts.append(f'  <rect id="{pref}-hint-bottom-margin" x="{x0+r+c//2}" y="{y0+2*r+c-6}" width="2" height="6" fill="#ff00ff" fill-opacity="0.001"/>')
        parts.append(f'  <rect id="{pref}-hint-left-margin" x="{x0}" y="{y0+r+c//2}" width="10" height="2" fill="#ff00ff" fill-opacity="0.001"/>')
        parts.append(f'  <rect id="{pref}-hint-right-margin" x="{x0+2*r+c-10}" y="{y0+r+c//2}" width="10" height="2" fill="#ff00ff" fill-opacity="0.001"/>')
    return svg_wrap(10 + len(items) * step + 10, 2 * r + c + 24, "\n".join(parts), "", p)


def make_lineedit_svg(p: dict) -> str:
    r = 12
    c = 20
    step = 2 * r + c + 14
    items = [
        ("base", p["input_bg"], "1.0", p["input_border"], "0.9", 1.0),
        ("hover", p["input_bg"], "1.0", p["accent"], "0.6", 1.0),
        ("focus", p["input_bg"], "1.0", p["accent"], "1.0", 2.0),
        ("focusframe", p["accent"], "0.0", p["accent"], "0.85", 2.0),
    ]
    parts = [
        '  <rect id="hint-tile-center" x="0" y="0" width="4" height="4" fill="#ff6600" fill-opacity="0.001"/>',
        '  <rect id="hint-focus-over-base" x="6" y="0" width="2" height="2" fill="#00ff00" fill-opacity="0.001"/>',
    ]
    for idx, (pref, bg, bg_op, st, st_op, sw) in enumerate(items):
        x0 = 10 + idx * step
        y0 = 10
        parts.append(nine_patch_rounded(pref, x0, y0, r, c, bg, bg_op, st, st_op, sw))
        parts.append(f'  <rect id="{pref}-hint-top-margin" x="{x0+r+c//2}" y="{y0}" width="2" height="6" fill="#ff00ff" fill-opacity="0.001"/>')
        parts.append(f'  <rect id="{pref}-hint-bottom-margin" x="{x0+r+c//2}" y="{y0+2*r+c-6}" width="2" height="6" fill="#ff00ff" fill-opacity="0.001"/>')
        parts.append(f'  <rect id="{pref}-hint-left-margin" x="{x0}" y="{y0+r+c//2}" width="12" height="2" fill="#ff00ff" fill-opacity="0.001"/>')
        parts.append(f'  <rect id="{pref}-hint-right-margin" x="{x0+2*r+c-12}" y="{y0+r+c//2}" width="12" height="2" fill="#ff00ff" fill-opacity="0.001"/>')
    return svg_wrap(10 + len(items) * step + 10, 2 * r + c + 24, "\n".join(parts), "", p)


def make_switch_svg(p: dict) -> str:
    body = f'''  <rect id="hint-stretch-borders" x="0" y="0" width="2" height="2" fill="#00ff00" fill-opacity="0.001"/>
  <rect id="hint-bar-size" x="6" y="0" width="20" height="20" fill="#ff00ff" fill-opacity="0.001"/>

  <path id="inactive-left" d="M 20,10 A 10,10 0 0,0 20,30 L 20,10 Z" fill="{p['track_off']}"/>
  <rect id="inactive-center" x="20" y="10" width="16" height="20" fill="{p['track_off']}"/>
  <path id="inactive-right" d="M 36,10 A 10,10 0 0,1 36,30 L 36,10 Z" fill="{p['track_off']}"/>

  <path id="active-left" d="M 20,40 A 10,10 0 0,0 20,60 L 20,40 Z" fill="{p['accent']}"/>
  <rect id="active-center" x="20" y="40" width="16" height="20" fill="{p['accent']}"/>
  <path id="active-right" d="M 36,40 A 10,10 0 0,1 36,60 L 36,40 Z" fill="{p['accent']}"/>

  <g id="handle">
    <rect x="70" y="10" width="20" height="20" fill="#000000" fill-opacity="0.001"/>
    <circle cx="80" cy="20" r="7.5" fill="{p['thumb_on']}"/>
  </g>
  <g id="handle-hover">
    <rect x="96" y="10" width="20" height="20" fill="#000000" fill-opacity="0.001"/>
    <circle cx="106" cy="20" r="9.5" fill="{p['accent']}" fill-opacity="0.18"/>
    <circle cx="106" cy="20" r="7.5" fill="{p['thumb_on']}"/>
  </g>
  <g id="handle-pressed">
    <rect x="122" y="10" width="20" height="20" fill="#000000" fill-opacity="0.001"/>
    <circle cx="132" cy="20" r="9.8" fill="{p['accent']}" fill-opacity="0.28"/>
    <circle cx="132" cy="20" r="8.0" fill="{p['thumb_on']}"/>
  </g>
  <g id="handle-focus">
    <rect x="148" y="10" width="20" height="20" fill="#000000" fill-opacity="0.001"/>
    <circle cx="158" cy="20" r="9.2" fill="{p['accent']}" fill-opacity="0.32"/>
    <circle cx="158" cy="20" r="7.5" fill="{p['thumb_on']}"/>
  </g>
  <g id="handle-shadow">
    <rect x="70" y="40" width="20" height="20" fill="#000000" fill-opacity="0.001"/>
    <circle cx="80" cy="51" r="8" fill="{p['shadow_color']}" fill-opacity="0.18"/>
  </g>'''
    return svg_wrap(180, 72, body, "", p)


def make_slider_svg(p: dict) -> str:
    parts = [
        '  <rect id="hint-tile-center" x="0" y="0" width="4" height="4" fill="#ff6600" fill-opacity="0.001"/>',
        '  <rect id="hint-handle-size" x="6" y="0" width="18" height="18" fill="#ff00ff" fill-opacity="0.001"/>',
        nine_patch_rounded("groove", 10, 14, 3, 20, p["track_off"], "0.9"),
        nine_patch_rounded("groove-highlight", 10, 48, 3, 20, p["accent"], "1.0"),
    ]
    for orient, oy in [("horizontal", 12), ("vertical", 46)]:
        parts.append(f'''  <g id="{orient}-slider-handle">
    <rect x="60" y="{oy}" width="18" height="18" fill="#000000" fill-opacity="0.001"/>
    <circle cx="69" cy="{oy+9}" r="7.5" fill="{p['accent']}"/>
    <circle cx="69" cy="{oy+9}" r="3.0" fill="{p['thumb_on']}"/>
  </g>
  <g id="{orient}-slider-hover">
    <rect x="84" y="{oy}" width="18" height="18" fill="#000000" fill-opacity="0.001"/>
    <circle cx="93" cy="{oy+9}" r="9.0" fill="{p['accent']}" fill-opacity="0.22"/>
    <circle cx="93" cy="{oy+9}" r="7.5" fill="{p['accent']}"/>
    <circle cx="93" cy="{oy+9}" r="3.0" fill="{p['thumb_on']}"/>
  </g>
  <g id="{orient}-slider-focus">
    <rect x="108" y="{oy}" width="18" height="18" fill="#000000" fill-opacity="0.001"/>
    <circle cx="117" cy="{oy+9}" r="8.8" fill="{p['accent']}" fill-opacity="0.32"/>
    <circle cx="117" cy="{oy+9}" r="7.0" fill="{p['accent']}"/>
  </g>
  <g id="{orient}-slider-shadow">
    <rect x="132" y="{oy}" width="18" height="18" fill="#000000" fill-opacity="0.001"/>
    <circle cx="141" cy="{oy+10}" r="7.5" fill="{p['shadow_color']}" fill-opacity="0.22"/>
  </g>''')
    return svg_wrap(162, 76, "\n".join(parts), "", p)


def make_bar_meter_svg(p: dict) -> str:
    parts = [
        '  <rect id="hint-tile-center" x="0" y="0" width="4" height="4" fill="#ff6600" fill-opacity="0.001"/>',
        '  <rect id="hint-bar-size" x="6" y="0" width="6" height="6" fill="#ff00ff" fill-opacity="0.001"/>',
        nine_patch_rounded("bar-inactive", 10, 12, 3, 24, p["track_off"], "0.85"),
        nine_patch_rounded("bar-active", 10, 48, 3, 24, p["accent"], "1.0"),
    ]
    return svg_wrap(60, 88, "\n".join(parts), "", p)


def make_plasmoidheading_svg(p: dict) -> str:
    r = 6
    c = 24
    hb = nine_patch_rounded("header", 10, 10, r, c, p["header_bg"], p["header_alpha"])
    fb = nine_patch_rounded("footer", 70, 10, r, c, p["header_bg"], p["header_alpha"])
    hb = hb.replace(
        f'  <rect id="header-bottom" x="{10+r}" y="{10+r+c}" width="{c}" height="{r}" fill="{p["header_bg"]}" fill-opacity="{p["header_alpha"]}"/>',
        f'  <g id="header-bottom">\n'
        f'    <rect x="{10+r}" y="{10+r+c}" width="{c}" height="{r}" fill="{p["header_bg"]}" fill-opacity="{p["header_alpha"]}"/>\n'
        f'    <rect x="{10+r}" y="{10+2*r+c-1}" width="{c}" height="1" fill="{p["header_line"]}" fill-opacity="0.7"/>\n'
        f'  </g>',
    )
    fb = fb.replace(
        f'  <rect id="footer-top" x="{70+r}" y="10" width="{c}" height="{r}" fill="{p["header_bg"]}" fill-opacity="{p["header_alpha"]}"/>',
        f'  <g id="footer-top">\n'
        f'    <rect x="{70+r}" y="10" width="{c}" height="{r}" fill="{p["header_bg"]}" fill-opacity="{p["header_alpha"]}"/>\n'
        f'    <rect x="{70+r}" y="10" width="{c}" height="1" fill="{p["header_line"]}" fill-opacity="0.7"/>\n'
        f'  </g>',
    )
    hints = '''  <rect id="hint-stretch-borders" x="0" y="0" width="4" height="4" fill="#00ff00" fill-opacity="0.001"/>
  <rect id="hint-top-margin" x="28" y="10" width="2" height="6" fill="#ff00ff" fill-opacity="0.001"/>
  <rect id="hint-bottom-margin" x="28" y="40" width="2" height="6" fill="#ff00ff" fill-opacity="0.001"/>
  <rect id="hint-left-margin" x="10" y="28" width="8" height="2" fill="#ff00ff" fill-opacity="0.001"/>
  <rect id="hint-right-margin" x="38" y="28" width="8" height="2" fill="#ff00ff" fill-opacity="0.001"/>'''
    return svg_wrap(120, 60, "\n".join([hb, fb, hints]), "", p)


def make_viewitem_svg(p: dict) -> str:
    r = 8
    c = 20
    step = 2 * r + c + 12
    items = [
        ("normal", p["view_hover"], "0.0"),
        ("hover", p["view_hover"], p["view_hover_alpha"]),
        ("selected", p["view_selected"], p["view_selected_alpha"]),
        ("selected+hover", p["view_selected"], "0.95"),
    ]
    parts = ['  <rect id="hint-tile-center" x="0" y="0" width="4" height="4" fill="#ff6600" fill-opacity="0.001"/>']
    for idx, (pref, bg, bg_op) in enumerate(items):
        x0 = 10 + idx * step
        parts.append(nine_patch_rounded(pref, x0, 10, r, c, bg, bg_op))
        parts.append(f'  <rect id="{pref}-hint-top-margin" x="{x0+r+c//2}" y="10" width="2" height="5" fill="#ff00ff" fill-opacity="0.001"/>')
        parts.append(f'  <rect id="{pref}-hint-bottom-margin" x="{x0+r+c//2}" y="{10+2*r+c-5}" width="2" height="5" fill="#ff00ff" fill-opacity="0.001"/>')
        parts.append(f'  <rect id="{pref}-hint-left-margin" x="{x0}" y="{10+r+c//2}" width="8" height="2" fill="#ff00ff" fill-opacity="0.001"/>')
        parts.append(f'  <rect id="{pref}-hint-right-margin" x="{x0+2*r+c-8}" y="{10+r+c//2}" width="8" height="2" fill="#ff00ff" fill-opacity="0.001"/>')
    return svg_wrap(10 + len(items) * step + 10, 2 * r + c + 24, "\n".join(parts), "", p)


def make_frame_svg(p: dict) -> str:
    r = 10
    c = 20
    step = 2 * r + c + 12
    items = [
        ("plain", p["dialog_bg"], "0.5", p["dialog_border"], "0.6"),
        ("raised", p["btn_bg"], "0.85", p["dialog_border"], "0.7"),
        ("sunken", p["input_bg"], "0.85", p["dialog_border"], "0.8"),
    ]
    parts = ['  <rect id="hint-tile-center" x="0" y="0" width="4" height="4" fill="#ff6600" fill-opacity="0.001"/>']
    for idx, (pref, bg, bg_op, st, st_op) in enumerate(items):
        x0 = 10 + idx * step
        parts.append(nine_patch_rounded(pref, x0, 10, r, c, bg, bg_op, st, st_op, 1.0))
        parts.append(f'  <rect id="{pref}-hint-top-margin" x="{x0+r+c//2}" y="10" width="2" height="6" fill="#ff00ff" fill-opacity="0.001"/>')
        parts.append(f'  <rect id="{pref}-hint-bottom-margin" x="{x0+r+c//2}" y="{10+2*r+c-6}" width="2" height="6" fill="#ff00ff" fill-opacity="0.001"/>')
        parts.append(f'  <rect id="{pref}-hint-left-margin" x="{x0}" y="{10+r+c//2}" width="6" height="2" fill="#ff00ff" fill-opacity="0.001"/>')
        parts.append(f'  <rect id="{pref}-hint-right-margin" x="{x0+2*r+c-6}" y="{10+r+c//2}" width="6" height="2" fill="#ff00ff" fill-opacity="0.001"/>')
    return svg_wrap(10 + len(items) * step + 10, 2 * r + c + 24, "\n".join(parts), "", p)


def build_theme(theme_id: str, cfg: dict) -> None:
    tdir = os.path.join(DESKTOPTHEME_DIR, theme_id)
    os.makedirs(tdir, exist_ok=True)

    meta = {
        "KPlugin": {
            "Authors": [{"Name": "GRID OS KDE 6 Theme", "Email": "theme@gridos-kde6.local"}],
            "Description": cfg["description"],
            "EnabledByDefault": True,
            "Id": theme_id,
            "License": "GPL-3.0-or-later",
            "Name": cfg["name"],
            "Version": "1.1.0",
            "Website": "https://kde.org",
        },
        "X-Plasma-API": "5.0",
        "X-Plasma-FallbackTheme": "default",
    }
    with open(os.path.join(tdir, "metadata.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=4)

    plasmarc = f"""[Settings]
FallbackTheme=default

[Wallpaper]
defaultWallpaperTheme={cfg['wallpaper']}
defaultFileSuffix=.png
defaultWidth=3840
defaultHeight=2160

[AdaptiveTransparency]
enabled=true

[ContrastEffect]
enabled=true
contrast=0.18
intensity=0.95
saturation=1.45
"""
    with open(os.path.join(tdir, "plasmarc"), "w", encoding="utf-8") as f:
        f.write(plasmarc)

    shutil.copyfile(cfg["colors_src"], os.path.join(tdir, "colors"))

    # Core Plasma 6 FrameSvg surfaces (exact Breeze/Nordic fill-only geometry + curved shadows)
    write_svgz(
        os.path.join(tdir, "widgets", "panel-background.svgz"),
        make_surface_svg(cfg, cfg["panel_bg"], cfg["panel_alpha"], cfg["panel_border"], cfg["panel_border_alpha"], radius=14, margin=4, shadow_size=10, include_thick=True, uid="pan"),
    )
    write_svgz(
        os.path.join(tdir, "dialogs", "background.svgz"),
        make_surface_svg(cfg, cfg["dialog_bg"], cfg["dialog_alpha"], cfg["dialog_border"], cfg["dialog_border_alpha"], radius=14, margin=8, shadow_size=12, uid="dlg"),
    )
    write_svgz(
        os.path.join(tdir, "widgets", "background.svgz"),
        make_surface_svg(cfg, cfg["dialog_bg"], cfg["dialog_alpha"], cfg["dialog_border"], cfg["dialog_border_alpha"], radius=14, margin=8, shadow_size=10, uid="wbg"),
    )
    write_svgz(
        os.path.join(tdir, "widgets", "tooltip.svgz"),
        make_surface_svg(cfg, cfg["tooltip_bg"], cfg["tooltip_alpha"], cfg["tooltip_border"], "0.65", radius=10, margin=6, shadow_size=10, uid="tip"),
    )
    write_svgz(
        os.path.join(tdir, "widgets", "translucentbackground.svgz"),
        make_surface_svg(cfg, cfg["dialog_bg"], "0.82", cfg["dialog_border"], "0.45", radius=14, margin=8, shadow_size=10, uid="trn"),
    )

    # Opaque & solid fallbacks
    write_svgz(
        os.path.join(tdir, "opaque", "widgets", "panel-background.svgz"),
        make_surface_svg(cfg, cfg["panel_opaque"], "1.0", cfg["dialog_border"], "0.85", radius=14, margin=4, shadow_size=10, include_thick=True, uid="opan"),
    )
    write_svgz(
        os.path.join(tdir, "opaque", "dialogs", "background.svgz"),
        make_surface_svg(cfg, cfg["dialog_opaque"], "1.0", cfg["dialog_border"], "0.9", radius=14, margin=8, shadow_size=12, uid="odlg"),
    )
    write_svgz(
        os.path.join(tdir, "opaque", "widgets", "tooltip.svgz"),
        make_surface_svg(cfg, cfg["tooltip_bg"], "1.0", cfg["tooltip_border"], "0.85", radius=10, margin=6, shadow_size=10, uid="otip"),
    )
    write_svgz(
        os.path.join(tdir, "solid", "dialogs", "background.svgz"),
        make_surface_svg(cfg, cfg["dialog_opaque"], "1.0", cfg["dialog_border"], "0.9", radius=14, margin=8, shadow_size=10, uid="sdlg"),
    )
    write_svgz(
        os.path.join(tdir, "solid", "widgets", "background.svgz"),
        make_surface_svg(cfg, cfg["dialog_opaque"], "1.0", cfg["dialog_border"], "0.9", radius=14, margin=8, shadow_size=10, uid="swbg"),
    )
    write_svgz(
        os.path.join(tdir, "solid", "widgets", "tooltip.svgz"),
        make_surface_svg(cfg, cfg["tooltip_bg"], "1.0", cfg["tooltip_border"], "0.85", radius=10, margin=6, shadow_size=10, uid="stip"),
    )

    # Interactive widgets + GRID OS tabbar highlight
    write_svgz(os.path.join(tdir, "widgets", "tabbar.svgz"), make_tabbar_svg(cfg))
    write_svgz(os.path.join(tdir, "widgets", "tasks.svgz"), make_tasks_svg(cfg))
    write_svgz(os.path.join(tdir, "widgets", "button.svgz"), make_button_svg(cfg))
    write_svgz(os.path.join(tdir, "widgets", "lineedit.svgz"), make_lineedit_svg(cfg))
    write_svgz(os.path.join(tdir, "widgets", "switch.svgz"), make_switch_svg(cfg))
    write_svgz(os.path.join(tdir, "widgets", "slider.svgz"), make_slider_svg(cfg))
    write_svgz(os.path.join(tdir, "widgets", "bar_meter_horizontal.svgz"), make_bar_meter_svg(cfg))
    write_svgz(os.path.join(tdir, "widgets", "bar_meter_vertical.svgz"), make_bar_meter_svg(cfg))
    write_svgz(os.path.join(tdir, "widgets", "plasmoidheading.svgz"), make_plasmoidheading_svg(cfg))
    write_svgz(os.path.join(tdir, "widgets", "viewitem.svgz"), make_viewitem_svg(cfg))
    write_svgz(os.path.join(tdir, "widgets", "frame.svgz"), make_frame_svg(cfg))

    print(f"Built Plasma 6 Desktop Theme (v1.1.0): {theme_id}")


def main() -> None:
    for tid, cfg in THEMES.items():
        build_theme(tid, cfg)


if __name__ == "__main__":
    main()
