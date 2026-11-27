#!/usr/bin/env python3
"""Render high-craft visual preview images for:
  1. Look-and-Feel packages (`preview.png`, `fullscreenpreview.jpg`, `splash.png`)
  2. SDDM theme (`preview.png`)
  3. Icon Showcase Contact Sheet (`previews/icon_showcase.png`)
  4. Cursor Contact Sheet (`previews/cursor_showcase.png`)
  5. Desktop Mockup Previews (`previews/gridos_light_preview.png`, `previews/gridos_dark_preview.png`)
"""

import os
import struct
import subprocess

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREVIEWS_DIR = os.path.join(BASE_DIR, "previews")


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def render_xcursor_to_png(xcur_path: str, out_png: str, target_size: int = 48) -> None:
    """Extract target_size ARGB frame from Xcursor binary and convert to PNG via ImageMagick."""
    with open(xcur_path, "rb") as f:
        data = f.read()
    magic, hsz, ver, ntoc = struct.unpack_from("<4sIII", data, 0)
    assert magic == b"Xcur", f"Bad Xcur magic in {xcur_path}"
    chosen_offset = None
    for i in range(ntoc):
        ctype, subtype, pos = struct.unpack_from("<III", data, hsz + i * 12)
        if ctype == 0xFFFD0002 and subtype == target_size:
            chosen_offset = pos
            break
    if chosen_offset is None:
        _, _, chosen_offset = struct.unpack_from("<III", data, hsz)
    _, _, _, _, w, h, xh, yh, delay = struct.unpack_from("<IIIIIIIII", data, chosen_offset)
    raw = data[chosen_offset + 36 : chosen_offset + 36 + w * h * 4]
    # Unpremultiply BGRA -> RGBA
    rgba = bytearray(len(raw))
    for i in range(0, len(raw), 4):
        b, g, r, a = raw[i], raw[i + 1], raw[i + 2], raw[i + 3]
        if a > 0:
            r = min(255, int(round(r * 255.0 / a)))
            g = min(255, int(round(g * 255.0 / a)))
            b = min(255, int(round(b * 255.0 / a)))
        rgba[i] = r
        rgba[i + 1] = g
        rgba[i + 2] = b
        rgba[i + 3] = a
    tmp_raw = out_png + ".rgba"
    with open(tmp_raw, "wb") as f:
        f.write(rgba)
    run(["magick", "-size", f"{w}x{h}", "-depth", "8", f"rgba:{tmp_raw}", out_png])
    os.unlink(tmp_raw)


