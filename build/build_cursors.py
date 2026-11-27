#!/usr/bin/env python3
"""Generate authentic GRID OS Cursor Theme (GridOS-Cursors) as multi-DPI Xcursor binaries.

Features:
- Authentic GRID OS jet-black cursor fill (#141517) with crisp thick white halo (#FFFFFF)
  and soft Material drop shadow
- 4x4 supersampled anti-aliased rasterizer (zero external deps beyond Python stdlib!)
- Multi-size HiDPI Xcursor binaries (24px, 32px, 48px)
- Animated 12-frame Grid Blue / 4-color Material spinner for `wait` and `progress`
- Complete X11/Wayland/KDE symlink coverage matching every cursor name in Breeze
"""

import math
import os
import struct

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CURSOR_THEME_DIR = os.path.join(BASE_DIR, "cursors", "GridOS-Cursors")
CURSORS_BIN_DIR = os.path.join(CURSOR_THEME_DIR, "cursors")

SIZES = [24, 32, 48]
XCURSOR_IMAGE_TYPE = 0xFFFD0002
XCURSOR_IMAGE_VERSION = 1


# ---------------------------------------------------------------------------
# Minimal 2D Signed Distance Field (SDF) Canvas with 4x4 SSAA
# ---------------------------------------------------------------------------

def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def blend_over(dst: tuple[float, float, float, float], src: tuple[float, float, float, float]) -> tuple[float, float, float, float]:
    sr, sg, sb, sa = src
    dr, dg, db, da = dst
    out_a = sa + da * (1.0 - sa)
    if out_a <= 1e-6:
        return (0.0, 0.0, 0.0, 0.0)
    r = (sr * sa + dr * da * (1.0 - sa)) / out_a
    g = (sg * sa + dg * da * (1.0 - sa)) / out_a
    b = (sb * sa + db * da * (1.0 - sa)) / out_a
    return (r, g, b, out_a)


