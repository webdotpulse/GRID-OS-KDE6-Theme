#!/usr/bin/env python3
"""
Build the GRID OS Material You GRUB2 Bootloader Theme (grub/gridos-material/).
Renders razor-sharp native Cairo 9-slice / 3-slice Material 3 UI assets and
exact-matched autohinted .pf2 fonts for a seamless boot chain:
  GRUB2 (#202124) -> Plymouth (#202124) -> SDDM (#202124) -> KSplash (#202124) -> Plasma 6
"""

import math
import os
import shutil
import struct
import subprocess
import cairo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "grub", "gridos-material")
ICONS_DIR = os.path.join(OUT_DIR, "icons")


def run(cmd):
    subprocess.run(cmd, check=True)


def hex_rgba(hex_color, alpha=1.0):
    h = hex_color.lstrip("#")
    return (
        int(h[0:2], 16) / 255.0,
        int(h[2:4], 16) / 255.0,
        int(h[4:6], 16) / 255.0,
        alpha,
    )


def rounded_rect_path(ctx, x, y, w, h, r):
    r = max(0.0, min(r, w / 2.0, h / 2.0))
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def save_crop(src_surface, x, y, w, h, out_path):
    dst = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    ctx = cairo.Context(dst)
    ctx.set_source_surface(src_surface, -x, -y)
    ctx.paint()
    dst.write_to_png(out_path)


def make_elevated_card_9slice(prefix, radius, shadow, fill_hex, border_rgba, top_bevel_rgba=None):
    """Render an elevated Material 3 rounded card with soft multi-layer drop shadow into 9 slices."""
    inner = 24
    cs = shadow + radius
    w = 2 * cs + inner
    h = 2 * cs + inner

    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    ctx = cairo.Context(surf)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)

    # Soft multi-pass ambient + key drop shadow fading to 0 before outer edges
    card_x = float(shadow)
    card_y = float(shadow)
    card_w = float(w - 2 * shadow)
    card_h = float(h - 2 * shadow)

    # Layered smooth Gaussian-like shadow approximation
    steps = shadow - 2
    for i in range(steps, 0, -1):
        t = i / float(steps)  # 1 at outermost, near 0 at card edge
        # Cubic falloff for ultra-smooth zero-band elevation shadow
        alpha = 0.042 * ((1.0 - t) ** 2.15)
        spread = i * 0.92
        y_off = min(4.0, i * 0.22)
        rounded_rect_path(
            ctx,
            card_x - spread,
            card_y - spread + y_off,
            card_w + 2 * spread,
            card_h + 2 * spread,
            radius + spread * 0.72,
        )
        ctx.set_source_rgba(0.0, 0.0, 0.0, alpha)
        ctx.fill()

    # Main Material 3 card surface
    rounded_rect_path(ctx, card_x, card_y, card_w, card_h, radius)
    ctx.set_source_rgba(*hex_rgba(fill_hex, 1.0))
    ctx.fill()

    # Subtle top-edge inner sheen (adds subtle depth without looking glossy)
    if top_bevel_rgba is not None:
        ctx.save()
        rounded_rect_path(ctx, card_x + 1, card_y + 1, card_w - 2, card_h - 2, max(1.0, radius - 1))
        ctx.clip()
        pat = cairo.LinearGradient(0, card_y, 0, card_y + 24)
        pat.add_color_stop_rgba(0.0, *top_bevel_rgba)
        pat.add_color_stop_rgba(1.0, 1.0, 1.0, 1.0, 0.0)
        ctx.set_source(pat)
        ctx.rectangle(card_x, card_y, card_w, 24)
        ctx.fill()
        ctx.restore()

    # Crisp 1px Material 3 hairline outline
    rounded_rect_path(ctx, card_x + 0.5, card_y + 0.5, card_w - 1.0, card_h - 1.0, radius - 0.5)
    ctx.set_source_rgba(*border_rgba)
    ctx.set_line_width(1.0)
    ctx.stroke()

    slices = {
        "nw": (0, 0, cs, cs),
        "n":  (cs, 0, inner, cs),
        "ne": (w - cs, 0, cs, cs),
        "w":  (0, cs, cs, inner),
        "c":  (cs, cs, inner, inner),
        "e":  (w - cs, cs, cs, inner),
        "sw": (0, h - cs, cs, cs),
        "s":  (cs, h - cs, inner, cs),
        "se": (w - cs, h - cs, cs, cs),
    }
    for name, (sx, sy, sw, sh) in slices.items():
        save_crop(surf, sx, sy, sw, sh, os.path.join(OUT_DIR, f"{prefix}_{name}.png"))