def build_desktop_mockup(variant: str, wall_png: str, out_png: str) -> None:
    """Compose a realistic 1280x720 GRID OS-on-KDE6 desktop preview showing Wallpaper + Window + Launcher + Shelf + Icons."""
    is_dark = variant == "dark"
    shelf_bg = "rgba(32,33,36,0.88)" if is_dark else "rgba(241,245,250,0.88)"
    shelf_line = "rgba(255,255,255,0.14)" if is_dark else "rgba(255,255,255,0.85)"
    win_bg = "#1e1f22" if is_dark else "#ffffff"
    hdr_bg = "#282a2e" if is_dark else "#edf2fa"
    win_bd = "#4a4e57" if is_dark else "#c9d4e4"
    txt = "#e8eaed" if is_dark else "#202124"
    muted = "#9aa0a6" if is_dark else "#5f6368"
    accent = "#8ab4f8" if is_dark else "#1a73e8"
    pill_bg = "rgba(255,255,255,0.09)" if is_dark else "rgba(0,0,0,0.06)"
    l_bg = "rgba(36,38,42,0.95)" if is_dark else "rgba(248,250,253,0.95)"

    icon_base = os.path.join(BASE_DIR, "icons", "GridOS-Material")
    shelf_icons = [
        ("start-here-gridos", os.path.join(icon_base, "apps/scalable/start-here-gridos.svg")),
        ("internet-web-browser", os.path.join(icon_base, "apps/scalable/internet-web-browser.svg")),
        ("dolphin", os.path.join(icon_base, "apps/scalable/org.kde.dolphin.svg")),
        ("konsole", os.path.join(icon_base, "apps/scalable/utilities-terminal.svg")),
        ("kate", os.path.join(icon_base, "apps/scalable/kate.svg")),
        ("discover", os.path.join(icon_base, "apps/scalable/plasmadiscover.svg")),
        ("settings", os.path.join(icon_base, "apps/scalable/systemsettings.svg")),
    ]
    launcher_icons = [
        ("Browser", os.path.join(icon_base, "apps/scalable/internet-web-browser.svg")),
        ("Files", os.path.join(icon_base, "apps/scalable/org.kde.dolphin.svg")),
        ("Terminal", os.path.join(icon_base, "apps/scalable/utilities-terminal.svg")),
        ("Settings", os.path.join(icon_base, "apps/scalable/systemsettings.svg")),
        ("Store", os.path.join(icon_base, "apps/scalable/plasmadiscover.svg")),
        ("Calculator", os.path.join(icon_base, "apps/scalable/accessories-calculator.svg")),
        ("Photos", os.path.join(icon_base, "apps/scalable/org.kde.koko.svg")),
        ("Mail", os.path.join(icon_base, "apps/scalable/kmail.svg")),
        ("Calendar", os.path.join(icon_base, "apps/scalable/korganizer.svg")),
        ("Docs", os.path.join(icon_base, "apps/scalable/libreoffice-writer.svg")),
        ("Sheets", os.path.join(icon_base, "apps/scalable/libreoffice-calc.svg")),
        ("Slides", os.path.join(icon_base, "apps/scalable/libreoffice-impress.svg")),
        ("Media", os.path.join(icon_base, "apps/scalable/vlc.svg")),
        ("Music", os.path.join(icon_base, "apps/scalable/juk.svg")),
        ("PDF", os.path.join(icon_base, "apps/scalable/okular.svg")),
    ]

    # Build clean 1280x720 SVG overlay with GRID OS window + Productivity Launcher + Shelf
    overlay_svg = os.path.join(PREVIEWS_DIR, f"_overlay_{variant}.svg")
    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">
  <!-- Right Floating GRID OS Files Window -->
  <rect x="598" y="88" width="600" height="440" rx="14" fill="#000000" fill-opacity="0.24"/>
  <rect x="594" y="80" width="600" height="440" rx="14" fill="{win_bg}" stroke="{win_bd}" stroke-width="1"/>
  <path d="M 594,94 A 14,14 0 0,1 608,80 L 1180,80 A 14,14 0 0,1 1194,94 L 1194,122 L 594,122 Z" fill="{hdr_bg}"/>
  <text x="614" y="106" font-family="Noto Sans, sans-serif" font-size="14" font-weight="600" fill="{txt}">Files — GRID OS Material</text>
  <!-- GRID OS Right Titlebar Buttons -->
  <line x1="1104" y1="104" x2="1114" y2="104" stroke="{muted}" stroke-width="1.8" stroke-linecap="round"/>
  <rect x="1134" y="96" width="10" height="10" rx="1.6" fill="none" stroke="{muted}" stroke-width="1.7"/>
  <path d="M 1166,96 L 1176,106 M 1176,96 L 1166,106" stroke="{muted}" stroke-width="1.8" stroke-linecap="round"/>
  <!-- Sidebar inside Files window -->
  <rect x="595" y="122" width="150" height="397" fill="{hdr_bg}" fill-opacity="0.55"/>
  <rect x="607" y="138" width="126" height="32" rx="16" fill="{accent}" fill-opacity="0.18"/>
  <text x="625" y="159" font-family="Noto Sans, sans-serif" font-size="13" font-weight="600" fill="{accent}">My files</text>
  <text x="625" y="198" font-family="Noto Sans, sans-serif" font-size="13" fill="{muted}">Downloads</text>
  <text x="625" y="232" font-family="Noto Sans, sans-serif" font-size="13" fill="{muted}">Documents</text>
  <text x="625" y="266" font-family="Noto Sans, sans-serif" font-size="13" fill="{muted}">Pictures</text>
  <text x="625" y="300" font-family="Noto Sans, sans-serif" font-size="13" fill="{muted}">Linux files</text>

  <!-- Left Floating GRID OS Launcher Bubble -->
  <rect x="28" y="160" width="510" height="492" rx="22" fill="#000000" fill-opacity="0.26"/>
  <rect x="24" y="154" width="510" height="492" rx="22" fill="{l_bg}" stroke="{win_bd}" stroke-width="1"/>
  <!-- Search Pill -->
  <rect x="48" y="178" width="462" height="44" rx="22" fill="{pill_bg}" stroke="{accent}" stroke-width="1.5"/>
  <circle cx="74" cy="200" r="6" fill="none" stroke="{accent}" stroke-width="2"/>
  <line x1="78.5" y1="204.5" x2="83" y2="209" stroke="{accent}" stroke-width="2" stroke-linecap="round"/>
  <text x="96" y="205" font-family="Noto Sans, sans-serif" font-size="13.5" fill="{muted}">Search your apps, files, and more...</text>
  <!-- Category Filter Pills -->
  <rect x="48" y="236" width="78" height="28" rx="14" fill="{accent}" fill-opacity="0.22"/>
  <text x="87" y="254" text-anchor="middle" font-family="Noto Sans, sans-serif" font-size="12" font-weight="600" fill="{accent}">All Apps</text>
  <rect x="134" y="236" width="68" height="28" rx="14" fill="{pill_bg}"/>
  <text x="168" y="254" text-anchor="middle" font-family="Noto Sans, sans-serif" font-size="12" fill="{txt}">Pinned</text>
  <rect x="210" y="236" width="76" height="28" rx="14" fill="{pill_bg}"/>
  <text x="248" y="254" text-anchor="middle" font-family="Noto Sans, sans-serif" font-size="12" fill="{txt}">Internet</text>
  <rect x="294" y="236" width="66" height="28" rx="14" fill="{pill_bg}"/>
  <text x="327" y="254" text-anchor="middle" font-family="Noto Sans, sans-serif" font-size="12" fill="{txt}">Office</text>
  <rect x="368" y="236" width="76" height="28" rx="14" fill="{pill_bg}"/>
  <text x="406" y="254" text-anchor="middle" font-family="Noto Sans, sans-serif" font-size="12" fill="{txt}">Utilities</text>

  <!-- Bottom GRID OS Frosted Shelf (48px) -->
  <rect x="0" y="672" width="1280" height="48" fill="{shelf_bg}"/>
  <line x1="0" y1="672.5" x2="1280" y2="672.5" stroke="{shelf_line}" stroke-width="1"/>
  <!-- Active App Pill Indicator under Grid & Files -->
  <rect x="536" y="714" width="18" height="3" rx="1.5" fill="{accent}"/>
  <rect x="588" y="714" width="10" height="3" rx="1.5" fill="{muted}"/>
  <!-- Bottom-right GRID OS Status Pill -->
  <rect x="1126" y="680" width="138" height="32" rx="16" fill="{pill_bg}"/>
  <text x="1195" y="701" text-anchor="middle" font-family="Noto Sans, sans-serif" font-size="13" font-weight="600" fill="{txt}">Nov 26  ·  21:45</text>
