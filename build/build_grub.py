#!/usr/bin/env python3
"""
Build the GRID OS Material You GRUB2 Bootloader Theme (grub/gridos-material/).
Completes the seamless visual boot chain:
  GRUB2 (#202124) -> Plymouth (#202124) -> SDDM (#202124) -> KSplash (#202124) -> Plasma 6
"""

import os
import shutil
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "grub", "gridos-material")
ICONS_DIR = os.path.join(OUT_DIR, "icons")
LOGO_SVG = os.path.join(
    ROOT,
    "plasma",
    "look-and-feel",
    "org.gridos.material.dark",
    "contents",
    "splash",
    "images",
    "gridos-logo.svg",
)


def run(cmd):
    subprocess.run(cmd, check=True)


def make_rounded_9slice(prefix, w, h, r, fill, stroke=None, stroke_w=1):
    """Render a rounded rectangle PNG and slice it into GRUB2 9-slice parts."""
    tmp = os.path.join(OUT_DIR, f"_tmp_{prefix}.png")
    stroke_args = (
        ["-stroke", stroke, "-strokewidth", str(stroke_w)] if stroke else ["-stroke", "none"]
    )
    run([
        "convert",
        "-size", f"{w}x{h}",
        "xc:none",
        "-fill", fill,
        *stroke_args,
        "-draw", f"roundrectangle {stroke_w},{stroke_w} {w - 1 - stroke_w},{h - 1 - stroke_w} {r},{r}",
        f"PNG32:{tmp}",
    ])

    cs = r + 2  # corner slice size
    mw = w - 2 * cs
    mh = h - 2 * cs
    slices = {
        "nw": (cs, cs, 0, 0),
        "n":  (mw, cs, cs, 0),
        "ne": (cs, cs, w - cs, 0),
        "w":  (cs, mh, 0, cs),
        "c":  (mw, mh, cs, cs),
        "e":  (cs, mh, w - cs, cs),
        "sw": (cs, cs, 0, h - cs),
        "s":  (mw, cs, cs, h - cs),
        "se": (cs, cs, w - cs, h - cs),
    }
    for name, (sw, sh, sx, sy) in slices.items():
        run([
            "convert", tmp,
            "-crop", f"{sw}x{sh}+{sx}+{sy}", "+repage",
            f"PNG32:{os.path.join(OUT_DIR, f'{prefix}_{name}.png')}",
        ])
    os.remove(tmp)


def make_os_icon(name, bg_hex, glyph_svg):
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">
  <rect x="2" y="2" width="28" height="28" rx="14" fill="{bg_hex}"/>
  {glyph_svg}