def make_row_3slice_selected(height=50, radius=14, left_w=34, right_w=18):
    """
    Build a pixel-exact 3-slice (w, c, e) Material 3 active row pill.
    Omitting _n/_s/corners guarantees pad_top=0, pad_bottom=0 in GRUB2 gui_list.c
    so the pill height matches item_height 1:1 with zero vertical overlap.
    """
    mid_w = 16
    w = left_w + mid_w + right_w
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, height)
    ctx = cairo.Context(surf)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)

    # Tonal Grid Blue surface (#153c5e -> #123452 subtle vertical depth)
    rounded_rect_path(ctx, 0.5, 0.5, w - 1.0, height - 1.0, radius)
    pat = cairo.LinearGradient(0, 0, 0, height)
    pat.add_color_stop_rgba(0.0, *hex_rgba("#184369", 1.0))
    pat.add_color_stop_rgba(1.0, *hex_rgba("#123656", 1.0))
    ctx.set_source(pat)
    ctx.fill()

    # Crisp 1px tonal rim (#8ab4f8 at 48% alpha)
    rounded_rect_path(ctx, 0.5, 0.5, w - 1.0, height - 1.0, radius)
    ctx.set_source_rgba(*hex_rgba("#8ab4f8", 0.48))
    ctx.set_line_width(1.0)
    ctx.stroke()

    # Material 3 left active indicator capsule (4x22px luminous #8ab4f8 centered at x=15)
    ind_w = 4.0
    ind_h = 22.0
    ind_x = 13.0
    ind_y = (height - ind_h) / 2.0
    rounded_rect_path(ctx, ind_x, ind_y, ind_w, ind_h, 2.0)
    ctx.set_source_rgba(*hex_rgba("#8ab4f8", 1.0))
    ctx.fill()

    save_crop(surf, 0, 0, left_w, height, os.path.join(OUT_DIR, "select_w.png"))
    save_crop(surf, left_w, 0, mid_w, height, os.path.join(OUT_DIR, "select_c.png"))
    save_crop(surf, left_w + mid_w, 0, right_w, height, os.path.join(OUT_DIR, "select_e.png"))


def make_row_3slice_unselected(height=50, left_w=34, right_w=18):
    """
    Build a matching 3-slice (w, c, e) transparent unselected row with a subtle
    centered Material dot aligned at x=15 (matching select_w's indicator bar).
    Eliminates missing-icon alignment gaps on Debian submenus & UEFI entries.
    """
    mid_w = 16
    w = left_w + mid_w + right_w
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, height)
    ctx = cairo.Context(surf)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)

    # Subtle 6px dot aligned at the exact same x=15 center as the active bar
    ctx.arc(15.0, height / 2.0, 2.8, 0, 2 * math.pi)
    ctx.set_source_rgba(*hex_rgba("#5f6368", 0.90))
    ctx.fill()

    save_crop(surf, 0, 0, left_w, height, os.path.join(OUT_DIR, "item_w.png"))
    save_crop(surf, left_w, 0, mid_w, height, os.path.join(OUT_DIR, "item_c.png"))
    save_crop(surf, left_w + mid_w, 0, right_w, height, os.path.join(OUT_DIR, "item_e.png"))