</svg>
'''
    with open(overlay_svg, "w", encoding="utf-8") as f:
        f.write(svg)

    # Render base wallpaper + overlay
    run(["magick", wall_png, "-resize", "1280x720^", "-gravity", "center", "-extent", "1280x720", out_png])
    run(["magick", out_png, "-background", "none", overlay_svg, "-composite", out_png])

    # Composite crisp SVG icons onto Shelf + Launcher Grid + Files Folder Grid!
    comp_cmd = ["magick", out_png]
    # 1. Shelf Everything button on left
    comp_cmd += ["(", "-density", "192", "-background", "none", shelf_icons[0][1], "-resize", "34x34", ")", "-geometry", "+14+679", "-composite"]
    # 2. Centered Shelf pinned apps
    start_x = 528
    for i, (_, p) in enumerate(shelf_icons[1:]):
        comp_cmd += ["(", "-density", "192", "-background", "none", p, "-resize", "34x34", ")", "-geometry", f"+{start_x + i*48}+679", "-composite"]
    # 3. Launcher 5x3 App Grid
    for idx, (label, p) in enumerate(launcher_icons):
        col = idx % 5
        row = idx // 5
        ix = 64 + col * 92
        iy = 290 + row * 102
        comp_cmd += ["(", "-density", "192", "-background", "none", p, "-resize", "52x52", ")", "-geometry", f"+{ix}+{iy}", "-composite"]
    # 4. Files Window Folder Grid (blue GRID OS folders!)
    folder_dir = os.path.join(BASE_DIR, "icons", "GridOS-Material-Dark" if is_dark else "GridOS-Material", "places", "scalable")
    folder_names = ["folder-home", "folder-documents", "folder-download", "folder-pictures", "folder-music", "folder-videos", "folder-cloud", "folder-development"]
    for idx, fn in enumerate(folder_names):
        col = idx % 4
        row = idx // 4
        fx = 778 + col * 100
        fy = 158 + row * 116
        comp_cmd += ["(", "-density", "192", "-background", "none", os.path.join(folder_dir, f"{fn}.svg"), "-resize", "58x58", ")", "-geometry", f"+{fx}+{fy}", "-composite"]

    comp_cmd.append(out_png)
    run(comp_cmd)
    os.unlink(overlay_svg)


def build_icon_showcase(out_png: str) -> None:
    """Render a clean contact sheet of our GRID OS Material You icons (apps, folders, mimetypes, symbolics)."""
    icon_base = os.path.join(BASE_DIR, "icons", "GridOS-Material")
    samples = [
        os.path.join(icon_base, "apps/scalable/start-here-gridos.svg"),
        os.path.join(icon_base, "apps/scalable/internet-web-browser.svg"),
        os.path.join(icon_base, "apps/scalable/org.kde.dolphin.svg"),
        os.path.join(icon_base, "apps/scalable/utilities-terminal.svg"),
        os.path.join(icon_base, "apps/scalable/systemsettings.svg"),
        os.path.join(icon_base, "apps/scalable/plasmadiscover.svg"),
        os.path.join(icon_base, "apps/scalable/accessories-calculator.svg"),
        os.path.join(icon_base, "apps/scalable/org.kde.koko.svg"),
        os.path.join(icon_base, "apps/scalable/kmail.svg"),
        os.path.join(icon_base, "apps/scalable/korganizer.svg"),
        os.path.join(icon_base, "apps/scalable/libreoffice-writer.svg"),
        os.path.join(icon_base, "apps/scalable/libreoffice-calc.svg"),
        os.path.join(icon_base, "apps/scalable/libreoffice-impress.svg"),
        os.path.join(icon_base, "apps/scalable/okular.svg"),
        os.path.join(icon_base, "apps/scalable/spectacle.svg"),
        os.path.join(icon_base, "apps/scalable/vlc.svg"),
        os.path.join(icon_base, "places/scalable/folder.svg"),
        os.path.join(icon_base, "places/scalable/folder-home.svg"),
        os.path.join(icon_base, "places/scalable/folder-download.svg"),
        os.path.join(icon_base, "places/scalable/folder-documents.svg"),
        os.path.join(icon_base, "places/scalable/folder-pictures.svg"),
        os.path.join(icon_base, "places/scalable/folder-music.svg"),
        os.path.join(icon_base, "places/scalable/folder-cloud.svg"),
        os.path.join(icon_base, "places/scalable/user-trash.svg"),
        os.path.join(icon_base, "mimetypes/scalable/application-pdf.svg"),
        os.path.join(icon_base, "mimetypes/scalable/text-x-python.svg"),
        os.path.join(icon_base, "mimetypes/scalable/application-x-archive.svg"),
        os.path.join(icon_base, "mimetypes/scalable/image-x-generic.svg"),
        os.path.join(icon_base, "mimetypes/scalable/audio-x-generic.svg"),
        os.path.join(icon_base, "mimetypes/scalable/video-x-generic.svg"),
        os.path.join(icon_base, "mimetypes/scalable/application-json.svg"),
        os.path.join(icon_base, "apps/scalable/antigravity.svg"),
    ]
    cols = 8
    rows = (len(samples) + cols - 1) // cols
    w, h = cols * 96 + 48, rows * 96 + 48
    cmd = ["magick", "-size", f"{w}x{h}", "xc:#f8fafd", "+size"]
    for idx, p in enumerate(samples):
        c = idx % cols
        r = idx // cols
        x = 32 + c * 96
        y = 32 + r * 96
        cmd += ["(", "-density", "192", "-background", "none", p, "-resize", "72x72", ")", "-geometry", f"+{x}+{y}", "-composite"]
    cmd.append(out_png)
    run(cmd)


def build_cursor_showcase(out_png: str) -> None:
    """Render a contact sheet of our compiled GRID OS Xcursor binaries on a soft split Light/Dark backdrop."""
    cur_dir = os.path.join(BASE_DIR, "cursors", "GridOS-Cursors", "cursors")
    names = ["default", "pointer", "text", "grab", "grabbing", "move", "ns-resize", "ew-resize", "nwse-resize", "wait", "progress", "not-allowed", "copy", "alias", "help", "zoom-in"]
    tmp_pngs = []
    cols = 8
    w, h = cols * 84 + 32, 2 * 84 + 32
    cmd = ["magick", "-size", f"{w}x{h}", "xc:#dbe4f0"]
    for idx, name in enumerate(names):
        tp = os.path.join(PREVIEWS_DIR, f"_cur_{name}.png")
        render_xcursor_to_png(os.path.join(cur_dir, name), tp, 48)
        tmp_pngs.append(tp)
        c = idx % cols
        r = idx // cols
        x = 28 + c * 84
        y = 28 + r * 84
        cmd += [tp, "-geometry", f"+{x}+{y}", "-composite"]
    cmd.append(out_png)
    run(cmd)
    for tp in tmp_pngs:
        os.unlink(tp)


def main() -> None:
    os.makedirs(PREVIEWS_DIR, exist_ok=True)
    light_wall = os.path.join(BASE_DIR, "wallpapers", "GridOS-Material-Day", "contents", "images", "1920x1080.png")
    dark_wall = os.path.join(BASE_DIR, "wallpapers", "GridOS-Material-Night", "contents", "images", "1920x1080.png")

    light_prev = os.path.join(PREVIEWS_DIR, "gridos_light_preview.png")
    dark_prev = os.path.join(PREVIEWS_DIR, "gridos_dark_preview.png")
    build_desktop_mockup("light", light_wall, light_prev)
    build_desktop_mockup("dark", dark_wall, dark_prev)
    build_icon_showcase(os.path.join(PREVIEWS_DIR, "icon_showcase.png"))
    build_cursor_showcase(os.path.join(PREVIEWS_DIR, "cursor_showcase.png"))

    # Populate Look-and-Feel previews + Splash previews + SDDM preview
    for variant, src_prev, lnf_id, bg_hex in [
        ("light", light_prev, "org.gridos.material.light", "#ffffff"),
        ("dark", dark_prev, "org.gridos.material.dark", "#202124"),
    ]:
        pdir = os.path.join(BASE_DIR, "plasma", "look-and-feel", lnf_id, "contents", "previews")
        os.makedirs(pdir, exist_ok=True)
        run(["magick", src_prev, "-resize", "600x338", os.path.join(pdir, "preview.png")])
        run(["magick", src_prev, "-quality", "92", os.path.join(pdir, "fullscreenpreview.jpg")])
        logo = os.path.join(BASE_DIR, "plasma", "look-and-feel", lnf_id, "contents", "splash", "images", "gridos-logo.svg")
        run([
            "magick", "-size", "600x338", f"xc:{bg_hex}",
            "(", "-background", "none", logo, "-resize", "112x112", ")", "-gravity", "center", "-composite",
            os.path.join(pdir, "splash.png"),
        ])

    # SDDM preview.png
    run(["magick", dark_wall, "-resize", "800x450", "-blur", "0x12", os.path.join(BASE_DIR, "sddm", "GridOS-Material-SDDM", "preview.png")])
    print("Generated all visual showcases, Look-and-Feel previews, splash previews, and SDDM preview.")


if __name__ == "__main__":
    main()