</svg>"""
    svg_path = os.path.join(ICONS_DIR, f"_{name}.svg")
    png_path = os.path.join(ICONS_DIR, f"{name}.png")
    with open(svg_path, "w", encoding="utf-8") as f:
        f.write(svg)
    run(["convert", "-background", "none", svg_path, "-resize", "28x28", f"PNG32:{png_path}"])
    os.remove(svg_path)


def build_fonts():
    mkfont = shutil.which("grub-mkfont") or shutil.which("grub2-mkfont")
    if not mkfont:
        print("Warning: grub-mkfont not found; skipping .pf2 font compilation.")
        return

    candidates = [
        "/usr/share/fonts/truetype/roboto/unhinted/RobotoTTF/Roboto-Regular.ttf",
        "/usr/share/fonts/truetype/roboto/Roboto-Regular.ttf",
        "/usr/share/fonts/TTF/Roboto-Regular.ttf",
        "/usr/share/fonts/google-roboto/Roboto-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    ]
    bold_candidates = [
        "/usr/share/fonts/truetype/roboto/unhinted/RobotoTTF/Roboto-Medium.ttf",
        "/usr/share/fonts/truetype/roboto/Roboto-Bold.ttf",
        "/usr/share/fonts/TTF/Roboto-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    ]
    reg_ttf = next((p for p in candidates if os.path.isfile(p)), None)
    bold_ttf = next((p for p in bold_candidates if os.path.isfile(p)), reg_ttf)

    if reg_ttf:
        run([mkfont, "-s", "16", "-n", "GridOS Regular 16", "-o", os.path.join(OUT_DIR, "gridos_regular_16.pf2"), reg_ttf])
        run([mkfont, "-s", "13", "-n", "GridOS Regular 13", "-o", os.path.join(OUT_DIR, "gridos_regular_13.pf2"), reg_ttf])
    if bold_ttf:
        run([mkfont, "-s", "18", "-n", "GridOS Bold 18", "-o", os.path.join(OUT_DIR, "gridos_bold_18.pf2"), bold_ttf])


def main():
    if os.path.exists(OUT_DIR):
        shutil.rmtree(OUT_DIR)
    os.makedirs(ICONS_DIR, exist_ok=True)

    # 1. Header Logo (72x72 GRID OS emblem)
    run([
        "convert", "-background", "none",
        LOGO_SVG, "-resize", "72x72",
        f"PNG32:{os.path.join(OUT_DIR, 'logo.png')}",
    ])

    # 2. Boot Menu Card 9-slice (#282a2e surface, subtle #3c4043 hairline border, r=18)
    make_rounded_9slice("menu", 120, 120, 18, "#282a2e", "#3c4043", 1)

    # 3. Selected Boot Item Pill 9-slice (Grid Blue tonal container #004a77 + #8ab4f8 rim, r=16)
    make_rounded_9slice("select", 120, 44, 16, "#004a77", "#8ab4f8", 1)

    # 4. Terminal Box 9-slice (#18191c surface)
    make_rounded_9slice("terminal", 120, 120, 14, "#18191c", "#3c4043", 1)

    # 5. Material 3 OS Class Icons
    grid_glyph = (
        '<rect x="9" y="9" width="6" height="6" rx="2" fill="#ffffff"/>'
        '<rect x="17" y="9" width="6" height="6" rx="2" fill="#ffffff" fill-opacity="0.8"/>'
        '<rect x="9" y="17" width="6" height="6" rx="2" fill="#ffffff" fill-opacity="0.8"/>'
        '<rect x="17" y="17" width="6" height="6" rx="2" fill="#ffffff"/>'
    )
    linux_glyph = '<circle cx="16" cy="13" r="4.5" fill="#ffffff"/><path d="M9.5 23 C10.5 18.5 21.5 18.5 22.5 23 Z" fill="#ffffff"/>'
    win_glyph = (
        '<rect x="9" y="9" width="6" height="6" rx="1" fill="#ffffff"/>'
        '<rect x="17" y="9" width="6" height="6" rx="1" fill="#ffffff"/>'
        '<rect x="9" y="17" width="6" height="6" rx="1" fill="#ffffff"/>'
        '<rect x="17" y="17" width="6" height="6" rx="1" fill="#ffffff"/>'
    )
    gear_glyph = '<circle cx="16" cy="16" r="6" fill="none" stroke="#ffffff" stroke-width="2.6"/><circle cx="16" cy="16" r="2.2" fill="#ffffff"/>'
    shield_glyph = '<path d="M16 8 L23 11 V16.5 C23 20.5 19.8 23.4 16 24.5 C12.2 23.4 9 20.5 9 16.5 V11 Z" fill="#ffffff"/>'
    power_glyph = '<path d="M12.2 12.2 A5.8 5.8 0 1 0 19.8 12.2" fill="none" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round"/><line x1="16" y1="9" x2="16" y2="15.5" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round"/>'
    restart_glyph = '<path d="M21 16 A5 5 0 1 1 19.5 12.4" fill="none" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round"/><polygon points="21,8.5 22,13.5 17,12.8" fill="#ffffff"/>'

    icon_specs = [
        ("debian",   "#d93025", grid_glyph),
        ("gnu-linux","#1a73e8", grid_glyph),
        ("linux",    "#1a73e8", linux_glyph),
        ("ubuntu",   "#e37400", grid_glyph),
        ("fedora",   "#1a73e8", grid_glyph),
        ("arch",     "#0077b6", grid_glyph),
        ("opensuse", "#1e8e3e", grid_glyph),
        ("windows",  "#1a73e8", win_glyph),
        ("efi",      "#5f6368", gear_glyph),
        ("recovery", "#c26401", shield_glyph),
        ("shutdown", "#d93025", power_glyph),
        ("restart",  "#1e8e3e", restart_glyph),
    ]
    for name, bg, glyph in icon_specs:
        make_os_icon(name, bg, glyph)

    # 6. Fonts
    build_fonts()

    # 7. GRUB2 theme.txt
    theme_txt = """# GRID OS Material You GRUB2 Theme
# Designed for seamless handoff into Plymouth (gridos-material) & SDDM (GridOS-Material-SDDM)

title-text: ""
desktop-color: "#202124"
terminal-font: "GridOS Regular 13"
terminal-box: "terminal_*.png"
terminal-left: "12%"
terminal-top: "14%"
terminal-width: "76%"
terminal-height: "70%"
terminal-border: "8"

# Centered GRID OS Emblem
+ image {
    left = 50%-36
    top = 13%
    width = 72
    height = 72
    file = "logo.png"
}

# GRID OS Brand Header
+ label {
    left = 0
    top = 13%+88
    width = 100%
    align = "center"
    text = "GRID OS"
    font = "GridOS Bold 18"
    color = "#e8eaed"
}

# Material 3 Rounded Boot Menu Card
+ boot_menu {
    left = 50%-280
    top = 30%
    width = 560
    height = 42%
    item_font = "GridOS Regular 16"
    item_color = "#bdc1c6"
    selected_item_font = "GridOS Bold 18"
    selected_item_color = "#c2e7ff"
    item_height = 44
    item_padding = 12
    item_spacing = 8
    icon_width = 28
    icon_height = 28
    item_icon_space = 14
    menu_pixmap_style = "menu_*.png"
    selected_item_pixmap_style = "select_*.png"
}

# Material 3 Auto-Boot Countdown Pill
+ progress_bar {
    id = "__timeout__"
    left = 50%-180
    top = 77%
    width = 360
    height = 24
    font = "GridOS Regular 13"
    text_color = "#9aa0a6"
    fg_color = "#8ab4f8"
    bg_color = "#394457"
    border_color = "#394457"
    text = "@TIMEOUT_NOTIFICATION_SHORT@"
}

# Bottom Keyboard Navigation Hints
+ label {
    left = 0
    top = 86%
    width = 100%
    align = "center"
    text = "Up/Down Select   |   Enter Boot   |   E Edit   |   C Console"
    font = "GridOS Regular 13"
    color = "#80868b"
}
"""
    with open(os.path.join(OUT_DIR, "theme.txt"), "w", encoding="utf-8") as f:
        f.write(theme_txt)

    print(f"Built GRUB2 theme in {OUT_DIR}")


if __name__ == "__main__":
    main()