def make_pill_3slice_horizontal(prefix, height, fill_hex, alpha=1.0):
    """Render a slim horizontal full-pill 3-slice (w, c, e) for progress bar track/fill."""
    r = height / 2.0
    cap = max(4, int(math.ceil(r)))
    mid = 8
    w = 2 * cap + mid
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, height)
    ctx = cairo.Context(surf)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)

    rounded_rect_path(ctx, 0.0, 0.0, float(w), float(height), r)
    ctx.set_source_rgba(*hex_rgba(fill_hex, alpha))
    ctx.fill()

    save_crop(surf, 0, 0, cap, height, os.path.join(OUT_DIR, f"{prefix}_w.png"))
    save_crop(surf, cap, 0, mid, height, os.path.join(OUT_DIR, f"{prefix}_c.png"))
    save_crop(surf, cap + mid, 0, cap, height, os.path.join(OUT_DIR, f"{prefix}_e.png"))


def make_scrollbar_thumb_3slice(width=6):
    """Render a sleek Material 3 rounded vertical scrollbar thumb (n, c, s)."""
    cap = 4
    mid = 12
    h = 2 * cap + mid
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, h)
    ctx = cairo.Context(surf)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)

    rounded_rect_path(ctx, 0.0, 0.0, float(width), float(h), width / 2.0)
    ctx.set_source_rgba(*hex_rgba("#5f6368", 0.85))
    ctx.fill()

    save_crop(surf, 0, 0, width, cap, os.path.join(OUT_DIR, "scrollbar_thumb_n.png"))
    save_crop(surf, 0, cap, width, mid, os.path.join(OUT_DIR, "scrollbar_thumb_c.png"))
    save_crop(surf, 0, cap + mid, width, cap, os.path.join(OUT_DIR, "scrollbar_thumb_s.png"))


def make_logo(size=68):
    """Render the GRID OS 2x2 Material You emblem natively in Cairo (exact match to gridos-logo.svg)."""
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size)
    ctx = cairo.Context(surf)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)
    scale = size / 160.0
    ctx.scale(scale, scale)

    # Top-left: luminous primary Grid Blue tile
    rounded_rect_path(ctx, 18, 18, 56, 56, 16)
    ctx.set_source_rgba(*hex_rgba("#8ab4f8", 1.0))
    ctx.fill()

    ctx.save()
    rounded_rect_path(ctx, 18, 18, 56, 56, 16)
    ctx.clip()
    ctx.rectangle(18, 46, 56, 28)
    ctx.set_source_rgba(*hex_rgba("#4285f4", 0.35))
    ctx.fill()
    ctx.restore()

    # Top-right: elevated dark slate tile with inner accent squircle
    rounded_rect_path(ctx, 86, 18, 56, 56, 16)
    ctx.set_source_rgba(*hex_rgba("#35383f", 1.0))
    ctx.fill_preserve()
    ctx.set_source_rgba(*hex_rgba("#8ab4f8", 0.48))
    ctx.set_line_width(2.0)
    ctx.stroke()

    rounded_rect_path(ctx, 102, 34, 24, 24, 7)
    ctx.set_source_rgba(*hex_rgba("#8ab4f8", 0.38))
    ctx.fill()

    # Bottom-left: elevated dark slate tile with inner accent node
    rounded_rect_path(ctx, 18, 86, 56, 56, 16)
    ctx.set_source_rgba(*hex_rgba("#35383f", 1.0))
    ctx.fill_preserve()
    ctx.set_source_rgba(*hex_rgba("#8ab4f8", 0.38))
    ctx.set_line_width(2.0)
    ctx.stroke()

    ctx.arc(46, 114, 9, 0, 2 * math.pi)
    ctx.set_source_rgba(*hex_rgba("#8ab4f8", 0.62))
    ctx.fill()

    # Bottom-right: deep Grid Blue core with crisp white focal node
    rounded_rect_path(ctx, 86, 86, 56, 56, 16)
    ctx.set_source_rgba(*hex_rgba("#1a73e8", 1.0))
    ctx.fill()

    ctx.arc(114, 114, 11, 0, 2 * math.pi)
    ctx.set_source_rgba(*hex_rgba("#e8eaed", 1.0))
    ctx.fill()

    surf.write_to_png(os.path.join(OUT_DIR, "logo.png"))