def dist_segment(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    c1 = vx * wx + vy * wy
    if c1 <= 0.0:
        return math.hypot(px - ax, py - ay)
    c2 = vx * vx + vy * vy
    if c2 <= c1:
        return math.hypot(px - bx, py - by)
    t = c1 / c2
    return math.hypot(px - (ax + t * vx), py - (ay + t * vy))


def point_in_poly(px: float, py: float, poly: list[tuple[float, float]]) -> bool:
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def sdf_polygon(px: float, py: float, poly: list[tuple[float, float]]) -> float:
    min_d = 1e9
    n = len(poly)
    for i in range(n):
        ax, ay = poly[i]
        bx, by = poly[(i + 1) % n]
        d = dist_segment(px, py, ax, ay, bx, by)
        if d < min_d:
            min_d = d
    return -min_d if point_in_poly(px, py, poly) else min_d


def sdf_circle(px: float, py: float, cx: float, cy: float, r: float) -> float:
    return math.hypot(px - cx, py - cy) - r


def sdf_capsule(px: float, py: float, ax: float, ay: float, bx: float, by: float, r: float) -> float:
    return dist_segment(px, py, ax, ay, bx, by) - r


def sdf_round_rect(px: float, py: float, x0: float, y0: float, x1: float, y1: float, r: float) -> float:
    cx = (x0 + x1) * 0.5
    cy = (y0 + y1) * 0.5
    hx = (x1 - x0) * 0.5 - r
    hy = (y1 - y0) * 0.5 - r
    qx = abs(px - cx) - hx
    qy = abs(py - cy) - hy
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - r


def sdf_arc(px: float, py: float, cx: float, cy: float, radius: float, start_deg: float, sweep_deg: float, half_thick: float) -> float:
    dx = px - cx
    dy = py - cy
    ang = math.degrees(math.atan2(dy, dx)) % 360.0
    rel = (ang - start_deg) % 360.0
    if rel <= sweep_deg:
        return abs(math.hypot(dx, dy) - radius) - half_thick
    a0 = math.radians(start_deg)
    a1 = math.radians(start_deg + sweep_deg)
    d0 = math.hypot(dx - math.cos(a0) * radius, dy - math.sin(a0) * radius)
    d1 = math.hypot(dx - math.cos(a1) * radius, dy - math.sin(a1) * radius)
    return min(d0, d1) - half_thick


# Standard GRID OS arrow polygon in normalized 32x32 design coordinates (hotspot at 6, 4)
ARROW_POLY = [
    (6.0, 4.0),
    (6.0, 22.8),
    (10.5, 18.4),
    (13.6, 25.4),
    (16.2, 24.3),
    (13.2, 17.3),
    (19.2, 17.3),
]

RIGHT_ARROW_POLY = [(32.0 - x, y) for (x, y) in ARROW_POLY]


def render_cursor_frame(size: int, sample_fn) -> bytes:
    """Render size x size premultiplied ARGB32 little-endian pixel buffer using 3x3 SSAA."""
    scale = 32.0 / size
    out = bytearray(size * size * 4)
    offsets = (0.1667, 0.5, 0.8333)
    inv_n = 1.0 / 9.0
    idx = 0
    for y in range(size):
        for x in range(size):
            r_sum = g_sum = b_sum = a_sum = 0.0
            for oy in offsets:
                ny = (y + oy) * scale
                for ox in offsets:
                    nx = (x + ox) * scale
                    r, g, b, a = sample_fn(nx, ny)
                    # Accumulate premultiplied for correct AA edges
                    r_sum += r * a
                    g_sum += g * a
                    b_sum += b * a
                    a_sum += a
            a_avg = clamp(a_sum * inv_n)
            r_pm = clamp(r_sum * inv_n)
            g_pm = clamp(g_sum * inv_n)
            b_pm = clamp(b_sum * inv_n)
            # Xcursor expects premultiplied ARGB stored as uint32 LE: B, G, R, A
            out[idx] = int(round(b_pm * 255))
            out[idx + 1] = int(round(g_pm * 255))
            out[idx + 2] = int(round(r_pm * 255))
            out[idx + 3] = int(round(a_avg * 255))
            idx += 4
    return bytes(out)


def gridos_styled_sdf(sdf_fn, border: float = 1.35, shadow_off: tuple[float, float] = (0.8, 1.3), fill_rgb=(0.08, 0.085, 0.095)):
    """Wrap any SDF shape in authentic GRID OS style: soft drop shadow + crisp white border + jet-black fill."""
    sx, sy = shadow_off

    def sampler(x: float, y: float):
        col = (0.0, 0.0, 0.0, 0.0)
        # Soft drop shadow
        ds = sdf_fn(x - sx, y - sy) - border
        if ds < 2.6:
            sh_a = clamp(1.0 - (ds + 0.6) / 3.2) ** 2 * 0.28
            if sh_a > 0.002:
                col = (0.0, 0.0, 0.0, sh_a)
        # Main shape + white border
        d = sdf_fn(x, y)
        if d < border + 0.6:
            # White halo
            wa = clamp((border + 0.45 - d) / 0.9)
            col = blend_over(col, (1.0, 1.0, 1.0, wa))
            # Dark fill
            fa = clamp((0.35 - d) / 0.7)
            if fa > 0.0:
                col = blend_over(col, (fill_rgb[0], fill_rgb[1], fill_rgb[2], fa))
        return col

    return sampler


# ---------------------------------------------------------------------------
# Individual GRID OS Cursor Geometry Definitions (in 32x32 design space)
# ---------------------------------------------------------------------------

def sdf_pointer_hand(x: float, y: float) -> float:
    # GRID OS clean pointing glove hand (hotspot at 11, 5)
    d = sdf_capsule(x, y, 11.2, 6.2, 11.2, 17.5, 1.85)  # index finger
    d = min(d, sdf_capsule(x, y, 14.5, 11.2, 14.5, 17.0, 1.65))  # middle
    d = min(d, sdf_capsule(x, y, 17.5, 12.0, 17.5, 17.2, 1.60))  # ring
    d = min(d, sdf_capsule(x, y, 20.3, 13.4, 20.3, 18.2, 1.50))  # pinky
    d = min(d, sdf_capsule(x, y, 7.2, 14.8, 10.8, 19.8, 1.75))   # thumb
    d = min(d, sdf_round_rect(x, y, 9.5, 14.2, 21.6, 24.4, 3.8)) # palm
    return d


def sdf_open_hand(x: float, y: float) -> float:
    d = sdf_capsule(x, y, 10.5, 8.2, 11.2, 16.5, 1.55)
    d = min(d, sdf_capsule(x, y, 14.0, 6.8, 14.2, 16.0, 1.55))
    d = min(d, sdf_capsule(x, y, 17.4, 7.6, 17.2, 16.2, 1.55))
    d = min(d, sdf_capsule(x, y, 20.6, 10.0, 19.8, 17.0, 1.45))
    d = min(d, sdf_capsule(x, y, 7.2, 14.5, 11.0, 20.2, 1.65))
    d = min(d, sdf_round_rect(x, y, 9.8, 14.2, 21.5, 24.4, 4.0))
    return d


def sdf_closed_hand(x: float, y: float) -> float:
    d = sdf_capsule(x, y, 11.0, 11.8, 11.0, 16.2, 1.65)
    d = min(d, sdf_capsule(x, y, 14.2, 11.0, 14.2, 16.2, 1.65))
    d = min(d, sdf_capsule(x, y, 17.4, 11.4, 17.4, 16.4, 1.65))
    d = min(d, sdf_capsule(x, y, 20.3, 12.6, 20.3, 17.2, 1.55))
    d = min(d, sdf_capsule(x, y, 8.2, 15.0, 11.2, 19.6, 1.70))
    d = min(d, sdf_round_rect(x, y, 9.6, 13.8, 21.6, 23.6, 4.0))
    return d


def sdf_ibeam(x: float, y: float) -> float:
    d = sdf_capsule(x, y, 16.0, 6.5, 16.0, 25.5, 0.95)
    d = min(d, sdf_capsule(x, y, 12.5, 6.2, 19.5, 6.2, 0.95))
    d = min(d, sdf_capsule(x, y, 12.5, 25.8, 19.5, 25.8, 0.95))
    return d


def sdf_v_ibeam(x: float, y: float) -> float:
    return sdf_ibeam(y, x)


def sdf_double_arrow(x: float, y: float, angle_deg: float) -> float:
    # Rotate around (16, 16)
    rad = math.radians(-angle_deg)
    dx, dy = x - 16.0, y - 16.0
    rx = dx * math.cos(rad) - dy * math.sin(rad) + 16.0
    ry = dx * math.sin(rad) + dy * math.cos(rad) + 16.0
    poly = [
        (6.0, 16.0), (11.5, 11.2), (11.5, 14.5), (20.5, 14.5), (20.5, 11.2),
        (26.0, 16.0), (20.5, 20.8), (20.5, 17.5), (11.5, 17.5), (11.5, 20.8),
    ]
    return sdf_polygon(rx, ry, poly)


def sdf_move_arrows(x: float, y: float) -> float:
    # Crisp open 4-way GRID OS move arrows with clean gap between heads
    h_poly = [
        (4.2, 16.0), (9.0, 12.2), (9.0, 14.9), (23.0, 14.9), (23.0, 12.2),
        (27.8, 16.0), (23.0, 19.8), (23.0, 17.1), (9.0, 17.1), (9.0, 19.8),
    ]
    v_poly = [(py, px) for (px, py) in h_poly]
    return min(sdf_polygon(x, y, h_poly), sdf_polygon(x, y, v_poly))


def sdf_split_arrow(x: float, y: float, vertical_bar: bool) -> float:
    if vertical_bar:
        d = sdf_capsule(x, y, 16.0, 7.0, 16.0, 25.0, 1.1)
        d = min(d, sdf_double_arrow(x, y, 0.0))
        return d
    d = sdf_capsule(x, y, 7.0, 16.0, 25.0, 16.0, 1.1)
    d = min(d, sdf_double_arrow(x, y, 90.0))
    return d


def sdf_crosshair(x: float, y: float) -> float:
    d = sdf_capsule(x, y, 16.0, 6.0, 16.0, 26.0, 0.95)
    d = min(d, sdf_capsule(x, y, 6.0, 16.0, 26.0, 16.0, 0.95))
    return d


def sdf_cell_plus(x: float, y: float) -> float:
    d = sdf_capsule(x, y, 16.0, 7.5, 16.0, 24.5, 2.0)
    d = min(d, sdf_capsule(x, y, 7.5, 16.0, 24.5, 16.0, 2.0))
    return d


def sampler_wait(frame_idx: int, total_frames: int = 12):
    """GRID OS Material circular loading spinner (Grid Blue arc on subtle frosted track)."""
    angle = (frame_idx / total_frames) * 360.0
    # Smooth Material sweep oscillation
    sweep = 115.0 + 75.0 * (0.5 + 0.5 * math.sin(frame_idx / total_frames * 2 * math.pi))

    def sampler(x: float, y: float):
        col = (0.0, 0.0, 0.0, 0.0)
        # Subtle shadow
        d_disc_sh = sdf_circle(x - 0.6, y - 1.1, 16.0, 16.0, 9.5)
        if d_disc_sh < 2.2:
            sh = clamp(1.0 - (d_disc_sh + 0.5) / 2.7) ** 2 * 0.25
            col = (0.0, 0.0, 0.0, sh)
        # Clean white circular backdrop disc
        d_disc = sdf_circle(x, y, 16.0, 16.0, 9.2)
        if d_disc < 0.6:
            col = blend_over(col, (0.98, 0.99, 1.0, clamp((0.45 - d_disc) / 0.9)))
        # Subtle light track ring
        d_track = abs(math.hypot(x - 16.0, y - 16.0) - 6.0) - 1.25
        if d_track < 0.5:
            col = blend_over(col, (0.83, 0.89, 0.99, clamp((0.4 - d_track) / 0.8)))
        # Rotating Grid Blue arc (#1A73E8)
        d_arc = sdf_arc(x, y, 16.0, 16.0, 6.0, angle, sweep, 1.35)
        if d_arc < 0.5:
            col = blend_over(col, (0.102, 0.451, 0.910, clamp((0.4 - d_arc) / 0.8)))
        return col

    return sampler


def sampler_progress(frame_idx: int, total_frames: int = 12):
    """GRID OS arrow + compact Material Blue spinning badge."""
    base_arrow = gridos_styled_sdf(lambda x, y: sdf_polygon(x, y, ARROW_POLY))
    angle = (frame_idx / total_frames) * 360.0

    def sampler(x: float, y: float):
        col = base_arrow(x, y)
        cx, cy = 22.8, 22.8
        d_disc = sdf_circle(x, y, cx, cy, 6.2)
        if d_disc < 1.2:
            col = blend_over(col, (1.0, 1.0, 1.0, clamp((0.6 - d_disc) / 1.0)))
        d_track = abs(math.hypot(x - cx, y - cy) - 3.9) - 0.9
        if d_track < 0.5:
            col = blend_over(col, (0.83, 0.89, 0.99, clamp((0.4 - d_track) / 0.8)))
        d_arc = sdf_arc(x, y, cx, cy, 3.9, angle, 150.0, 1.05)
        if d_arc < 0.5:
            col = blend_over(col, (0.102, 0.451, 0.910, clamp((0.4 - d_arc) / 0.8)))
        return col

    return sampler


def sampler_not_allowed():
    """GRID OS forbidden cursor: white-bordered Grid Red circle with diagonal slash."""
    def sampler(x: float, y: float):
        col = (0.0, 0.0, 0.0, 0.0)
        d_sh = sdf_circle(x - 0.7, y - 1.2, 16.0, 16.0, 9.6)
        if d_sh < 2.2:
            col = (0.0, 0.0, 0.0, clamp(1.0 - (d_sh + 0.5) / 2.7) ** 2 * 0.26)
        d_outer = sdf_circle(x, y, 16.0, 16.0, 9.4)
        if d_outer < 0.6:
            col = blend_over(col, (1.0, 1.0, 1.0, clamp((0.45 - d_outer) / 0.9)))
        d_ring = abs(math.hypot(x - 16.0, y - 16.0) - 6.8) - 1.4
        d_slash = sdf_capsule(x, y, 11.4, 11.4, 20.6, 20.6, 1.35)
        d_red = min(d_ring, d_slash)
        if d_red < 0.5:
            col = blend_over(col, (0.851, 0.188, 0.145, clamp((0.4 - d_red) / 0.8)))
        return col

    return sampler


def sampler_arrow_with_badge(badge_rgb, badge_glyph_fn):
    base_arrow = gridos_styled_sdf(lambda x, y: sdf_polygon(x, y, ARROW_POLY))

    def sampler(x: float, y: float):
        col = base_arrow(x, y)
        cx, cy = 22.8, 22.8
        d_w = sdf_circle(x, y, cx, cy, 6.2)
        if d_w < 0.6:
            col = blend_over(col, (1.0, 1.0, 1.0, clamp((0.45 - d_w) / 0.9)))
        d_b = sdf_circle(x, y, cx, cy, 5.0)
        if d_b < 0.5:
            col = blend_over(col, (badge_rgb[0], badge_rgb[1], badge_rgb[2], clamp((0.4 - d_b) / 0.8)))
        d_g = badge_glyph_fn(x - cx, y - cy)
        if d_g < 0.5:
            col = blend_over(col, (1.0, 1.0, 1.0, clamp((0.4 - d_g) / 0.8)))
        return col

    return sampler


def sampler_zoom(is_in: bool):
    def sdf_glass(x: float, y: float) -> float:
        ring = abs(math.hypot(x - 14.0, y - 14.0) - 6.8) - 1.25
        handle = sdf_capsule(x, y, 19.2, 19.2, 25.0, 25.0, 1.6)
        plus = sdf_capsule(x, y, 10.8, 14.0, 17.2, 14.0, 0.85)
        if is_in:
            plus = min(plus, sdf_capsule(x, y, 14.0, 10.8, 14.0, 17.2, 0.85))
        return min(ring, handle, plus)

    return gridos_styled_sdf(sdf_glass, border=1.2)


def write_xcursor(path: str, frames_by_size: list[tuple[int, int, int, int, bytes]]) -> None:
    """Write a genuine Xcursor binary file.
    frames_by_size: list of (nominal_size, xhot, yhot, delay_ms, argb_bytes)
    """
    magic = b"Xcur"
    header_size = 16
    version = 0x00010000
    ntoc = len(frames_by_size)

    toc_entries = []
    chunks = []
    offset = header_size + ntoc * 12

    for size, xhot, yhot, delay, pixels in frames_by_size:
        toc_entries.append((XCURSOR_IMAGE_TYPE, size, offset))
        chunk_hdr = struct.pack(
            "<IIIIIIIII",
            36,  # image chunk header size
            XCURSOR_IMAGE_TYPE,
            size,
            XCURSOR_IMAGE_VERSION,
            size,
            size,
            xhot,
            yhot,
            delay,
        )
        chunk = chunk_hdr + pixels
        chunks.append(chunk)
        offset += len(chunk)

    with open(path, "wb") as f:
        f.write(struct.pack("<4sIII", magic, header_size, version, ntoc))
        for t, sub, pos in toc_entries:
            f.write(struct.pack("<III", t, sub, pos))
        for ch in chunks:
            f.write(ch)


def build_static_cursor(name: str, sampler, hot_norm: tuple[float, float]) -> None:
    frames = []
    for sz in SIZES:
        xh = int(round(hot_norm[0] * sz / 32.0))
        yh = int(round(hot_norm[1] * sz / 32.0))
        pixels = render_cursor_frame(sz, sampler)
        frames.append((sz, xh, yh, 50, pixels))
    write_xcursor(os.path.join(CURSORS_BIN_DIR, name), frames)


def build_animated_cursor(name: str, sampler_factory, hot_norm: tuple[float, float], nframes: int = 12, delay_ms: int = 65) -> None:
    frames = []
    for sz in SIZES:
        xh = int(round(hot_norm[0] * sz / 32.0))
        yh = int(round(hot_norm[1] * sz / 32.0))
        for fi in range(nframes):
            pixels = render_cursor_frame(sz, sampler_factory(fi, nframes))
            frames.append((sz, xh, yh, delay_ms, pixels))
    write_xcursor(os.path.join(CURSORS_BIN_DIR, name), frames)


SYMLINKS = {
    "default": ["left_ptr", "arrow", "top_left_arrow", "wayland-cursor", "dnd-none"],
    "pointer": ["hand2", "hand1", "pointing_hand", "9d800788f1b08800ae810202380a0822", "e29285e634086352946a0e7090d73106"],
    "text": ["xterm", "ibeam"],
    "vertical-text": [],
    "wait": ["watch"],
    "progress": ["left_ptr_watch", "half-busy", "00000000000000020006000e7e9ffc3f", "08e8e1c95fe2fc01f976f1e063a24ccd", "3ecb610c1bf2410f44200f48c40d3599"],
    "grab": ["openhand", "9081237383d90e509aa00f00170e968f"],
    "grabbing": ["closedhand", "4498f0e0c1937ffe01fd06f973665830", "fcf21c00b30f7e3f83fe0dfd12e71cff"],
    "move": ["fleur", "all-scroll", "size_all", "dnd-move"],
    "ns-resize": ["sb_v_double_arrow", "v_double_arrow", "n-resize", "s-resize", "top_side", "bottom_side", "size-ver", "size_ver", "00008160000006810000408080010102"],
    "ew-resize": ["sb_h_double_arrow", "h_double_arrow", "e-resize", "w-resize", "left_side", "right_side", "size-hor", "size_hor"],
    "nwse-resize": ["nw-resize", "se-resize", "top_left_corner", "bottom_right_corner", "size-fdiag", "size_fdiag", "c7088f0f3e6c8088236ef8e1e3e70000"],
    "nesw-resize": ["ne-resize", "sw-resize", "top_right_corner", "bottom_left_corner", "size-bdiag", "size_bdiag", "fcf1c3c7cd4491d801f1e1c78f100000"],
    "col-resize": ["split_h"],
    "row-resize": ["split_v"],
    "crosshair": ["cross", "tcross"],
    "cell": ["plus"],
    "not-allowed": ["no-drop", "forbidden", "crossed_circle", "circle", "dnd-no-drop", "03b6e0fcb3499374a867c041f52298f0"],
    "help": ["question_arrow", "left_ptr_help", "whats_this", "d9ce0ab605698f320427677b458ad60b", "5c6cd98b3f3ebcb1f9c7f1c204630408"],
    "copy": ["dnd-copy", "1081e37283d90000800003c07f3ef6bf", "6407b0e94181790501fd1e167b474872", "b66166c04f8c3109214a4fbd64a50fc8"],
    "alias": ["link", "3085a0e285430894940527032f8b26df", "640fb0e74195791501fd1ed57b41487f", "a2a266d0498c3104214a47bd64ab0fc8"],
    "context-menu": [],
    "zoom-in": [],
    "zoom-out": [],
    "right_ptr": [],
}


def main() -> None:
    os.makedirs(CURSORS_BIN_DIR, exist_ok=True)

    # index.theme
    with open(os.path.join(CURSOR_THEME_DIR, "index.theme"), "w", encoding="utf-8") as f:
        f.write(
            "[Icon Theme]\n"
            "Name=GRID OS Cursors\n"
            "Comment=Authentic GRID OS jet-black white-bordered Material cursors for KDE Plasma 6\n"
            "Inherits=breeze_cursors\n"
        )

    cursors = [
        ("default", gridos_styled_sdf(lambda x, y: sdf_polygon(x, y, ARROW_POLY)), (6.0, 4.0)),
        ("right_ptr", gridos_styled_sdf(lambda x, y: sdf_polygon(x, y, RIGHT_ARROW_POLY)), (26.0, 4.0)),
        ("pointer", gridos_styled_sdf(sdf_pointer_hand, border=1.25), (11.2, 5.0)),
        ("grab", gridos_styled_sdf(sdf_open_hand, border=1.2), (15.5, 14.5)),
        ("grabbing", gridos_styled_sdf(sdf_closed_hand, border=1.2), (15.5, 15.5)),
        ("text", gridos_styled_sdf(sdf_ibeam, border=1.15), (16.0, 16.0)),
        ("vertical-text", gridos_styled_sdf(sdf_v_ibeam, border=1.15), (16.0, 16.0)),
        ("ns-resize", gridos_styled_sdf(lambda x, y: sdf_double_arrow(x, y, 90.0), border=1.15), (16.0, 16.0)),
        ("ew-resize", gridos_styled_sdf(lambda x, y: sdf_double_arrow(x, y, 0.0), border=1.15), (16.0, 16.0)),
        ("nwse-resize", gridos_styled_sdf(lambda x, y: sdf_double_arrow(x, y, 45.0), border=1.15), (16.0, 16.0)),
        ("nesw-resize", gridos_styled_sdf(lambda x, y: sdf_double_arrow(x, y, -45.0), border=1.15), (16.0, 16.0)),
        ("col-resize", gridos_styled_sdf(lambda x, y: sdf_split_arrow(x, y, True), border=1.1), (16.0, 16.0)),
        ("row-resize", gridos_styled_sdf(lambda x, y: sdf_split_arrow(x, y, False), border=1.1), (16.0, 16.0)),
        ("move", gridos_styled_sdf(sdf_move_arrows, border=1.1), (16.0, 16.0)),
        ("crosshair", gridos_styled_sdf(sdf_crosshair, border=1.1), (16.0, 16.0)),
        ("cell", gridos_styled_sdf(sdf_cell_plus, border=1.1), (16.0, 16.0)),
        ("not-allowed", sampler_not_allowed(), (16.0, 16.0)),
        ("zoom-in", sampler_zoom(True), (14.0, 14.0)),
        ("zoom-out", sampler_zoom(False), (14.0, 14.0)),
        (
            "copy",
            sampler_arrow_with_badge(
                (0.118, 0.557, 0.243),  # Grid Green #1E8E3E
                lambda dx, dy: min(sdf_capsule(dx, dy, -2.5, 0, 2.5, 0, 0.7), sdf_capsule(dx, dy, 0, -2.5, 0, 2.5, 0.7)),
            ),
            (6.0, 4.0),
        ),
        (
            "alias",
            sampler_arrow_with_badge(
                (0.102, 0.451, 0.910),  # Grid Blue #1A73E8
                lambda dx, dy: min(sdf_capsule(dx, dy, -2.2, 2.0, 2.2, -2.0, 0.7), sdf_capsule(dx, dy, 0.0, -2.0, 2.2, -2.0, 0.65), sdf_capsule(dx, dy, 2.2, -2.0, 2.2, 0.2, 0.65)),
            ),
            (6.0, 4.0),
        ),
        (
            "help",
            sampler_arrow_with_badge(
                (0.102, 0.451, 0.910),
                lambda dx, dy: min(
                    sdf_arc(dx, dy, 0.0, -1.2, 1.7, 190, 240, 0.65),
                    sdf_capsule(dx, dy, 0.0, 0.5, 0.0, 1.3, 0.65),
                    sdf_circle(dx, dy, 0.0, 2.8, 0.68),
                ),
            ),
            (6.0, 4.0),
        ),
        (
            "context-menu",
            sampler_arrow_with_badge(
                (0.235, 0.251, 0.263),
                lambda dx, dy: min(
                    sdf_capsule(dx, dy, -2.4, -1.8, 2.4, -1.8, 0.55),
                    sdf_capsule(dx, dy, -2.4, 0.0, 2.4, 0.0, 0.55),
                    sdf_capsule(dx, dy, -2.4, 1.8, 2.4, 1.8, 0.55),
                ),
            ),
            (6.0, 4.0),
        ),
    ]

    for name, sampler, hot in cursors:
        build_static_cursor(name, sampler, hot)

    build_animated_cursor("wait", sampler_wait, (16.0, 16.0), nframes=12, delay_ms=65)
    build_animated_cursor("progress", sampler_progress, (6.0, 4.0), nframes=12, delay_ms=65)

    # Create all standard X11/Wayland/KDE symlinks
    link_count = 0
    for target, aliases in SYMLINKS.items():
        for alias in aliases:
            lp = os.path.join(CURSORS_BIN_DIR, alias)
            if os.path.lexists(lp):
                os.unlink(lp)
            os.symlink(target, lp)
            link_count += 1

    print(f"Built GridOS-Cursors: {len(cursors) + 2} multi-DPI Xcursor binaries (24/32/48px) + {link_count} symlinks")


if __name__ == "__main__":
    main()
