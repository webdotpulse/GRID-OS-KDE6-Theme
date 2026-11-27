#!/usr/bin/env python3
"""Generate crisp PNG assets for the GRID OS Material Dark Plymouth boot splash."""
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "plymouth" / "gridos-material"
OUT.mkdir(parents=True, exist_ok=True)

LOGO_SVG = ROOT / "plasma" / "look-and-feel" / "org.gridos.material.dark" / "contents" / "splash" / "images" / "gridos-logo.svg"
ROBOTO_REG = "/usr/share/fonts/truetype/roboto/unhinted/RobotoTTF/Roboto-Regular.ttf"
ROBOTO_MED = "/usr/share/fonts/truetype/roboto/unhinted/RobotoTTF/Roboto-Medium.ttf"

def run(cmd):
    subprocess.run(cmd, check=True)

def main():
    # 1. Render crisp 128x128 GRID OS 4-color emblem
    emblem_png = OUT / "_emblem.png"
    run([
        "convert", "-background", "none", "-density", "384",
        str(LOGO_SVG), "-resize", "128x128", str(emblem_png)
    ])

    # 2. Render "grid" (#9aa0a6 Regular) + "OS" (#e8eaed Medium) wordmark
    word_grid = OUT / "_grid.png"
    word_os = OUT / "_os.png"
    wordmark = OUT / "_wordmark.png"
    run([
        "convert", "-background", "none", "-fill", "#e8eaed",
        "-font", ROBOTO_MED, "-pointsize", "38", "label:GRID ", str(word_grid)
    ])
    run([
        "convert", "-background", "none", "-fill", "#8ab4f8",
        "-font", ROBOTO_REG, "-pointsize", "38", "label:OS", str(word_os)
    ])
    run([
        "convert", "-background", "none", str(word_grid), str(word_os),
        "+append", str(wordmark)
    ])

    # 3. Compose centered logo.png (emblem + 20px gap + wordmark) as clean 8-bit PNG32
    run([
        "convert", "-background", "none", "-gravity", "center",
        str(emblem_png), "xc:none[1x20!]", str(wordmark),
        "-append", "+repage", "-depth", "8", f"PNG32:{OUT / 'logo.png'}"
    ])

    # 4. Subtitle ("Powered by KDE Plasma 6")
    run([
        "convert", "-background", "none", "-fill", "#80868b",
        "-font", ROBOTO_REG, "-pointsize", "13", "label:Powered by KDE Plasma 6",
        "+repage", "-depth", "8", f"PNG32:{OUT / 'subtitle.png'}"
    ])

    # 5. Progress bar track (240x4 rounded pill #394457)
    run([
        "convert", "-size", "240x4", "xc:none",
        "-fill", "#394457", "-draw", "roundrectangle 0,0 239,3 2,2",
        "+repage", "-depth", "8", f"PNG32:{OUT / 'bar_track.png'}"
    ])

    # 6. Sliding Grid Blue pill fill (92x4 rounded pill #8ab4f8)
    run([
        "convert", "-size", "92x4", "xc:none",
        "-fill", "#8ab4f8", "-draw", "roundrectangle 0,0 91,3 2,2",
        "+repage", "-depth", "8", f"PNG32:{OUT / 'bar_fill.png'}"
    ])

    # 7. Solid #202124 mask flanking progress track (110x8)
    run([
        "convert", "-size", "110x8", "xc:#202124",
        "+repage", "-depth", "8", f"PNG32:{OUT / 'bar_mask.png'}"
    ])

    # 8. LUKS password pill field (296x42) and white bullet dot (8x8)
    run([
        "convert", "-size", "296x42", "xc:none",
        "-fill", "#292a2d", "-stroke", "#5f6368", "-strokewidth", "1",
        "-draw", "roundrectangle 1,1 294,40 20,20",
        "+repage", "-depth", "8", f"PNG32:{OUT / 'password_field.png'}"
    ])
    run([
        "convert", "-size", "8x8", "xc:none",
        "-fill", "#e8eaed", "-draw", "circle 4,4 4,1",
        "+repage", "-depth", "8", f"PNG32:{OUT / 'password_dot.png'}"
    ])

    for tmp in (emblem_png, word_grid, word_os, wordmark):
        if tmp.exists():
            tmp.unlink()

    print("PLYMOUTH_ASSETS_OK:", sorted(p.name for p in OUT.glob("*.png")))

if __name__ == "__main__":
    main()