def make_background(width=1600, height=1080):
    """
    Render a serene, band-free float-dithered Material You ambient radial aura
    fading completely to exact #202124 well before all 4 edges. Paired with
    desktop-image-scale-method: "padding" and desktop-color: "#202124", it scales
    flawlessly across 16:9, 16:10, 21:9, and 32:9 (3840x1080) ultrawide displays
    with zero distortion, zero 8-bit contour rings, and seamless handoff to Plymouth.
    """
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
    surf.flush()
    buf = memoryview(surf.get_data())
    stride = surf.get_stride()

    base_r, base_g, base_b = 32.0, 33.0, 36.0   # #202124
    glow_r, glow_g, glow_b = 138.0, 180.0, 248.0 # #8ab4f8
    peak_alpha = 0.058

    cx = width * 0.5
    cy = height * 0.45
    inv_rx = 1.0 / (width * 0.43)
    inv_ry = 1.0 / (height * 0.45)

    # Pre-fill entire buffer with exact #202124 (BGRA in little-endian ARGB32)
    base_px = bytes((36, 33, 32, 255))
    row_base = base_px * width
    for y in range(height):
        buf[y * stride : y * stride + width * 4] = row_base

    # Smooth cubic-eased radial glow with 4x4 Bayer + TPDF dithering (zero concentric rings!)
    bayer4 = (
        ( 0.0,  8.0,  2.0, 10.0),
        (12.0,  4.0, 14.0,  6.0),
        ( 3.0, 11.0,  1.0,  9.0),
        (15.0,  7.0, 13.0,  5.0),
    )
    y0 = max(20, int(cy - 1.0 / inv_ry))
    y1 = min(height - 20, int(cy + 1.0 / inv_ry) + 1)
    x0 = max(40, int(cx - 1.0 / inv_rx))
    x1 = min(width - 40, int(cx + 1.0 / inv_rx) + 1)

    for y in range(y0, y1):
        dy = (y - cy) * inv_ry
        dy2 = dy * dy
        if dy2 >= 1.0:
            continue
        row = y * stride
        brow = bayer4[y & 3]
        for x in range(x0, x1):
            dx = (x - cx) * inv_rx
            d2 = dx * dx + dy2
            if d2 >= 1.0:
                continue
            d = math.sqrt(d2)
            # Smoothstep^2 quintic falloff -> zero discontinuity at d=1
            t = 1.0 - d
            w = t * t * (3.0 - 2.0 * t)
            a = peak_alpha * (w * w)
            dither = (brow[x & 3] / 16.0) - 0.5
            r = int(base_r + (glow_r - base_r) * a + dither + 0.5)
            g = int(base_g + (glow_g - base_g) * a + dither + 0.5)
            b = int(base_b + (glow_b - base_b) * a + dither + 0.5)
            idx = row + x * 4
            buf[idx]     = 36 if b < 36 else (255 if b > 255 else b)
            buf[idx + 1] = 33 if g < 33 else (255 if g > 255 else g)
            buf[idx + 2] = 32 if r < 32 else (255 if r > 255 else r)

    surf.mark_dirty()
    surf.write_to_png(os.path.join(OUT_DIR, "background.png"))


def make_os_icon(name, bg_hex, kind):
    """Render razor-sharp 28x28 native Cairo Material 3 OS icons (available if users enable icon_width)."""
    size = 28
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size)
    ctx = cairo.Context(surf)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)

    rounded_rect_path(ctx, 1.0, 1.0, size - 2.0, size - 2.0, 8.0)
    ctx.set_source_rgba(*hex_rgba(bg_hex, 1.0))
    ctx.fill()

    ctx.set_source_rgba(1.0, 1.0, 1.0, 0.95)
    if kind == "grid":
        for gx, gy, a in ((7, 7, 1.0), (15, 7, 0.72), (7, 15, 0.72), (15, 15, 1.0)):
            rounded_rect_path(ctx, gx, gy, 6.0, 6.0, 1.8)
            ctx.set_source_rgba(1.0, 1.0, 1.0, a)
            ctx.fill()
    elif kind == "win":
        for gx, gy in ((7, 7), (15, 7), (7, 15), (15, 15)):
            rounded_rect_path(ctx, gx, gy, 6.0, 6.0, 1.0)
            ctx.fill()
    elif kind == "gear":
        ctx.set_line_width(2.2)
        ctx.arc(14, 14, 5.2, 0, 2 * math.pi)
        ctx.stroke()
        ctx.arc(14, 14, 2.0, 0, 2 * math.pi)
        ctx.fill()
    elif kind == "shield":
        ctx.move_to(14, 6.5)
        ctx.line_to(20.5, 9.2)
        ctx.line_to(20.5, 14.5)
        ctx.curve_to(20.5, 18.2, 17.5, 20.8, 14, 22.0)
        ctx.curve_to(10.5, 20.8, 7.5, 18.2, 7.5, 14.5)
        ctx.line_to(7.5, 9.2)
        ctx.close_path()
        ctx.fill()
    elif kind == "power":
        ctx.set_line_width(2.2)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.arc(14, 14.5, 5.2, -math.pi * 0.28, math.pi * 1.28)
        ctx.stroke()
        ctx.move_to(14, 7.5)
        ctx.line_to(14, 13.8)
        ctx.stroke()
    elif kind == "restart":
        ctx.set_line_width(2.2)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.arc(14, 14, 5.0, -math.pi * 0.35, math.pi * 1.4)
        ctx.stroke()
        ctx.move_to(18.5, 7.2)
        ctx.line_to(19.5, 11.8)
        ctx.line_to(15.0, 11.2)
        ctx.close_path()
        ctx.fill()

    surf.write_to_png(os.path.join(ICONS_DIR, f"{name}.png"))


def read_pf2_info(pf2_path):
    """Read exact internal GRUB2 NAME and character codepoint set from a compiled .pf2 file."""
    data = open(pf2_path, "rb").read()
    pos = 0
    name = None
    codepoints = set()
    while pos + 8 <= len(data):
        tag = data[pos:pos + 4].decode("ascii", "ignore")
        sz = struct.unpack(">I", data[pos + 4:pos + 8])[0]
        val = data[pos + 8:pos + 8 + sz]
        if tag == "NAME":
            name = val.rstrip(b"\x00").decode("utf-8", "ignore")
        elif tag == "CHIX":
            for off in range(0, len(val), 9):
                if off + 9 <= len(val):
                    cp = struct.unpack(">I", val[off:off + 4])[0]
                    codepoints.add(cp)
        elif tag == "DATA":
            break
        pos += 8 + sz
    return name, codepoints


def build_fonts():
    """Compile autohinted .pf2 fonts and return their exact verified GRUB2 font names."""
    mkfont = shutil.which("grub-mkfont") or shutil.which("grub2-mkfont")
    if not mkfont:
        raise RuntimeError("grub-mkfont / grub2-mkfont not found; cannot build GRUB2 fonts.")

    # GRUB2 .pf2 is 1-bit monochrome: prefer well-hinted Medium/SemiBold/Bold faces
    # (Noto Sans Medium/SemiBold/Bold or DejaVu Sans) so curves never drop 1px strokes!
    reg_candidates = [
        "/usr/share/fonts/truetype/noto/NotoSans-Medium.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/roboto/unhinted/RobotoTTF/Roboto-Medium.ttf",
        "/usr/share/fonts/truetype/roboto/Roboto-Medium.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
        "/usr/share/fonts/truetype/roboto/unhinted/RobotoTTF/Roboto-Regular.ttf",
    ]
    sel_candidates = [
        "/usr/share/fonts/truetype/noto/NotoSans-SemiBold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/roboto/unhinted/RobotoTTF/Roboto-Bold.ttf",
    ]
    bold_candidates = [
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/roboto/unhinted/RobotoTTF/Roboto-Bold.ttf",
        "/usr/share/fonts/truetype/roboto/Roboto-Bold.ttf",
    ]
    mono_candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansMono-Regular.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
    ]

    reg_ttf = next((p for p in reg_candidates if os.path.isfile(p)), None)
    sel_ttf = next((p for p in sel_candidates if os.path.isfile(p)), reg_ttf)
    bold_ttf = next((p for p in bold_candidates if os.path.isfile(p)), sel_ttf)
    mono_ttf = next((p for p in mono_candidates if os.path.isfile(p)), reg_ttf)

    # Clean Unicode range: Basic Latin + Latin-1 (includes · U+00B7) + Punctuation + Arrows (↑↓)
    char_range = "0x20-0x7E,0xA0-0xFF,0x2010-0x2027,0x2190-0x2199"

    specs = [
        ("title",    "gridos_bold_28.pf2",     bold_ttf, ["-a", "-b", "-s", "28", "-n", "GridOS",          "-r", char_range]),
        ("item",     "gridos_regular_18.pf2",  reg_ttf,  ["-a",       "-s", "18", "-n", "GridOS",          "-r", char_range]),
        ("selected", "gridos_semibold_18.pf2", sel_ttf,  ["-a",       "-s", "18", "-n", "GridOS SemiBold", "-r", char_range]),
        ("small",    "gridos_regular_15.pf2",  reg_ttf,  ["-a",       "-s", "15", "-n", "GridOS",          "-r", char_range]),
        ("mono",     "gridos_mono_15.pf2",     mono_ttf, ["-a",       "-s", "15", "-n", "GridOS Mono",     "-r", "0x20-0x7E,0xA0-0xFF"]),
    ]

    font_names = {}
    small_cps = set()
    for key, fname, ttf, args in specs:
        out_path = os.path.join(OUT_DIR, fname)
        run([mkfont, *args, "-o", out_path, ttf])
        real_name, cps = read_pf2_info(out_path)
        assert real_name, f"Failed to read NAME header from {fname}"
        font_names[key] = real_name
        if key == "small":
            small_cps = cps
        print(f"  Font [{key:8s}]: {fname:22s} -> '{real_name}' ({len(cps)} glyphs)")

    has_arrows = (0x2191 in small_cps and 0x2193 in small_cps)
    has_dot = (0x00B7 in small_cps)
    return font_names, has_arrows, has_dot


def main():
    if os.path.exists(OUT_DIR):
        shutil.rmtree(OUT_DIR)
    os.makedirs(ICONS_DIR, exist_ok=True)

    # 1. Serene radial-ambient dark backdrop (#202124 edge-to-edge)
    make_background(1600, 1080)

    # 2. Crisp native Cairo GRID OS Emblem
    make_logo(68)

    # 3. Elevated Material 3 Boot Menu Card 9-slice (#282a2f + soft elevation shadow + 1px hairline)
    make_elevated_card_9slice(
        prefix="menu",
        radius=22,
        shadow=20,
        fill_hex="#282a2f",
        border_rgba=(1.0, 1.0, 1.0, 0.10),
        top_bevel_rgba=(1.0, 1.0, 1.0, 0.035),
    )

    # 4. Pixel-exact 3-slice Row Styles (height=50 == item_height; 0 vertical padding -> zero overlap!)
    make_row_3slice_selected(height=50, radius=14, left_w=34, right_w=18)
    make_row_3slice_unselected(height=50, left_w=34, right_w=18)

    # 5. Material 3 Rounded 6px Progress Bar Track & Active Fill (3-slice horizontal pills)
    make_pill_3slice_horizontal("progress_bar", 6, "#353a42", 1.0)
    make_pill_3slice_horizontal("progress_highlight", 6, "#8ab4f8", 1.0)

    # 6. Sleek 6px Material 3 Scrollbar Thumb (for submenus with many kernel entries)
    make_scrollbar_thumb_3slice(width=6)

    # 7. Elevated GRUB Console / Edit Terminal Box 9-slice
    make_elevated_card_9slice(
        prefix="terminal",
        radius=16,
        shadow=16,
        fill_hex="#1a1c20",
        border_rgba=(1.0, 1.0, 1.0, 0.11),
        top_bevel_rgba=None,
    )

    # 8. Crisp Native Cairo OS Class Icons (optional, cleanly built for customizers)
    icon_specs = [
        ("debian",    "#d93025", "grid"),
        ("gnu-linux", "#1a73e8", "grid"),
        ("linux",     "#1a73e8", "grid"),
        ("ubuntu",    "#e37400", "grid"),
        ("fedora",    "#1a73e8", "grid"),
        ("arch",      "#0077b6", "grid"),
        ("opensuse",  "#1e8e3e", "grid"),
        ("windows",   "#1a73e8", "win"),
        ("efi",       "#5f6368", "gear"),
        ("recovery",  "#c26401", "shield"),
        ("shutdown",  "#d93025", "power"),
        ("restart",   "#1e8e3e", "restart"),
    ]
    for name, bg, kind in icon_specs:
        make_os_icon(name, bg, kind)

    # 9. Exact-matched autohinted .pf2 fonts
    fonts, has_arrows, has_dot = build_fonts()

    sep = "    \u00b7    " if has_dot else "    |    "
    nav = "\u2191\u2193 Select" if has_arrows else "Up/Down Select"
    hints_text = f"{nav}{sep}Enter Boot{sep}E Edit{sep}C Console"

    # 10. GRUB2 theme.txt — exact verified font names, balanced Material 3 geometry
    theme_txt = f"""# GRID OS Material You GRUB2 Theme
# Seamless #202124 handoff into Plymouth (gridos-material) & SDDM (GridOS-Material-SDDM)

title-text: ""
desktop-color: "#202124"
desktop-image: "background.png"
desktop-image-scale-method: "padding"
desktop-image-h-align: "center"
desktop-image-v-align: "center"

terminal-font: "{fonts['mono']}"
terminal-box: "terminal_*.png"
terminal-left: "12%"
terminal-top: "14%"
terminal-width: "76%"
terminal-height: "70%"
terminal-border: "8"

# Centered GRID OS Emblem
+ image {{
    left = 50%-34
    top = 15%
    width = 68
    height = 68
    file = "logo.png"
}}

# GRID OS Brand Title
+ label {{
    left = 0
    top = 15%+82
    width = 100%
    height = 36
    align = "center"
    text = "GRID OS"
    font = "{fonts['title']}"
    color = "#e8eaed"
}}

# Subtle Material 3 Subtitle
+ label {{
    left = 0
    top = 15%+120
    width = 100%
    height = 24
    align = "center"
    text = "Select an operating system"
    font = "{fonts['small']}"
    color = "#9aa0a6"
}}

# Elevated Material 3 Boot Menu Card (compact, balanced proportions for 3–5+ entries)
+ boot_menu {{
    left = 50%-350
    top = 31%
    width = 700
    height = 31%
    item_font = "{fonts['item']}"
    item_color = "#c4c7c5"
    selected_item_font = "{fonts['selected']}"
    selected_item_color = "#e2eeff"
    item_height = 50
    item_padding = 4
    item_spacing = 6
    icon_width = 0
    icon_height = 0
    item_icon_space = 0
    menu_pixmap_style = "menu_*.png"
    item_pixmap_style = "item_*.png"
    selected_item_pixmap_style = "select_*.png"
    scrollbar = true
    scrollbar_width = 6
    scrollbar_thumb = "scrollbar_thumb_*.png"
}}

# Clean Auto-Boot Countdown Caption (auto-hides on keypress)
+ label {{
    id = "__timeout__"
    left = 0
    top = 66%
    width = 100%
    height = 24
    align = "center"
    text = "@TIMEOUT_NOTIFICATION_MIDDLE@"
    font = "{fonts['small']}"
    color = "#9aa0a6"
}}

# Sleek 6px Material 3 Countdown Pill Bar (no colliding text; auto-hides on keypress)
+ progress_bar {{
    id = "__timeout__"
    left = 50%-140
    top = 66%+30
    width = 280
    height = 6
    text = ""
    bar_style = "progress_bar_*.png"
    highlight_style = "progress_highlight_*.png"
    highlight_overlay = true
    fg_color = "#8ab4f8"
    bg_color = "#353a42"
    border_color = "#353a42"
}}

# Minimalist Footer Navigation Hints
+ label {{
    left = 0
    top = 87%
    width = 100%
    height = 24
    align = "center"
    text = "{hints_text}"
    font = "{fonts['small']}"
    color = "#80868b"
}}
"""
    with open(os.path.join(OUT_DIR, "theme.txt"), "w", encoding="utf-8") as f:
        f.write(theme_txt)

    print(f"Built polished GRUB2 theme in {OUT_DIR}")


if __name__ == "__main__":
    main()
