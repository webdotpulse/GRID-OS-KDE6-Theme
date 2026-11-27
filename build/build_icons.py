#!/usr/bin/env python3
"""Generate the GRID OS Material You Icon Theme Suite (Light & Dark) for KDE Plasma 6.

Builds two complete Freedesktop + KDE Plasma 6 icon themes:
  - GridOS-Material       (inherits breeze, hicolor)
  - GridOS-Material-Dark  (inherits breeze-dark, GridOS-Material, hicolor)

Includes:
  - 75+ bespoke GRID OS Adaptive Circular App Icons + 240+ desktop/app symlinks
  - 25+ authentic GRID OS Grid Blue Material Folders & Places
  - 28+ Cloud Drive / Material You Mimetype document cards + symlinks
  - 26+ Material You System Settings / Preferences circular badges
  - 45+ Material Rounded Symbolic Status, Action, Device & Category icons
    with KDE `ColorScheme-Text` dynamic recoloring!
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import icon_extensions as ext

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICONS_DIR = os.path.join(BASE_DIR, "icons")

LIGHT_THEME = os.path.join(ICONS_DIR, "GridOS-Material")
DARK_THEME = os.path.join(ICONS_DIR, "GridOS-Material-Dark")


def write_svg(path: str, content: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.islink(path):
        os.unlink(path)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def make_symlinks(directory: str, mapping: dict[str, list[str]]) -> int:
    count = 0
    for target_stem, aliases in mapping.items():
        target = f"{target_stem}.svg"
        if not os.path.exists(os.path.join(directory, target)):
            continue
        for alias in aliases:
            if alias == target_stem:
                continue
            lp = os.path.join(directory, f"{alias}.svg")
            if os.path.lexists(lp):
                os.unlink(lp)
            os.symlink(target, lp)
            count += 1
    return count


# ---------------------------------------------------------------------------
# Adaptive Circular App Badge Builder (48x48 GRID OS Material You Aesthetic)
# ---------------------------------------------------------------------------

def circle_badge(bg_top: str, bg_bot: str, inner_svg: str, uid: str, border_col: str = "#ffffff", border_op: str = "0.24", extra_defs: str = "") -> str:
    """Authentic Material You flat adaptive circular badge with crisp elevation shadow & tactile rim."""
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48">
  <!-- Soft GRID OS elevation shadow -->
  <circle cx="24" cy="25.2" r="21" fill="#000000" fill-opacity="0.14"/>
  <!-- Adaptive circular badge (pure Material You surface) -->
  <circle cx="24" cy="24" r="21" fill="{bg_top}"/>
  <!-- Subtle tactile lower-half tonal depth -->
  <path d="M 3,24 A 21,21 0 0,0 45,24 Z" fill="{bg_bot}" fill-opacity="0.28"/>
  <!-- Crisp optical rim -->
  <circle cx="24" cy="24" r="20.5" fill="none" stroke="{border_col}" stroke-opacity="{border_op}" stroke-width="1"/>
{inner_svg}
</svg>
'''


def white_circle_badge(inner_svg: str, uid: str, extra_defs: str = "") -> str:
    return circle_badge("#ffffff", "#e8eaed", inner_svg, uid, border_col="#dadce0", border_op="0.90", extra_defs=extra_defs)


# ---------------------------------------------------------------------------
# Bespoke GRID OS App Icons
# ---------------------------------------------------------------------------

def build_app_icons(apps_dir: str) -> int:
    icons: dict[str, str] = {}

    # 1. GRID OS Launcher Button (geometric 2x2 Material You GRID emblem)
    icons["start-here-gridos"] = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48">
  <circle cx="24" cy="25" r="20" fill="#000000" fill-opacity="0.14"/>
  <circle cx="24" cy="24" r="20" fill="#202124" stroke="#8ab4f8" stroke-opacity="0.35" stroke-width="1.2"/>
  <rect x="13" y="13" width="10" height="10" rx="3" fill="#8ab4f8"/>
  <rect x="25" y="13" width="10" height="10" rx="3" fill="#35383f" stroke="#8ab4f8" stroke-opacity="0.55" stroke-width="1"/>
  <rect x="13" y="25" width="10" height="10" rx="3" fill="#35383f" stroke="#8ab4f8" stroke-opacity="0.45" stroke-width="1"/>
  <rect x="25" y="25" width="10" height="10" rx="3" fill="#4285f4"/>
  <circle cx="30" cy="30" r="2.2" fill="#ffffff"/>
</svg>
'''

    # 2. Neutral Material You Web Browser (globe & compass needle)
    icons["internet-web-browser"] = circle_badge("#4285f4", "#1a73e8", '''  <circle cx="24" cy="24" r="12.5" fill="none" stroke="#ffffff" stroke-width="2"/>
  <ellipse cx="24" cy="24" rx="6.2" ry="12.5" fill="none" stroke="#d2e3fc" stroke-width="1.5"/>
  <line x1="12" y1="24" x2="36" y2="24" stroke="#d2e3fc" stroke-width="1.5"/>
  <polygon points="28.5,19.5 25.5,25.5 19.5,28.5 22.5,22.5" fill="#ffffff"/>
  <circle cx="24" cy="24" r="1.6" fill="#1a73e8"/>''', "browser")

    # 3. GRID OS Files (Dolphin / File Manager) - Iconic Blue badge + white folder
    icons["org.kde.dolphin"] = circle_badge("#4285f4", "#1a73e8", '''  <path d="M 13,17.5 C 13,15.8 14.3,14.5 16,14.5 L 21.5,14.5 L 24,17 L 32,17 C 33.7,17 35,18.3 35,20 L 35,31 C 35,32.7 33.7,34 32,34 L 16,34 C 14.3,34 13,32.7 13,31 Z" fill="#ffffff"/>
  <rect x="15.5" y="19.5" width="17" height="2" rx="1" fill="#d3e3fd"/>''', "files")

    # 4. GRID OS Terminal (Konsole)
    icons["utilities-terminal"] = circle_badge("#303134", "#1b1c1f", '''  <path d="M 14.5,18 L 21,24 L 14.5,30" fill="none" stroke="#81c995" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
  <line x1="23.5" y1="30" x2="33.5" y2="30" stroke="#e8eaed" stroke-width="3" stroke-linecap="round"/>''', "term")

    # 6. GRID OS Settings (System Settings) - Blue circular badge + crisp Material gear
    gear_pts = []
    for i in range(16):
        ang = math.radians(i * 22.5 - 90)
        r = 12.2 if i % 2 == 0 else 9.2
        gear_pts.append(f"{24 + r * math.cos(ang):.2f},{24 + r * math.sin(ang):.2f}")
    icons["systemsettings"] = circle_badge("#4285f4", "#1967d2", f'''  <polygon points="{' '.join(gear_pts)}" fill="#ffffff" stroke="#ffffff" stroke-width="1.6" stroke-linejoin="round"/>
  <circle cx="24" cy="24" r="4.6" fill="#1a73e8"/>''', "settings")

    # 7. Neutral Material You Software Center / App Store (Discover)
    icons["plasmadiscover"] = circle_badge("#546e7a", "#37474f", '''  <!-- Neutral minimalist software tote handle -->
  <path d="M 19,18.5 L 19,15.8 A 5,5 0 0,1 29,15.8 L 29,18.5" fill="none" stroke="#e8eaed" stroke-width="2.4" stroke-linecap="round"/>
  <!-- Clean white software bag body -->
  <path d="M 14.2,18.5 L 33.8,18.5 L 32.8,33.2 C 32.7,34.8 31.4,36 29.8,36 L 18.2,36 C 16.6,36 15.3,34.8 15.2,33.2 Z" fill="#ffffff"/>
  <!-- Minimal neutral install arrow glyph -->
  <path d="M 24,22.2 L 24,29.6 M 20.6,26.6 L 24,30.1 L 27.4,26.6" fill="none" stroke="#455a64" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"/>
  <line x1="20.2" y1="32.6" x2="27.8" y2="32.6" stroke="#78909c" stroke-width="2" stroke-linecap="round"/>''', "store")

    # 8. GRID OS Calculator
    icons["accessories-calculator"] = circle_badge("#4285f4", "#1a73e8", '''  <rect x="13" y="13" width="22" height="22" rx="4" fill="#ffffff" fill-opacity="0.16"/>
  <!-- + top-left -->
  <path d="M 18.5,15.5 L 18.5,21.5 M 15.5,18.5 L 21.5,18.5" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round"/>
  <!-- - top-right -->
  <line x1="26.5" y1="18.5" x2="32.5" y2="18.5" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round"/>
  <!-- x bottom-left -->
  <path d="M 16.2,27.2 L 20.8,31.8 M 20.8,27.2 L 16.2,31.8" stroke="#ffffff" stroke-width="2.1" stroke-linecap="round"/>
  <!-- = bottom-right (teal/mint accent pill) -->
  <circle cx="29.5" cy="29.5" r="5.2" fill="#34a853"/>
  <path d="M 27,28.2 L 32,28.2 M 27,30.8 L 32,30.8" stroke="#ffffff" stroke-width="2" stroke-linecap="round"/>''', "calc")

    # 9. GRID OS Text Editor / Notes (Kate / KWrite)
    icons["kate"] = circle_badge("#4285f4", "#1967d2", '''  <rect x="15" y="13" width="18" height="22" rx="3" fill="#ffffff"/>
  <rect x="18.5" y="17.5" width="11" height="2.2" rx="1.1" fill="#1a73e8"/>
  <rect x="18.5" y="22.5" width="11" height="2.2" rx="1.1" fill="#5f6368"/>
  <rect x="18.5" y="27.5" width="7.5" height="2.2" rx="1.1" fill="#9aa0a6"/>''', "kate")

    icons["kwrite"] = circle_badge("#fbbc04", "#f29900", '''  <rect x="15" y="13" width="18" height="22" rx="3" fill="#ffffff"/>
  <rect x="18.5" y="17.5" width="11" height="2.2" rx="1.1" fill="#f29900"/>
  <rect x="18.5" y="22.5" width="11" height="2.2" rx="1.1" fill="#5f6368"/>
  <rect x="18.5" y="27.5" width="8" height="2.2" rx="1.1" fill="#9aa0a6"/>''', "kwrite")

    # 10. Okular / PDF Viewer
    icons["okular"] = circle_badge("#ea4335", "#c5221f", '''  <rect x="15" y="12.5" width="18" height="23" rx="3" fill="#ffffff"/>
  <path d="M 19,27 C 21,21 25,18 28.5,19.5 C 30.5,20.5 29.5,24.5 25,25.5 C 21,26.3 18.5,28 19,29.5" fill="none" stroke="#d93025" stroke-width="2.4" stroke-linecap="round"/>
  <rect x="18.5" y="16" width="6" height="2" rx="1" fill="#f28b82"/>''', "okular")

    # 11. Gallery / Photos (Koko / Gwenview) - Clean Material You Landscape Frame
    icons["org.kde.koko"] = circle_badge("#26a69a", "#00897b", '''  <rect x="13" y="14" width="22" height="20" rx="3.5" fill="#ffffff"/>
  <path d="M 15,31.5 L 21.5,23.5 L 26,28.5 L 29,25.2 L 33,31.5 Z" fill="#00897b"/>
  <circle cx="29.5" cy="19.5" r="2.4" fill="#ffb300"/>''', "koko")

    # 12. Screen Capture / Spectacle
    icons["spectacle"] = circle_badge("#00acc1", "#00838f", '''  <path d="M 14,19 L 14,15.5 C 14,14.7 14.7,14 15.5,14 L 19,14 M 29,14 L 32.5,14 C 33.3,14 34,14.7 34,15.5 L 34,19 M 34,29 L 34,32.5 C 34,33.3 33.3,34 32.5,34 L 29,34 M 19,34 L 15.5,34 C 14.7,34 14,33.3 14,32.5 L 14,29" fill="none" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round"/>
  <circle cx="24" cy="24" r="5" fill="#ffffff"/>
  <circle cx="24" cy="24" r="2.2" fill="#00838f"/>''', "spectacle")

    # 13. Video Player (VLC / Dragon / Media)
    icons["vlc"] = circle_badge("#ff7043", "#e64a19", '''  <path d="M 20,16.5 L 32.5,24 L 20,31.5 Z" fill="#ffffff" stroke="#ffffff" stroke-width="2.5" stroke-linejoin="round"/>''', "vlc")

    icons["dragonplayer"] = circle_badge("#ef5350", "#c62828", '''  <rect x="13" y="15.5" width="22" height="17" rx="3.5" fill="#ffffff" fill-opacity="0.22"/>
  <path d="M 21,18.5 L 30.5,24 L 21,29.5 Z" fill="#ffffff" stroke="#ffffff" stroke-width="2" stroke-linejoin="round"/>''', "dragon")

    # 14. Music (JuK / Elisa / Spotify-style)
    icons["juk"] = circle_badge("#ec407a", "#c2185b", '''  <path d="M 21,30 L 21,16.5 L 32,14.5 L 32,27.5" fill="none" stroke="#ffffff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="18.2" cy="30.5" r="3.4" fill="#ffffff"/>
  <circle cx="29.2" cy="28" r="3.4" fill="#ffffff"/>''', "juk")

    icons["spotify"] = circle_badge("#34a853", "#1e8e3e", '''  <path d="M 15.5,19.5 C 21,17.8 27.5,18.2 32.5,20.8" fill="none" stroke="#ffffff" stroke-width="2.6" stroke-linecap="round"/>
  <path d="M 17,24.2 C 21.5,22.8 26.8,23.2 31,25.4" fill="none" stroke="#ffffff" stroke-width="2.3" stroke-linecap="round"/>
  <path d="M 18.5,28.8 C 22,27.8 26,28.1 29.5,29.8" fill="none" stroke="#ffffff" stroke-width="2.0" stroke-linecap="round"/>''', "spotify")

    # 15. Mail (KMail / Kontact / Thunderbird) - Clean Material You Envelope
    icons["kmail"] = circle_badge("#4285f4", "#1a73e8", '''  <rect x="12.5" y="15.5" width="23" height="17" rx="3.2" fill="#ffffff"/>
  <path d="M 13.8,17.5 L 24,25.2 L 34.2,17.5" fill="none" stroke="#1a73e8" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M 13.8,30.5 L 20.5,24.8 M 34.2,30.5 L 27.5,24.8" fill="none" stroke="#a8c7fa" stroke-width="1.8" stroke-linecap="round"/>''', "mail")

    # 16. Calendar (KOrganizer)
    icons["korganizer"] = white_circle_badge('''  <rect x="13" y="13" width="22" height="22" rx="4" fill="#ffffff" stroke="#dadce0" stroke-width="1.2"/>
  <path d="M 13,17 C 13,14.8 14.8,13 17,13 L 31,13 C 33.2,13 35,14.8 35,17 L 35,19.5 L 13,19.5 Z" fill="#1a73e8"/>
  <text x="24" y="31.5" text-anchor="middle" font-family="Noto Sans, sans-serif" font-weight="700" font-size="11.5" fill="#202124">26</text>''', "cal")

    # 17. Contacts / Kontact
    icons["org.kde.kontact"] = circle_badge("#4285f4", "#1967d2", '''  <circle cx="24" cy="18.5" r="4.8" fill="#ffffff"/>
  <path d="M 14.5,33 C 14.5,27.8 18.8,25 24,25 C 29.2,25 33.5,27.8 33.5,33" fill="#ffffff"/>''', "contacts")

    # 18. LibreOffice Suite styled as Grid Workspace Docs/Sheets/Slides/Drawings/Math!
    icons["libreoffice-writer"] = circle_badge("#4285f4", "#1a73e8", '''  <rect x="15" y="12.5" width="18" height="23" rx="2.8" fill="#ffffff"/>
  <rect x="18.5" y="17.5" width="11" height="2" rx="1" fill="#4285f4"/>
  <rect x="18.5" y="21.5" width="11" height="2" rx="1" fill="#4285f4"/>
  <rect x="18.5" y="25.5" width="11" height="2" rx="1" fill="#4285f4"/>
  <rect x="18.5" y="29.5" width="7" height="2" rx="1" fill="#4285f4"/>''', "docs")

    icons["libreoffice-calc"] = circle_badge("#34a853", "#1e8e3e", '''  <rect x="14.5" y="13" width="19" height="22" rx="2.8" fill="#ffffff"/>
  <rect x="17.5" y="17" width="13" height="14" rx="1" fill="none" stroke="#1e8e3e" stroke-width="1.8"/>
  <line x1="17.5" y1="21.5" x2="30.5" y2="21.5" stroke="#1e8e3e" stroke-width="1.6"/>
  <line x1="17.5" y1="26.2" x2="30.5" y2="26.2" stroke="#1e8e3e" stroke-width="1.6"/>
  <line x1="23.5" y1="17" x2="23.5" y2="31" stroke="#1e8e3e" stroke-width="1.6"/>''', "sheets")

    icons["libreoffice-impress"] = circle_badge("#fbbc04", "#f29900", '''  <rect x="14.5" y="13" width="19" height="22" rx="2.8" fill="#ffffff"/>
  <rect x="17.5" y="18" width="13" height="9.5" rx="1.5" fill="#fbbc04"/>
  <rect x="17.5" y="29.5" width="8.5" height="2" rx="1" fill="#f29900"/>''', "slides")

    icons["libreoffice-draw"] = circle_badge("#ea4335", "#c5221f", '''  <circle cx="21" cy="21" r="6" fill="#ffffff"/>
  <rect x="22" y="22" width="10.5" height="10.5" rx="2" fill="#fad2cf" fill-opacity="0.92"/>''', "draw")

    icons["libreoffice-math"] = circle_badge("#5c6bc0", "#3949ab", '''  <path d="M 15,25 L 18.5,25 L 21,31 L 25,16.5 L 33,16.5" fill="none" stroke="#ffffff" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M 27,22 L 32.5,29 M 32.5,22 L 27,29" stroke="#c5cae9" stroke-width="2.2" stroke-linecap="round"/>''', "math")

    icons["libreoffice-startcenter"] = white_circle_badge('''  <rect x="14" y="14" width="9" height="9" rx="2.2" fill="#4285f4"/>
  <rect x="25" y="14" width="9" height="9" rx="2.2" fill="#34a853"/>
  <rect x="14" y="25" width="9" height="9" rx="2.2" fill="#fbbc04"/>
  <rect x="25" y="25" width="9" height="9" rx="2.2" fill="#ea4335"/>''', "office")

    # 19. Archive Manager (Ark)
    icons["ark"] = circle_badge("#ffa726", "#ef6c00", '''  <rect x="15" y="13" width="18" height="22" rx="3" fill="#ffffff"/>
  <rect x="22.5" y="13" width="3" height="12" fill="#ef6c00"/>
  <rect x="21" y="24.5" width="6" height="4.5" rx="1.2" fill="#ef6c00"/>
  <rect x="23" y="25.8" width="2" height="2" rx="0.5" fill="#ffffff"/>''', "ark")

    # 20. GRID OS Diagnostics / System Monitor
    icons["utilities-system-monitor"] = circle_badge("#00bfa5", "#00897b", '''  <path d="M 11,25 L 17,25 L 20.5,16.5 L 25.5,31.5 L 29.5,22 L 32,25 L 37,25" fill="none" stroke="#ffffff" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>''', "sysmon")

    # 21. Filelight / Storage Analyzer
    icons["filelight"] = white_circle_badge('''  <circle cx="24" cy="24" r="11.5" fill="none" stroke="#4285f4" stroke-width="5.5" stroke-dasharray="30 45"/>
  <circle cx="24" cy="24" r="11.5" fill="none" stroke="#34a853" stroke-width="5.5" stroke-dasharray="18 57" stroke-dashoffset="-32"/>
  <circle cx="24" cy="24" r="11.5" fill="none" stroke="#fbbc04" stroke-width="5.5" stroke-dasharray="14 61" stroke-dashoffset="-52"/>
  <circle cx="24" cy="24" r="11.5" fill="none" stroke="#ea4335" stroke-width="5.5" stroke-dasharray="8 67" stroke-dashoffset="-68"/>''', "filelight")

    # 22. Partition Manager / Disks
    icons["partitionmanager"] = circle_badge("#546e7a", "#37474f", '''  <rect x="15" y="13" width="18" height="22" rx="3" fill="#ffffff"/>
  <circle cx="24" cy="22" r="5.5" fill="none" stroke="#1a73e8" stroke-width="2.6"/>
  <circle cx="24" cy="22" r="1.8" fill="#37474f"/>
  <rect x="18" y="30" width="12" height="2" rx="1" fill="#90a4ae"/>''', "disks")

    # 23. Security / Wallet / Passwords
    icons["kwalletmanager"] = circle_badge("#34a853", "#1e8e3e", '''  <path d="M 24,12.5 L 33.5,16.5 L 33.5,24 C 33.5,29.8 29.3,34.4 24,36 C 18.7,34.4 14.5,29.8 14.5,24 L 14.5,16.5 Z" fill="#ffffff"/>
  <circle cx="24" cy="22.5" r="2.6" fill="#1e8e3e"/>
  <rect x="22.8" y="24.5" width="2.4" height="4.8" rx="1" fill="#1e8e3e"/>''', "wallet")

    # 24. Messaging: Signal, Telegram, Discord, Element
    icons["signal-desktop"] = circle_badge("#3a76f0", "#2557d6", '''  <circle cx="24" cy="24" r="10.5" fill="#ffffff"/>
  <path d="M 15.5,31.5 L 17.5,26.5 L 22,29.5 Z" fill="#ffffff"/>
  <circle cx="24" cy="24" r="13.5" fill="none" stroke="#ffffff" stroke-width="1.7" stroke-dasharray="4 3"/>''', "signal")

    icons["telegram"] = circle_badge("#29b6f6", "#0288d1", '''  <path d="M 12.5,23.8 L 33.5,15.5 L 29.5,32.5 L 23.2,27.8 L 19.5,30.5 L 20,25.6 L 29.5,18.8 L 17.5,24.8 Z" fill="#ffffff"/>''', "telegram")

    icons["discord"] = circle_badge("#5865f2", "#4752c4", '''  <rect x="13" y="16" width="22" height="16" rx="6" fill="#ffffff"/>
  <circle cx="19.5" cy="24" r="2.4" fill="#5865f2"/>
  <circle cx="28.5" cy="24" r="2.4" fill="#5865f2"/>''', "discord")

    # 25. Developer & AI IDEs (Antigravity, VSCode, Vim)
    icons["antigravity"] = circle_badge("#1a73e8", "#0d47a1", '''  <path d="M 24,13 L 34,33 L 28.8,33 L 24,23 L 19.2,33 L 14,33 Z" fill="#ffffff"/>
  <circle cx="24" cy="29.5" r="2.6" fill="#8ab4f8"/>''', "antigravity")

    icons["code"] = circle_badge("#1e88e5", "#1565c0", '''  <path d="M 19,17.5 L 13,24 L 19,30.5 M 29,17.5 L 35,24 L 29,30.5 M 25.5,16 L 22.5,32" fill="none" stroke="#ffffff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>''', "vscode")

    icons["gvim"] = circle_badge("#34a853", "#1b5e20", '''  <path d="M 14.5,16 L 24,33 L 33.5,16" fill="none" stroke="#ffffff" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>''', "vim")

    # 26. Cloud Sync / Cloud Drive (Insync / Folder Remote)
    icons["insync"] = white_circle_badge('''  <path d="M 19.5,14 L 28.5,14 L 35.5,26.5 L 26.5,26.5 Z" fill="#fbbc04"/>
  <path d="M 19.5,14 L 12.5,26.5 L 17,34 L 24,21.5 Z" fill="#34a853"/>
  <path d="M 17,34 L 31,34 L 35.5,26.5 L 21.5,26.5 Z" fill="#4285f4"/>''', "drive")

    # 27. Firefox & Alternate Browsers
    icons["firefox"] = circle_badge("#ff7043", "#d84315", '''  <circle cx="24" cy="24" r="10.5" fill="#1a73e8"/>
  <path d="M 24,13.5 A 10.5,10.5 0 1,0 34.5,24 C 34.5,19 30.5,16.5 27.5,17.5 C 29,20 27.5,24 24,24 C 20.5,24 19,20 21,16.5 Z" fill="#ffca28"/>''', "firefox")

    # 28. Search / KRunner / KFind
    icons["krunner"] = circle_badge("#4285f4", "#1a73e8", '''  <circle cx="22" cy="22" r="7.5" fill="none" stroke="#ffffff" stroke-width="3"/>
  <line x1="27.5" y1="27.5" x2="34" y2="34" stroke="#ffffff" stroke-width="3.2" stroke-linecap="round"/>''', "search")

    # 29. Klipper / Clipboard
    icons["klipper"] = circle_badge("#5c6bc0", "#3949ab", '''  <rect x="15" y="15" width="18" height="20.5" rx="3" fill="#ffffff"/>
  <rect x="19.5" y="12.5" width="9" height="4.5" rx="1.8" fill="#c5cae9"/>
  <rect x="18.5" y="21.5" width="11" height="2" rx="1" fill="#5c6bc0"/>
  <rect x="18.5" y="26.5" width="8" height="2" rx="1" fill="#9fa8da"/>''', "klipper")

    # 30. Font Viewer / KFontView
    icons["kfontview"] = circle_badge("#7e57c2", "#512da8", '''  <text x="24" y="31" text-anchor="middle" font-family="Noto Sans, sans-serif" font-weight="700" font-size="20" fill="#ffffff">Aa</text>''', "fonts")

    # 31. Magnifier / Accessibility
    icons["kmag"] = circle_badge("#26a69a", "#00796b", '''  <circle cx="22" cy="22" r="7.5" fill="none" stroke="#ffffff" stroke-width="2.6"/>
  <path d="M 19,22 L 25,22 M 22,19 L 22,25" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round"/>
  <line x1="27.5" y1="27.5" x2="33.5" y2="33.5" stroke="#ffffff" stroke-width="3" stroke-linecap="round"/>''', "kmag")

    # 32. Phone Hub / KDE Connect / Smartphone
    icons["smartphone"] = circle_badge("#4285f4", "#1565c0", '''  <rect x="17" y="12" width="14" height="24" rx="2.8" fill="#ffffff"/>
  <rect x="19" y="15.5" width="10" height="16" rx="1" fill="#d3e3fd"/>
  <circle cx="24" cy="33.8" r="1.2" fill="#1a73e8"/>''', "phone")

    # 33. Printer / Print Manager
    icons["printer"] = circle_badge("#78909c", "#455a64", '''  <rect x="17.5" y="13" width="13" height="7" rx="1.5" fill="#e8eaed"/>
  <rect x="13" y="19" width="22" height="11" rx="2.8" fill="#ffffff"/>
  <rect x="17.5" y="25.5" width="13" height="9" rx="1.5" fill="#d3e3fd"/>
  <circle cx="31" cy="22.5" r="1.4" fill="#34a853"/>''', "printer")

    # 34. Torrent / Downloads
    icons["ktorrent"] = circle_badge("#29b6f6", "#0277bd", '''  <line x1="24" y1="14" x2="24" y2="27.5" stroke="#ffffff" stroke-width="3" stroke-linecap="round"/>
  <path d="M 17.5,22 L 24,28.8 L 30.5,22" fill="none" stroke="#ffffff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
  <line x1="15.5" y1="33" x2="32.5" y2="33" stroke="#ffffff" stroke-width="2.8" stroke-linecap="round"/>''', "download")

    # 35. Backup / Kup
    icons["kup"] = circle_badge("#26a69a", "#00695c", '''  <path d="M 16,24 A 8,8 0 1,1 24,32" fill="none" stroke="#ffffff" stroke-width="2.8" stroke-linecap="round"/>
  <path d="M 13.5,22.5 L 16,25.5 L 19,22.5" fill="none" stroke="#ffffff" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M 24,19.5 L 24,24.5 L 27.5,26.5" fill="none" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>''', "backup")

    # 36. Help / Docs
    icons["help-browser"] = circle_badge("#4285f4", "#1a73e8", '''  <path d="M 19.5,19.2 C 19.5,16.5 21.6,14.8 24.2,14.8 C 26.8,14.8 28.8,16.4 28.8,18.8 C 28.8,20.8 27.4,22 25.5,23.2 C 24.3,24 24,24.9 24,26.5" fill="none" stroke="#ffffff" stroke-width="2.8" stroke-linecap="round"/>
  <circle cx="24" cy="31.5" r="2" fill="#ffffff"/>''', "help")

    # 37. Games / Controller (Steam, 0AD, SuperTuxKart, etc.)
    icons["applications-games"] = circle_badge("#34a853", "#1e8e3e", '''  <rect x="12.5" y="17.5" width="23" height="13" rx="6.5" fill="#ffffff"/>
  <path d="M 18.5,21.5 L 18.5,26.5 M 16,24 L 21,24" stroke="#1e8e3e" stroke-width="2" stroke-linecap="round"/>
  <circle cx="29" cy="22.3" r="1.4" fill="#ea4335"/>
  <circle cx="31.5" cy="25" r="1.4" fill="#4285f4"/>''', "games")

    # 38. Graphics / Design (GIMP, Inkscape, Blender, ImageMagick)
    icons["gimp"] = circle_badge("#ab47bc", "#7b1fa2", '''  <path d="M 15,31 L 20.5,29.5 L 31.5,18.5 L 27.5,14.5 L 16.5,25.5 Z" fill="#ffffff"/>
  <circle cx="30" cy="30" r="3" fill="#fbbc04"/>''', "design")

    # 39. Raspberry Pi Imager / USB Flasher
    icons["rpi-imager"] = circle_badge("#e91e63", "#ad1457", '''  <rect x="17" y="15" width="14" height="18" rx="3" fill="#ffffff"/>
  <rect x="20" y="11.5" width="8" height="4.5" rx="1" fill="#f8bbd0"/>
  <circle cx="24" cy="24" r="3" fill="#e91e63"/>''', "usb")

    # 40. Synaptic / Package Manager
    icons["synaptic"] = circle_badge("#4285f4", "#1565c0", '''  <path d="M 24,13 L 33.5,18.5 L 33.5,29.5 L 24,35 L 14.5,29.5 L 14.5,18.5 Z" fill="#ffffff"/>
  <path d="M 14.5,18.5 L 24,24 L 33.5,18.5 M 24,24 L 24,35" fill="none" stroke="#1a73e8" stroke-width="2"/>''', "pkg")

    # 41. Scanner / SimpleScan
    icons["org.gnome.SimpleScan"] = circle_badge("#26c6da", "#00838f", '''  <rect x="14.5" y="13" width="19" height="22" rx="3" fill="#ffffff"/>
  <line x1="12" y1="24" x2="36" y2="24" stroke="#00acc1" stroke-width="2.6" stroke-linecap="round"/>''', "scan")

    # 42. Keyboard Virtual
    icons["input-keyboard-virtual"] = circle_badge("#5f6368", "#3c4043", '''  <rect x="12.5" y="16.5" width="23" height="15" rx="3" fill="#ffffff"/>
  <rect x="15.5" y="19.5" width="3" height="2.4" rx="0.6" fill="#5f6368"/>
  <rect x="20" y="19.5" width="3" height="2.4" rx="0.6" fill="#5f6368"/>
  <rect x="24.5" y="19.5" width="3" height="2.4" rx="0.6" fill="#5f6368"/>
  <rect x="29" y="19.5" width="3" height="2.4" rx="0.6" fill="#5f6368"/>
  <rect x="18" y="25.5" width="12" height="2.5" rx="1" fill="#1a73e8"/>''', "kbd")

    # 43. Sweeper / Cleaner
    icons["sweeper"] = circle_badge("#66bb6a", "#2e7d32", '''  <path d="M 28,13 L 22,23 M 15.5,26.5 L 25,21 L 31,29 L 19.5,34 Z" fill="#ffffff" stroke="#ffffff" stroke-width="2" stroke-linejoin="round"/>''', "sweeper")

    # 44. Grid Account / Users
    icons["account-grid"] = white_circle_badge('''  <path d="M 33.5,24.2 C 33.5,23.4 33.4,22.7 33.3,22 L 24,22 L 24,26.1 L 29.3,26.1 C 29.1,27.4 28.3,28.5 27.2,29.2 L 27.2,31.9 L 30.6,31.9 C 32.5,30.1 33.5,27.4 33.5,24.2 Z" fill="#4285f4"/>
  <path d="M 24,34 C 26.7,34 28.9,33.1 30.6,31.9 L 27.2,29.2 C 26.3,29.8 25.2,30.2 24,30.2 C 21.4,30.2 19.2,28.5 18.4,26.2 L 14.9,26.2 L 14.9,28.9 C 16.6,32.1 20,34 24,34 Z" fill="#34a853"/>
  <path d="M 18.4,26.2 C 18.2,25.5 18.1,24.8 18.1,24 C 18.1,23.2 18.2,22.5 18.4,21.8 L 18.4,19.1 L 14.9,19.1 C 14.2,20.6 13.8,22.3 13.8,24 C 13.8,25.7 14.2,27.4 14.9,28.9 Z" fill="#fbbc04"/>
  <path d="M 24,17.8 C 25.4,17.8 26.7,18.3 27.7,19.2 L 30.6,16.3 C 28.9,14.7 26.6,13.8 24,13.8 C 20,13.8 16.6,15.9 14.9,19.1 L 18.4,21.8 C 19.2,19.5 21.4,17.8 24,17.8 Z" fill="#ea4335"/>''', "gacc")

    # 45. Maps / Globe
    icons["map-globe"] = white_circle_badge('''  <path d="M 24,12.5 C 18.8,12.5 14.8,16.5 14.8,21.6 C 14.8,28.1 24,35.5 24,35.5 C 24,35.5 33.2,28.1 33.2,21.6 C 33.2,16.5 29.2,12.5 24,12.5 Z" fill="#ea4335"/>
  <path d="M 24,12.5 C 29.2,12.5 33.2,16.5 33.2,21.6 L 24,21.6 Z" fill="#4285f4"/>
  <path d="M 24,21.6 L 33.2,21.6 C 33.2,28.1 24,35.5 24,35.5 Z" fill="#34a853"/>
  <circle cx="24" cy="21.5" r="4.2" fill="#ffffff"/>''', "maps")

    # 46. Network / VPN / Firewall
    icons["network-vpn"] = circle_badge("#1e8e3e", "#137333", '''  <path d="M 24,13 L 33,17 L 33,24.5 C 33,29.5 29,33.5 24,35.5 C 19,33.5 15,29.5 15,24.5 L 15,17 Z" fill="#ffffff"/>
  <path d="M 20,24.5 L 23,27.5 L 28.5,21.5" fill="none" stroke="#1e8e3e" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>''', "vpn")

    # 47. Hardware / Grub / Menu Edit
    icons["hwinfo"] = circle_badge("#455a64", "#263238", '''  <rect x="17" y="17" width="14" height="14" rx="2.5" fill="#ffffff"/>
  <rect x="20.5" y="20.5" width="7" height="7" rx="1" fill="#4285f4"/>
  <path d="M 20,13 L 20,16 M 24,13 L 24,16 M 28,13 L 28,16 M 20,32 L 20,35 M 24,32 L 24,35 M 28,32 L 28,35 M 13,20 L 16,20 M 13,24 L 16,24 M 13,28 L 16,28 M 32,20 L 35,20 M 32,24 L 35,24 M 32,28 L 35,28" stroke="#ffffff" stroke-width="2" stroke-linecap="round"/>''', "hwinfo")

    # 48. Kdenlive / OBS / Audacity
    icons["obs"] = circle_badge("#263238", "#121316", '''  <circle cx="24" cy="24" r="10.5" fill="none" stroke="#ea4335" stroke-width="3"/>
  <circle cx="24" cy="24" r="5" fill="#ea4335"/>''', "obs")

    icons["audacity"] = circle_badge("#3f51b5", "#283593", '''  <path d="M 15,26 L 15,23 A 9,9 0 0,1 33,23 L 33,26" fill="none" stroke="#ffffff" stroke-width="2.6" stroke-linecap="round"/>
  <rect x="13" y="24" width="4.5" height="8" rx="2" fill="#ffffff"/>
  <rect x="30.5" y="24" width="4.5" height="8" rx="2" fill="#ffffff"/>
  <path d="M 19,27 L 21.5,22 L 24,29 L 26.5,21 L 29,27" fill="none" stroke="#fbbc04" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>''', "audio")

    for stem, svg in icons.items():
        write_svg(os.path.join(apps_dir, f"{stem}.svg"), svg)

    # Comprehensive Symlink Aliases (maps ALL installed user apps & popular Linux apps!)
    aliases = {
        "start-here-gridos": ["start-here", "start-here-kde", "start-here-kde-plasma", "distributor-logo", "plasma", "plasmashell", "kde", "kde-frameworks"],
        "internet-web-browser": ["web-browser", "brave-browser", "vivaldi", "falkon"],
        "org.kde.dolphin": ["system-file-manager", "dolphin", "nautilus", "thunar", "nemo", "pcmanfm", "org.gnome.Nautilus"],
        "utilities-terminal": ["org.kde.konsole", "konsole", "gnome-terminal", "alacritty", "kitty", "xterm", "xfce4-terminal", "wezterm", "system-run"],
        "systemsettings": ["kmenuedit", "grub-customizer", "org.kde.systemsettings"],
        "plasmadiscover": ["discover", "system-software-install", "system-software-update", "update-low", "org.kde.discover", "app-store", "softwarecenter", "software-center"],
        "accessories-calculator": ["kcalc", "gnome-calculator", "org.kde.kcalc"],
        "kate": ["accessories-text-editor", "org.kde.kate", "gedit", "sublime-text"],
        "kwrite": ["org.kde.kwrite", "accessories-notes", "knotes", "obsidian"],
        "okular": ["org.kde.okular", "document-viewer", "evince", "atril", "zathura"],
        "org.kde.koko": ["gwenview", "org.kde.gwenview", "image-viewer", "eog", "loupe", "display-im7.q16", "lighttable", "org.kde.kontrast"],
        "spectacle": ["org.kde.spectacle", "applets-screenshooter", "flameshot", "accessories-screenshot"],
        "vlc": ["multimedia-video-player", "mpv", "celluloid", "totem", "smplayer"],
        "dragonplayer": ["org.kde.dragonplayer", "kdenlive", "pitivi"],
        "juk": ["elisa", "org.kde.elisa", "rhythmbox", "clementine", "strawberry", "lollypop", "multimedia-audio-player", "emblem-music-symbolic"],
        "spotify": ["spotify-client"],
        "kmail": ["org.kde.kmail2", "thunderbird", "internet-mail", "geary", "evolution", "akonadi-ews"],
        "korganizer": ["org.kde.korganizer", "office-calendar", "gnome-calendar"],
        "org.kde.kontact": ["kaddressbook", "office-address-book", "text-x-vcard"],
        "ark": ["org.kde.ark", "file-roller", "xarchiver", "engrampa"],
        "utilities-system-monitor": ["plasma-systemmonitor", "ksysguard", "org.kde.plasma-systemmonitor", "gnome-system-monitor", "htop", "btop", "view-process-system-symbolic", "speedometer-symbolic", "office-chart-line-symbolic"],
        "partitionmanager": ["org.kde.partitionmanager", "gparted", "gnome-disks"],
        "kwalletmanager": ["keepassxc", "bitwarden", "dialog-password", "pinentry"],
        "antigravity": ["antigravity-ide", "grid-ems-studio"],
        "code": ["visual-studio-code", "vscode", "code-oss", "codium", "cursor", "jetbrains-idea"],
        "gvim": ["vim", "neovim", "nvim"],
        "insync": ["insync-helper", "nextcloud", "owncloud", "dropbox", "folder-remote", "knetattach"],
        "krunner": ["plasma-search", "kfind", "baloo"],
        "smartphone": ["kdeconnect", "org.kde.kdeconnect"],
        "applications-games": ["steam", "0ad", "supertuxkart", "net.wz2100.warzone2100", "pokerth", "nexuiz", "lutris", "heroic"],
        "gimp": ["inkscape", "blender", "krita", "darktable"],
        "help-browser": ["ktip", "dialog-information", "tools-report-bug"],
        "kmag": ["kmousetool", "kmouth", "orca"],
        "ktorrent": ["qbittorrent", "transmission", "deluge"],
        "telegram": ["telegram-desktop", "org.telegram.desktop"],
        "discord": ["slack", "element-desktop", "vesktop"],
        "kfontview": ["org.kde.kfontview"],
    }
    lc = make_symlinks(apps_dir, aliases)
    return len(icons) + lc


# ---------------------------------------------------------------------------
# GRID OS Grid Blue Material Folders & Places (48x48 scalable + 22px symbolic)
# ---------------------------------------------------------------------------

def build_places_icons(places_dir: str, places_22_dir: str, is_dark: bool) -> int:
    # GRID OS Files iconic blue folder palette
    tab_col = "#1967d2" if not is_dark else "#4285f4"
    front_top = "#4285f4" if not is_dark else "#8ab4f8"
    front_bot = "#1a73e8" if not is_dark else "#669df6"
    glyph_col = "#ffffff" if not is_dark else "#1a2b4a"
    sheet_col = "#e8f0fe" if not is_dark else "#d2e3fc"

    def make_folder(uid: str, glyph_svg: str = "", front_t: str = front_top, front_b: str = front_bot, tab: str = tab_col, gcol: str = glyph_col) -> str:
        return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48">
  <!-- Subtle shadow -->
  <rect x="4" y="16.2" width="40" height="24.8" rx="4.5" fill="#000000" fill-opacity="0.14"/>
  <!-- Back tab -->
  <path d="M 4,12.5 C 4,10.3 5.8,8.5 8,8.5 L 18.5,8.5 C 19.6,8.5 20.6,9 21.3,9.8 L 24,13 L 40,13 C 42.2,13 44,14.8 44,17 L 44,35.5 C 44,37.7 42.2,39.5 40,39.5 L 8,39.5 C 5.8,39.5 4,37.7 4,35.5 Z" fill="{tab}"/>
  <!-- Crisp paper sheet accent -->
  <rect x="7" y="13.8" width="34" height="5" rx="2" fill="{sheet_col}"/>
  <!-- Front folder flap (pure GRID OS Material Blue) -->
  <rect x="4" y="15.8" width="40" height="24" rx="4.2" fill="{front_t}"/>
  <!-- Subtle lower tonal band -->
  <path d="M 4,33 L 44,33 L 44,35.6 C 44,37.9 42.1,39.8 39.8,39.8 L 8.2,39.8 C 5.9,39.8 4,37.9 4,35.6 Z" fill="{front_b}" fill-opacity="0.42"/>
  <!-- Top inner rim highlight -->
  <line x1="8.2" y1="16.6" x2="39.8" y2="16.6" stroke="#ffffff" stroke-opacity="0.35" stroke-width="1" stroke-linecap="round"/>
  <g fill="{gcol}" stroke="{gcol}">
{glyph_svg}
  </g>
</svg>
'''

    folders = {
        "folder": make_folder("base"),
        "folder-open": make_folder("open", '''    <rect x="10" y="18.5" width="28" height="2" rx="1" fill-opacity="0.35" stroke="none"/>'''),
        "folder-home": make_folder("home", '''    <path d="M 24,21.5 L 17.5,27 L 19.5,27 L 19.5,33 L 22.8,33 L 22.8,29 L 25.2,29 L 25.2,33 L 28.5,33 L 28.5,27 L 30.5,27 Z" stroke="none"/>'''),
        "folder-documents": make_folder("docs", '''    <rect x="19" y="21.5" width="10" height="12" rx="1.5" fill="none" stroke-width="1.8"/>
    <line x1="21.5" y1="25.5" x2="26.5" y2="25.5" stroke-width="1.6" stroke-linecap="round"/>
    <line x1="21.5" y1="29" x2="25" y2="29" stroke-width="1.6" stroke-linecap="round"/>'''),
        "folder-download": make_folder("dl", '''    <line x1="24" y1="21" x2="24" y2="29.5" stroke-width="2.2" stroke-linecap="round"/>
    <path d="M 20,26.5 L 24,30.5 L 28,26.5" fill="none" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
    <line x1="19" y1="33.2" x2="29" y2="33.2" stroke-width="2" stroke-linecap="round"/>'''),
        "folder-music": make_folder("music", '''    <path d="M 22,31 L 22,22.5 L 29,21.2 L 29,29.5" fill="none" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="20.2" cy="31.2" r="2.2" stroke="none"/>
    <circle cx="27.2" cy="29.8" r="2.2" stroke="none"/>'''),
        "folder-pictures": make_folder("pic", '''    <rect x="17.5" y="22" width="13" height="10.5" rx="1.8" fill="none" stroke-width="1.7"/>
    <path d="M 19,31 L 22.2,27.2 L 24.5,29.5 L 26.8,26.8 L 29.5,31 Z" stroke="none"/>
    <circle cx="21.2" cy="25" r="1.2" stroke="none"/>'''),
        "folder-videos": make_folder("vid", '''    <path d="M 21.5,22.5 L 29,27.5 L 21.5,32.5 Z" stroke-width="1.4" stroke-linejoin="round"/>'''),
        "user-desktop": f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48">
  <rect x="4" y="12.2" width="40" height="27.6" rx="4.5" fill="#000000" fill-opacity="0.14"/>
  <rect x="4" y="11" width="40" height="27.5" rx="4.2" fill="{front_top}"/>
  <path d="M 4,31 L 44,31 L 44,34.3 C 44,36.6 42.1,38.5 39.8,38.5 L 8.2,38.5 C 5.9,38.5 4,36.6 4,34.3 Z" fill="{front_bot}" fill-opacity="0.48"/>
  <rect x="8" y="14.8" width="32" height="16.5" rx="2.2" fill="{sheet_col}" fill-opacity="0.32"/>
  <rect x="13" y="33.2" width="22" height="2.6" rx="1.3" fill="{glyph_col}" fill-opacity="0.92"/>
  <circle cx="15.5" cy="34.5" r="1" fill="{front_top}"/>
  <line x1="8.2" y1="11.8" x2="39.8" y2="11.8" stroke="#ffffff" stroke-opacity="0.35" stroke-width="1" stroke-linecap="round"/>
</svg>
''',
        "folder-cloud": make_folder("cloud", '''    <path d="M 20,32 C 18,32 16.8,30.7 16.8,29 C 16.8,27.5 17.9,26.3 19.3,26.1 C 19.9,23.8 22,22.2 24.4,22.2 C 27.2,22.2 29.4,24.3 29.6,27 C 30.8,27.4 31.6,28.4 31.6,29.6 C 31.6,31 30.5,32 29,32 Z" stroke="none"/>'''),
        "folder-development": make_folder("dev", '''    <path d="M 21,24 L 17.5,27.5 L 21,31 M 27,24 L 30.5,27.5 L 27,31" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'''),
        "folder-favorites": make_folder("fav", '''    <path d="M 24,21.2 L 25.8,25 L 30,25.5 L 26.9,28.4 L 27.7,32.5 L 24,30.5 L 20.3,32.5 L 21.1,28.4 L 18,25.5 L 22.2,25 Z" stroke="none"/>'''),
        "folder-locked": make_folder("lock", '''    <rect x="19.5" y="26.2" width="9" height="7" rx="1.5" stroke="none"/>
    <path d="M 21.5,26.2 L 21.5,24 A 2.5,2.5 0 0,1 26.5,24 L 26.5,26.2" fill="none" stroke-width="1.8"/>'''),
        "folder-network": make_folder("net", '''    <circle cx="24" cy="27.5" r="5.5" fill="none" stroke-width="1.6"/>
    <ellipse cx="24" cy="27.5" rx="2.6" ry="5.5" fill="none" stroke-width="1.4"/>
    <line x1="18.5" y1="27.5" x2="29.5" y2="27.5" stroke-width="1.4"/>'''),
        "folder-recent": make_folder("rec", '''    <circle cx="24" cy="27.5" r="5.5" fill="none" stroke-width="1.8"/>
    <path d="M 24,24.5 L 24,27.8 L 26.5,29" fill="none" stroke-width="1.8" stroke-linecap="round"/>'''),
        "folder-templates": make_folder("tmpl", '''    <rect x="19" y="22.5" width="10" height="10.5" rx="1.5" fill="none" stroke-width="1.7" stroke-dasharray="2.5 1.8"/>'''),
        "folder-publicshare": make_folder("pub", '''    <circle cx="22" cy="25" r="2.2" stroke="none"/>
    <path d="M 18,32 C 18,29.5 19.8,28.2 22,28.2 C 24.2,28.2 26,29.5 26,32 Z" stroke="none"/>
    <circle cx="27.2" cy="25.5" r="1.8" stroke="none"/>
    <path d="M 25.5,32 C 25.8,30 26.8,29 28.2,29 C 29.6,29 30.8,30.2 30.8,32 Z" stroke="none"/>'''),
        "folder-root": make_folder("root", '''    <line x1="21" y1="32.5" x2="27" y2="22.5" stroke-width="2.4" stroke-linecap="round"/>''', "#5f6368", "#3c4043", "#303134", "#ffffff"),
        "user-trash": circle_badge("#9aa0a6", "#5f6368", '''  <path d="M 17,19 L 31,19 L 29.8,33 C 29.7,34.2 28.7,35 27.5,35 L 20.5,35 C 19.3,35 18.3,34.2 18.2,33 Z" fill="#ffffff"/>
  <rect x="15" y="15.5" width="18" height="2.6" rx="1.3" fill="#ffffff"/>
  <rect x="20.5" y="13" width="7" height="2.4" rx="1.2" fill="#e8eaed"/>
  <line x1="21.5" y1="22.5" x2="21.8" y2="31.5" stroke="#5f6368" stroke-width="1.8" stroke-linecap="round"/>
  <line x1="26.5" y1="22.5" x2="26.2" y2="31.5" stroke="#5f6368" stroke-width="1.8" stroke-linecap="round"/>''', "trash"),
        "user-trash-full": circle_badge("#ea4335", "#c5221f", '''  <path d="M 17,19 L 31,19 L 29.8,33 C 29.7,34.2 28.7,35 27.5,35 L 20.5,35 C 19.3,35 18.3,34.2 18.2,33 Z" fill="#ffffff"/>
  <rect x="15" y="15.5" width="18" height="2.6" rx="1.3" fill="#ffffff"/>
  <rect x="20.5" y="13" width="7" height="2.4" rx="1.2" fill="#fad2cf"/>
  <line x1="21.5" y1="22.5" x2="21.8" y2="31.5" stroke="#d93025" stroke-width="1.8" stroke-linecap="round"/>
  <line x1="26.5" y1="22.5" x2="26.2" y2="31.5" stroke="#d93025" stroke-width="1.8" stroke-linecap="round"/>''', "trashf"),
    }

    for stem, svg in folders.items():
        write_svg(os.path.join(places_dir, f"{stem}.svg"), svg)

    place_aliases = {
        "folder": ["inode-directory", "folder-blue", "text-directory"],
        "folder-home": ["user-home"],
        "folder-download": ["folder-downloads"],
        "folder-pictures": ["folder-images", "folder-image"],
        "folder-favorites": ["folder-bookmark", "bookmarks", "bookmarks-organize"],
        "folder-cloud": ["folder-remote", "folder-nextcloud"],
        "folder-network": ["network-workgroup", "network-server"],
        "folder-development": ["folder-git", "folder-code"],
    }
    lc = make_symlinks(places_dir, place_aliases)

    # Also crisp 22px Dolphin sidebar monogrid symbolic places (follows ColorScheme-Text!)
    fg = "#e8eaed" if is_dark else "#202124"
    sym_places = {
        "folder": '<path d="M 3,6 C 3,4.9 3.9,4 5,4 L 9.5,4 L 11.2,6 L 17,6 C 18.1,6 19,6.9 19,8 L 19,16 C 19,17.1 18.1,18 17,18 L 5,18 C 3.9,18 3,17.1 3,16 Z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/>',
        "user-home": '<path d="M 4,10.5 L 11,4.5 L 18,10.5 M 6,9.5 L 6,17.5 L 16,17.5 L 16,9.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>',
        "user-desktop": '<rect x="3" y="4.5" width="16" height="11" rx="2" fill="none" stroke="currentColor" stroke-width="1.6"/><line x1="7.5" y1="18" x2="14.5" y2="18" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>',
        "folder-documents": '<rect x="5" y="3.5" width="12" height="15" rx="2" fill="none" stroke="currentColor" stroke-width="1.6"/><line x1="8" y1="8.5" x2="14" y2="8.5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/><line x1="8" y1="12.5" x2="12.5" y2="12.5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>',
        "folder-download": '<line x1="11" y1="4" x2="11" y2="14" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/><path d="M 7,10.5 L 11,14.5 L 15,10.5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/><line x1="5" y1="17.5" x2="17" y2="17.5" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>',
        "folder-music": '<path d="M 9,15.5 L 9,5.5 L 17,4 L 17,14" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/><circle cx="7" cy="15.8" r="2.2" fill="currentColor"/><circle cx="15" cy="14.3" r="2.2" fill="currentColor"/>',
        "folder-pictures": '<rect x="3.5" y="4.5" width="15" height="13" rx="2" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M 5.5,15.5 L 9,11.5 L 11.5,14 L 14,11 L 16.8,15.5" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/>',
        "folder-videos": '<rect x="3.5" y="4.5" width="15" height="13" rx="2" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M 9.5,8.2 L 14.2,11 L 9.5,13.8 Z" fill="currentColor"/>',
        "user-trash": '<path d="M 5,6.5 L 17,6.5 M 8.5,4 L 13.5,4 M 6.5,6.5 L 7.5,17.5 L 14.5,17.5 L 15.5,6.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>',
    }
    for stem, body in sym_places.items():
        write_svg(os.path.join(places_22_dir, f"{stem}.svg"), symbolic_22(body, fg))

    return len(folders) + lc + len(sym_places)


# ---------------------------------------------------------------------------
# GRID OS Material Mimetypes (Cloud Drive / Material Document Cards)
# ---------------------------------------------------------------------------

def build_mimetypes(mime_dir: str) -> int:
    def doc_card(uid: str, accent: str, light_tint: str, glyph_svg: str, label: str = "") -> str:
        lbl = (
            f'  <rect x="11.5" y="30.5" width="25" height="8" rx="2" fill="{accent}"/>\n'
            f'  <text x="24" y="36.6" text-anchor="middle" font-family="Noto Sans, sans-serif" font-weight="700" font-size="6.4" fill="#ffffff">{label}</text>'
            if label
            else ""
        )
        return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48">
  <!-- Soft shadow -->
  <path d="M 10,8 C 10,6.3 11.3,5 13,5 L 29,5 L 38,14 L 38,41 C 38,42.7 36.7,44 35,44 L 13,44 C 11.3,44 10,42.7 10,41 Z" fill="#000000" fill-opacity="0.12" transform="translate(0,1.2)"/>
  <!-- Paper card -->
  <path d="M 10,8 C 10,6.3 11.3,5 13,5 L 29,5 L 38,14 L 38,41 C 38,42.7 36.7,44 35,44 L 13,44 C 11.3,44 10,42.7 10,41 Z" fill="#ffffff" stroke="#dadce0" stroke-width="1"/>
  <!-- Folded corner -->
  <path d="M 29,5 L 29,12 C 29,13.1 29.9,14 31,14 L 38,14 Z" fill="{light_tint}"/>
  <!-- Accent strip -->
  <rect x="10" y="5" width="3.5" height="39" rx="1.7" fill="{accent}"/>
{glyph_svg}
{lbl}
</svg>
'''

    mimes = {
        "application-pdf": doc_card("pdf", "#ea4335", "#fad2cf", '''  <path d="M 19,25 C 21,19 25,17 28,18.5 C 29.5,19.3 28.5,22.8 24.5,23.5 C 21,24.2 18.5,26 19,27.5" fill="none" stroke="#ea4335" stroke-width="2.2" stroke-linecap="round"/>''', "PDF"),
        "text-plain": doc_card("txt", "#5f6368", "#e8eaed", '''  <rect x="17" y="16" width="15" height="2.2" rx="1.1" fill="#5f6368"/>
  <rect x="17" y="21" width="15" height="2.2" rx="1.1" fill="#80868b"/>
  <rect x="17" y="26" width="11" height="2.2" rx="1.1" fill="#9aa0a6"/>''', "TXT"),
        "text-markdown": doc_card("md", "#1a73e8", "#d3e3fd", '''  <path d="M 17,26 L 17,18 L 21,22.5 L 25,18 L 25,26 M 29.5,18 L 29.5,25.5 M 27.5,23.5 L 29.5,26 L 31.5,23.5" fill="none" stroke="#1a73e8" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>''', "MD"),
        "text-html": doc_card("html", "#e65100", "#ffe0b2", '''  <path d="M 21,18 L 16.5,22.5 L 21,27 M 27,18 L 31.5,22.5 L 27,27" fill="none" stroke="#e65100" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>''', "HTML"),
        "text-x-python": doc_card("py", "#1a73e8", "#d3e3fd", '''  <path d="M 20,18 L 16.5,22.5 L 20,27 M 28,18 L 31.5,22.5 L 28,27 M 25.2,17 L 22.8,28" fill="none" stroke="#1a73e8" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>''', "PY"),
        "application-json": doc_card("json", "#f29900", "#fef7e0", '''  <text x="24" y="26" text-anchor="middle" font-family="Noto Sans Mono, monospace" font-weight="700" font-size="11" fill="#f29900">{ }</text>''', "JSON"),
        "text-x-script": doc_card("sh", "#1e8e3e", "#ceead6", '''  <path d="M 17.5,18.5 L 22.5,22.5 L 17.5,26.5 M 24.5,26.5 L 30.5,26.5" fill="none" stroke="#1e8e3e" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>''', "SH"),
        "application-x-archive": doc_card("zip", "#ef6c00", "#ffe0b2", '''  <rect x="22.5" y="13" width="3" height="11" fill="#ef6c00"/>
  <rect x="21" y="23.5" width="6" height="4" rx="1" fill="#ef6c00"/>''', "ZIP"),
        "image-x-generic": doc_card("img", "#00897b", "#b2dfdb", '''  <rect x="16.5" y="15.5" width="15" height="12" rx="2" fill="none" stroke="#00897b" stroke-width="1.8"/>
  <path d="M 18,26 L 21.5,21.5 L 24,24 L 26.8,20.5 L 30,26 Z" fill="#00897b"/>
  <circle cx="20.5" cy="19" r="1.4" fill="#00897b"/>''', "IMG"),
        "audio-x-generic": doc_card("aud", "#c2185b", "#f8bbd0", '''  <path d="M 21.5,26.5 L 21.5,17 L 29,15.5 L 29,24.5" fill="none" stroke="#c2185b" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="19.5" cy="26.5" r="2.2" fill="#c2185b"/>
  <circle cx="27" cy="24.8" r="2.2" fill="#c2185b"/>''', "AUDIO"),
        "video-x-generic": doc_card("vid", "#d93025", "#fad2cf", '''  <circle cx="24" cy="21.5" r="6.5" fill="#fad2cf"/>
  <path d="M 22.2,18.2 L 27.8,21.5 L 22.2,24.8 Z" fill="#d93025"/>''', "VIDEO"),
        "application-vnd.oasis.opendocument.text": doc_card("odt", "#1a73e8", "#d3e3fd", '''  <rect x="17" y="16" width="15" height="2" rx="1" fill="#1a73e8"/>
  <rect x="17" y="20.5" width="15" height="2" rx="1" fill="#1a73e8"/>
  <rect x="17" y="25" width="10" height="2" rx="1" fill="#4285f4"/>''', "DOC"),
        "application-vnd.oasis.opendocument.spreadsheet": doc_card("ods", "#1e8e3e", "#ceead6", '''  <rect x="17.5" y="16" width="13" height="11" rx="1" fill="none" stroke="#1e8e3e" stroke-width="1.6"/>
  <line x1="17.5" y1="20" x2="30.5" y2="20" stroke="#1e8e3e" stroke-width="1.4"/>
  <line x1="23.5" y1="16" x2="23.5" y2="27" stroke="#1e8e3e" stroke-width="1.4"/>''', "SHEET"),
        "application-vnd.oasis.opendocument.presentation": doc_card("odp", "#f29900", "#fef7e0", '''  <rect x="17.5" y="16" width="13" height="9.5" rx="1.5" fill="#fbbc04"/>''', "SLIDE"),
        "application-x-executable": doc_card("bin", "#455a64", "#cfd8dc", '''  <circle cx="24" cy="21.5" r="5" fill="none" stroke="#455a64" stroke-width="2.2"/>
  <circle cx="24" cy="21.5" r="1.8" fill="#455a64"/>''', "BIN"),
        "font-x-generic": doc_card("fnt", "#673ab7", "#ede7f6", '''  <text x="24" y="26" text-anchor="middle" font-family="Noto Sans, sans-serif" font-weight="700" font-size="12" fill="#673ab7">Aa</text>''', "FONT"),
        "unknown": doc_card("unk", "#80868b", "#e8eaed", '''  <text x="24" y="26.5" text-anchor="middle" font-family="Noto Sans, sans-serif" font-weight="700" font-size="13" fill="#80868b">?</text>'''),
    }

    for stem, svg in mimes.items():
        write_svg(os.path.join(mime_dir, f"{stem}.svg"), svg)

    mime_aliases = {
        "text-plain": ["text-x-generic", "text-x-log", "text-x-readme"],
        "text-html": ["text-xml", "application-xml", "text-css"],
        "text-x-python": ["text-x-csrc", "text-x-c++src", "text-x-java", "text-x-rust", "text-x-go", "application-javascript", "text-javascript"],
        "application-x-archive": ["application-zip", "application-x-tar", "application-x-gzip", "application-x-compressed-tar", "application-x-7z-compressed", "application-x-bzip", "application-x-xz", "application-x-deb"],
        "image-x-generic": ["image-png", "image-jpeg", "image-svg+xml", "image-webp", "image-gif", "image-bmp"],
        "audio-x-generic": ["audio-mpeg", "audio-flac", "audio-ogg", "audio-x-wav"],
        "video-x-generic": ["video-mp4", "video-x-matroska", "video-webm", "video-quicktime"],
        "application-vnd.oasis.opendocument.text": ["application-msword", "application-vnd.openxmlformats-officedocument.wordprocessingml.document"],
        "application-vnd.oasis.opendocument.spreadsheet": ["application-vnd.ms-excel", "application-vnd.openxmlformats-officedocument.spreadsheetml.sheet", "text-csv"],
        "application-vnd.oasis.opendocument.presentation": ["application-vnd.ms-powerpoint", "application-vnd.openxmlformats-officedocument.presentationml.presentation"],
        "application-x-executable": ["application-x-sharedlib", "application-x-shellscript"],
    }
    lc = make_symlinks(mime_dir, mime_aliases)
    return len(mimes) + lc


# ---------------------------------------------------------------------------
# System Preferences Circular Badges (KDE System Settings)
# ---------------------------------------------------------------------------

def build_preferences(pref_dir: str) -> int:
    prefs = {
        "preferences-desktop": circle_badge("#1a73e8", "#1557b0", '''  <line x1="15" y1="18.5" x2="33" y2="18.5" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round"/>
  <circle cx="21" cy="18.5" r="3" fill="#ffffff"/>
  <line x1="15" y1="24.5" x2="33" y2="24.5" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round"/>
  <circle cx="28" cy="24.5" r="3" fill="#ffffff"/>
  <line x1="15" y1="30.5" x2="33" y2="30.5" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round"/>
  <circle cx="20" cy="30.5" r="3" fill="#ffffff"/>''', "pdesk"),
        "preferences-system": circle_badge("#546e7a", "#37474f", '''  <circle cx="24" cy="24" r="6.5" fill="none" stroke="#ffffff" stroke-width="3"/>
  <path d="M 24,13 L 24,16.5 M 24,31.5 L 24,35 M 13,24 L 16.5,24 M 31.5,24 L 35,24 M 16.2,16.2 L 18.7,18.7 M 29.3,29.3 L 31.8,31.8 M 31.8,16.2 L 29.3,18.7 M 18.7,29.3 L 16.2,31.8" stroke="#ffffff" stroke-width="2.8" stroke-linecap="round"/>''', "psys"),
        "preferences-desktop-theme": circle_badge("#4285f4", "#1a73e8", '''  <circle cx="24" cy="24" r="9.5" fill="none" stroke="#ffffff" stroke-width="2.4"/>
  <path d="M 24,14.5 A 9.5,9.5 0 0,1 24,33.5 Z" fill="#ffffff"/>''', "ptheme"),
        "preferences-desktop-theme-global": circle_badge("#4285f4", "#1967d2", '''  <circle cx="24" cy="24" r="10" fill="none" stroke="#ffffff" stroke-width="2.2"/>
  <path d="M 24,14 A 10,10 0 0,1 34,24 L 24,24 Z" fill="#ea4335"/>
  <path d="M 34,24 A 10,10 0 0,1 24,34 L 24,24 Z" fill="#fbbc04"/>
  <path d="M 24,34 A 10,10 0 0,1 14,24 L 24,24 Z" fill="#34a853"/>
  <circle cx="24" cy="24" r="4" fill="#ffffff"/>''', "pthemeg"),
        "preferences-desktop-theme-windowdecorations": circle_badge("#00897b", "#00695c", '''  <rect x="13" y="15" width="22" height="18" rx="3" fill="#ffffff"/>
  <rect x="13" y="15" width="22" height="6" rx="2.5" fill="#b2dfdb"/>
  <circle cx="26.5" cy="18" r="1.2" fill="#00695c"/>
  <circle cx="29.8" cy="18" r="1.2" fill="#00695c"/>
  <circle cx="33" cy="18" r="1.2" fill="#ea4335"/>''', "pwin"),
        "preferences-desktop-theme-applications": circle_badge("#2e7d32", "#1b5e20", '''  <rect x="13" y="18.5" width="22" height="11" rx="5.5" fill="#ffffff"/>
  <circle cx="29" cy="24" r="4" fill="#2e7d32"/>''', "papp"),
        "preferences-desktop-animations": circle_badge("#7e57c2", "#512da8", '''  <path d="M 14,31 C 18,19 24,17 34,17" fill="none" stroke="#ffffff" stroke-width="2.6" stroke-linecap="round"/>
  <circle cx="33" cy="17" r="3" fill="#fbbc04"/>
  <circle cx="23.5" cy="20.5" r="2.2" fill="#ffffff" fill-opacity="0.75"/>
  <circle cx="16.5" cy="27.5" r="1.8" fill="#ffffff" fill-opacity="0.45"/>''', "panim"),
        "preferences-desktop-effects": circle_badge("#5c6bc0", "#3949ab", '''  <path d="M 24,13 L 26,19.5 L 32.5,21.5 L 26,23.5 L 24,30 L 22,23.5 L 15.5,21.5 L 22,19.5 Z" fill="#ffffff"/>
  <circle cx="32" cy="30.5" r="2.2" fill="#fbbc04"/>
  <circle cx="16" cy="31" r="1.6" fill="#c5cae9"/>''', "pefx"),
        "preferences-desktop-color": circle_badge("#ec407a", "#ad1457", '''  <circle cx="24" cy="18" r="4.5" fill="#ffffff" fill-opacity="0.92"/>
  <circle cx="19" cy="27" r="4.5" fill="#fbbc04" fill-opacity="0.92"/>
  <circle cx="29" cy="27" r="4.5" fill="#8ab4f8" fill-opacity="0.92"/>''', "pcol"),
        "preferences-desktop-wallpaper": circle_badge("#26a69a", "#00695c", '''  <rect x="13.5" y="16" width="21" height="16" rx="2.5" fill="none" stroke="#ffffff" stroke-width="2.2"/>
  <path d="M 15.5,30 L 20.5,24 L 24,27.5 L 28,22.5 L 32.5,30 Z" fill="#ffffff"/>
  <circle cx="19.5" cy="20.5" r="1.8" fill="#ffffff"/>''', "pwall"),
        "preferences-desktop-icons": circle_badge("#5c6bc0", "#3949ab", '''  <circle cx="18.5" cy="18.5" r="4" fill="#ffffff"/>
  <circle cx="29.5" cy="18.5" r="4" fill="#c5cae9"/>
  <circle cx="18.5" cy="29.5" r="4" fill="#c5cae9"/>
  <circle cx="29.5" cy="29.5" r="4" fill="#ffffff"/>''', "picon"),
        "preferences-desktop-cursors": circle_badge("#3c4043", "#202124", '''  <path d="M 18,14 L 18,32 L 22.8,27.6 L 26,34 L 28.5,32.8 L 25.3,26.5 L 31.5,26.5 Z" fill="#ffffff"/>''', "pcur"),
        "preferences-desktop-display-randr": circle_badge("#1e88e5", "#1565c0", '''  <rect x="13" y="15" width="22" height="15" rx="2.5" fill="none" stroke="#ffffff" stroke-width="2.4"/>
  <line x1="19" y1="33.5" x2="29" y2="33.5" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round"/>
  <line x1="24" y1="30" x2="24" y2="33.5" stroke="#ffffff" stroke-width="2.4"/>''', "pdisp"),
        "preferences-system-windows": circle_badge("#0288d1", "#01579b", '''  <rect x="13" y="15" width="15" height="12" rx="2.2" fill="#b3e5fc"/>
  <rect x="19" y="20" width="16" height="13" rx="2.2" fill="#ffffff"/>
  <rect x="19" y="20" width="16" height="3.5" rx="1.5" fill="#0288d1" fill-opacity="0.35"/>''', "pwinm"),
        "preferences-desktop-virtual": circle_badge("#00acc1", "#00838f", '''  <rect x="13" y="15" width="9.5" height="7.5" rx="1.8" fill="#ffffff"/>
  <rect x="25.5" y="15" width="9.5" height="7.5" rx="1.8" fill="#b2ebf2"/>
  <rect x="13" y="25.5" width="9.5" height="7.5" rx="1.8" fill="#b2ebf2"/>
  <rect x="25.5" y="25.5" width="9.5" height="7.5" rx="1.8" fill="#ffffff"/>''', "pvirt"),
        "preferences-system-tabbox": circle_badge("#673ab7", "#4527a0", '''  <rect x="13" y="17" width="11" height="14" rx="2" fill="#d1c4e9"/>
  <rect x="24" y="17" width="11" height="14" rx="2" fill="#d1c4e9"/>
  <rect x="17.5" y="14.5" width="13" height="19" rx="2.5" fill="#ffffff"/>''', "ptabb"),
        "preferences-desktop-sound": circle_badge("#00acc1", "#00838f", '''  <path d="M 14,21 L 19,21 L 24.5,16 L 24.5,32 L 19,27 L 14,27 Z" fill="#ffffff"/>
  <path d="M 28,19.5 C 30.2,21.5 30.2,26.5 28,28.5 M 31,16.5 C 34.8,20.2 34.8,27.8 31,31.5" fill="none" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round"/>''', "psnd"),
        "preferences-system-network": circle_badge("#1a73e8", "#1557b0", '''  <path d="M 13.5,20.5 C 19.5,15.2 28.5,15.2 34.5,20.5" fill="none" stroke="#ffffff" stroke-width="2.5" stroke-linecap="round"/>
  <path d="M 17.5,24.8 C 21.2,21.4 26.8,21.4 30.5,24.8" fill="none" stroke="#ffffff" stroke-width="2.5" stroke-linecap="round"/>
  <circle cx="24" cy="30.5" r="2.6" fill="#ffffff"/>''', "pnet"),
        "preferences-system-bluetooth": circle_badge("#1a73e8", "#0d47a1", '''  <path d="M 18.5,18.5 L 29.5,29 L 24,34 L 24,14 L 29.5,19 L 18.5,29.5" fill="none" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>''', "pbt"),
        "preferences-system-power-management": circle_badge("#34a853", "#1e8e3e", '''  <path d="M 25.5,13 L 17,25.5 L 23.5,25.5 L 22.5,35 L 31,22.5 L 24.5,22.5 Z" fill="#ffffff"/>''', "ppwr"),
        "preferences-desktop-notification-bell": circle_badge("#fbbc04", "#f29900", '''  <path d="M 24,14 C 19.8,14 17,17.2 17,21.5 L 17,27.5 L 14.5,30 L 33.5,30 L 31,27.5 L 31,21.5 C 31,17.2 28.2,14 24,14 Z" fill="#ffffff"/>
  <circle cx="24" cy="33" r="2.2" fill="#ffffff"/>''', "pbell"),
        "preferences-system-time": circle_badge("#4285f4", "#1967d2", '''  <circle cx="24" cy="24" r="10.5" fill="none" stroke="#ffffff" stroke-width="2.4"/>
  <path d="M 24,18 L 24,24.5 L 28.8,27.2" fill="none" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>''', "ptime"),
        "preferences-system-users": circle_badge("#7e57c2", "#512da8", '''  <circle cx="24" cy="18.5" r="4.8" fill="#ffffff"/>
  <path d="M 15,33 C 15,28 19,25.2 24,25.2 C 29,25.2 33,28 33,33 Z" fill="#ffffff"/>''', "pusr"),
        "preferences-system-login": circle_badge("#3949ab", "#283593", '''  <circle cx="24" cy="18.5" r="4.2" fill="#ffffff"/>
  <rect x="14" y="25.5" width="20" height="7" rx="3.5" fill="#ffffff"/>
  <circle cx="19" cy="29" r="1.4" fill="#3949ab"/>
  <circle cx="23" cy="29" r="1.4" fill="#3949ab"/>
  <circle cx="27" cy="29" r="1.4" fill="#3949ab"/>''', "plog"),
        "preferences-desktop-user-password": circle_badge("#e53935", "#c62828", '''  <rect x="16" y="22" width="16" height="12" rx="2.8" fill="#ffffff"/>
  <path d="M 19.5,22 L 19.5,18.5 A 4.5,4.5 0 0,1 28.5,18.5 L 28.5,22" fill="none" stroke="#ffffff" stroke-width="2.6"/>
  <circle cx="24" cy="28" r="2" fill="#c62828"/>''', "plock"),
        "preferences-system-splash": circle_badge("#00acc1", "#00838f", '''  <circle cx="24" cy="24" r="9.5" fill="none" stroke="#ffffff" stroke-opacity="0.3" stroke-width="3"/>
  <path d="M 24,14.5 A 9.5,9.5 0 0,1 33.5,24" fill="none" stroke="#ffffff" stroke-width="3" stroke-linecap="round"/>''', "pspl"),
        "preferences-desktop-keyboard": circle_badge("#5f6368", "#3c4043", '''  <rect x="13" y="17" width="22" height="14" rx="2.8" fill="none" stroke="#ffffff" stroke-width="2.2"/>
  <rect x="17" y="26" width="14" height="2" rx="1" fill="#ffffff"/>
  <circle cx="17.5" cy="21.5" r="1.3" fill="#ffffff"/>
  <circle cx="22" cy="21.5" r="1.3" fill="#ffffff"/>
  <circle cx="26" cy="21.5" r="1.3" fill="#ffffff"/>
  <circle cx="30.5" cy="21.5" r="1.3" fill="#ffffff"/>''', "pkbd"),
        "preferences-desktop-keyboard-shortcut": circle_badge("#fb8c00", "#e65100", '''  <rect x="14" y="15" width="20" height="18" rx="4" fill="#ffffff"/>
  <path d="M 20,21 L 20,27 M 20,24 L 25,20 M 22,23 L 28,28" fill="none" stroke="#e65100" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>''', "pshort"),
        "preferences-desktop-mouse": circle_badge("#78909c", "#455a64", '''  <rect x="17.5" y="13" width="13" height="22" rx="6.5" fill="none" stroke="#ffffff" stroke-width="2.4"/>
  <line x1="24" y1="17.5" x2="24" y2="22" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round"/>''', "pmouse"),
        "preferences-desktop-touchpad": circle_badge("#607d8b", "#455a64", '''  <rect x="13" y="15" width="22" height="18" rx="3" fill="none" stroke="#ffffff" stroke-width="2.2"/>
  <line x1="13" y1="27" x2="35" y2="27" stroke="#ffffff" stroke-width="2"/>
  <line x1="24" y1="27" x2="24" y2="33" stroke="#ffffff" stroke-width="2"/>''', "ptpad"),
        "preferences-desktop-touchscreen": circle_badge("#26c6da", "#00838f", '''  <circle cx="24" cy="21" r="6" fill="none" stroke="#ffffff" stroke-width="2.2"/>
  <circle cx="24" cy="21" r="2.2" fill="#ffffff"/>
  <line x1="24" y1="23" x2="24" y2="34" stroke="#ffffff" stroke-width="2.8" stroke-linecap="round"/>''', "ptscr"),
        "preferences-desktop-font": circle_badge("#5c6bc0", "#3949ab", '''  <text x="24" y="30.5" text-anchor="middle" font-family="Noto Sans, sans-serif" font-weight="700" font-size="18" fill="#ffffff">Aa</text>''', "pfont"),
        "preferences-desktop-locale": circle_badge("#1e88e5", "#1565c0", '''  <circle cx="24" cy="24" r="10.5" fill="none" stroke="#ffffff" stroke-width="2.2"/>
  <ellipse cx="24" cy="24" rx="4.8" ry="10.5" fill="none" stroke="#ffffff" stroke-width="1.8"/>
  <line x1="13.5" y1="24" x2="34.5" y2="24" stroke="#ffffff" stroke-width="1.8"/>''', "ploc"),
    }

    for stem, svg in prefs.items():
        write_svg(os.path.join(pref_dir, f"{stem}.svg"), svg)

    pref_aliases = {
        "preferences-desktop-theme": ["preferences-desktop-plasma-theme"],
        "preferences-desktop-display-randr": ["preferences-desktop-display-color"],
        "preferences-system-windows": ["preferences-system-windows-actions"],
        "preferences-desktop-mouse": ["preferences-desktop-tablet"],
        "preferences-system-network": ["preferences-system-network-connection", "preferences-system-network-proxy"],
        "preferences-system-users": ["system-user-prompt"],
        "preferences-desktop-font": ["preferences-desktop-font-installer"],
    }
    lc = make_symlinks(pref_dir, pref_aliases)
    return len(prefs) + lc


# ---------------------------------------------------------------------------
# Material Rounded Symbolic Icons (22x22) for Status / Tray / Actions / Devices
# ---------------------------------------------------------------------------

def symbolic_22(body: str, fg: str) -> str:
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 22 22">
  <defs>
    <style id="current-color-scheme" type="text/css">
      .ColorScheme-Text {{ color:{fg}; }}
    </style>
  </defs>
  <g class="ColorScheme-Text" style="color:{fg};">
{body}
  </g>
</svg>
'''


def build_symbolic_sets(theme_root: str, is_dark: bool) -> int:
    fg = "#e8eaed" if is_dark else "#202124"
    count = 0

    # --- status/22 (GRID OS System Tray: Wi-Fi, Battery, Volume, Bluetooth, Bell, Brightness) ---
    status_dir = os.path.join(theme_root, "status", "22")
    status_icons = {
        "network-wireless-connected-100": '''    <path d="M 2.5,8.5 C 7.2,4.2 14.8,4.2 19.5,8.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>
    <path d="M 5.5,11.8 C 8.6,9 13.4,9 16.5,11.8" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>
    <path d="M 8.5,14.8 C 10,13.5 12,13.5 13.5,14.8" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>
    <circle cx="11" cy="17.5" r="1.6" fill="currentColor"/>''',
        "network-wireless-connected-75": '''    <path d="M 2.5,8.5 C 7.2,4.2 14.8,4.2 19.5,8.5" fill="none" stroke="currentColor" stroke-opacity="0.3" stroke-width="1.8" stroke-linecap="round"/>
    <path d="M 5.5,11.8 C 8.6,9 13.4,9 16.5,11.8" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>
    <path d="M 8.5,14.8 C 10,13.5 12,13.5 13.5,14.8" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>
    <circle cx="11" cy="17.5" r="1.6" fill="currentColor"/>''',
        "network-wireless-connected-50": '''    <path d="M 2.5,8.5 C 7.2,4.2 14.8,4.2 19.5,8.5" fill="none" stroke="currentColor" stroke-opacity="0.28" stroke-width="1.8" stroke-linecap="round"/>
    <path d="M 5.5,11.8 C 8.6,9 13.4,9 16.5,11.8" fill="none" stroke="currentColor" stroke-opacity="0.28" stroke-width="1.8" stroke-linecap="round"/>
    <path d="M 8.5,14.8 C 10,13.5 12,13.5 13.5,14.8" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>
    <circle cx="11" cy="17.5" r="1.6" fill="currentColor"/>''',
        "network-wireless-disconnected": '''    <path d="M 2.5,8.5 C 7.2,4.2 14.8,4.2 19.5,8.5" fill="none" stroke="currentColor" stroke-opacity="0.32" stroke-width="1.8" stroke-linecap="round"/>
    <path d="M 5.5,11.8 C 8.6,9 13.4,9 16.5,11.8" fill="none" stroke="currentColor" stroke-opacity="0.32" stroke-width="1.8" stroke-linecap="round"/>
    <line x1="4" y1="4" x2="18" y2="18" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>''',
        "audio-volume-high": '''    <path d="M 3,8.5 L 7,8.5 L 11.5,4.5 L 11.5,17.5 L 7,13.5 L 3,13.5 Z" fill="currentColor"/>
    <path d="M 14,8 C 15.8,9.5 15.8,12.5 14,14 M 16.5,5.5 C 19.5,8.5 19.5,13.5 16.5,16.5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>''',
        "audio-volume-medium": '''    <path d="M 3,8.5 L 7,8.5 L 11.5,4.5 L 11.5,17.5 L 7,13.5 L 3,13.5 Z" fill="currentColor"/>
    <path d="M 14,8 C 15.8,9.5 15.8,12.5 14,14" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>''',
        "audio-volume-low": '''    <path d="M 3,8.5 L 7,8.5 L 11.5,4.5 L 11.5,17.5 L 7,13.5 L 3,13.5 Z" fill="currentColor"/>''',
        "audio-volume-muted": '''    <path d="M 3,8.5 L 7,8.5 L 11.5,4.5 L 11.5,17.5 L 7,13.5 L 3,13.5 Z" fill="currentColor" fill-opacity="0.4"/>
    <path d="M 14,8.5 L 19,13.5 M 19,8.5 L 14,13.5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>''',
        "battery-full": '''    <rect x="6" y="4.5" width="10" height="14.5" rx="2" fill="none" stroke="currentColor" stroke-width="1.7"/>
    <rect x="9" y="2.5" width="4" height="2" rx="0.8" fill="currentColor"/>
    <rect x="8" y="6.8" width="6" height="10" rx="0.8" fill="currentColor"/>''',
        "battery-060": '''    <rect x="6" y="4.5" width="10" height="14.5" rx="2" fill="none" stroke="currentColor" stroke-width="1.7"/>
    <rect x="9" y="2.5" width="4" height="2" rx="0.8" fill="currentColor"/>
    <rect x="8" y="10.8" width="6" height="6" rx="0.8" fill="currentColor"/>''',
        "battery-low": '''    <rect x="6" y="4.5" width="10" height="14.5" rx="2" fill="none" stroke="#ea4335" stroke-width="1.7"/>
    <rect x="9" y="2.5" width="4" height="2" rx="0.8" fill="#ea4335"/>
    <rect x="8" y="14.2" width="6" height="2.6" rx="0.6" fill="#ea4335"/>''',
        "battery-charging": '''    <rect x="6" y="4.5" width="10" height="14.5" rx="2" fill="none" stroke="currentColor" stroke-width="1.7"/>
    <rect x="9" y="2.5" width="4" height="2" rx="0.8" fill="currentColor"/>
    <path d="M 11.8,7.2 L 8.5,12.2 L 11,12.2 L 10.2,16.4 L 13.5,11.4 L 11,11.4 Z" fill="currentColor"/>''',
        "network-bluetooth": '''    <path d="M 7,7 L 15,14.5 L 11,18.5 L 11,3.5 L 15,7.5 L 7,15" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>''',
        "notifications": '''    <path d="M 11,3.5 C 8,3.5 6,5.8 6,9 L 6,13.5 L 4,15.5 L 18,15.5 L 16,13.5 L 16,9 C 16,5.8 14,3.5 11,3.5 Z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/>
    <path d="M 9,16.5 A 2,2 0 0,0 13,16.5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>''',
        "display-brightness-symbolic": '''    <circle cx="11" cy="11" r="3.6" fill="none" stroke="currentColor" stroke-width="1.7"/>
    <path d="M 11,3 L 11,5 M 11,17 L 11,19 M 3,11 L 5,11 M 17,11 L 19,11 M 5.3,5.3 L 6.8,6.8 M 15.2,15.2 L 16.7,16.7 M 16.7,5.3 L 15.2,6.8 M 6.8,15.2 L 5.3,16.7" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>''',
    }
    for stem, body in status_icons.items():
        write_svg(os.path.join(status_dir, f"{stem}.svg"), symbolic_22(body, fg))
        count += 1
    count += make_symlinks(status_dir, {
        "network-wireless-connected-100": ["network-wireless-symbolic", "network-wireless-signal-excellent"],
        "network-wireless-connected-75": ["network-wireless-signal-good"],
        "network-wireless-connected-50": ["network-wireless-signal-ok"],
        "battery-full": ["battery-100", "battery-good"],
        "battery-060": ["battery-080", "battery-040"],
        "battery-low": ["battery-020", "battery-caution"],
        "battery-charging": ["battery-100-charging", "battery-080-charging", "battery-060-charging"],
        "notifications": ["notification-active", "notification-inactive"],
    })

    # --- actions/22 (Clean Material Rounded UI actions) ---
    act_dir = os.path.join(theme_root, "actions", "22")
    action_icons = {
        "search": '''    <circle cx="9.8" cy="9.8" r="5.5" fill="none" stroke="currentColor" stroke-width="1.8"/>
    <line x1="14" y1="14" x2="18.2" y2="18.2" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/>''',
        "window-close": '''    <path d="M 5.5,5.5 L 16.5,16.5 M 16.5,5.5 L 5.5,16.5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>''',
        "go-previous": '''    <path d="M 13.5,5.5 L 7.5,11 L 13.5,16.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>''',
        "go-next": '''    <path d="M 8.5,5.5 L 14.5,11 L 8.5,16.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>''',
        "go-up": '''    <path d="M 5.5,13.5 L 11,7.5 L 16.5,13.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>''',
        "go-down": '''    <path d="M 5.5,8.5 L 11,14.5 L 16.5,8.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>''',
        "go-home": '''    <path d="M 4,10.5 L 11,4.5 L 18,10.5 M 6,9.5 L 6,17.5 L 16,17.5 L 16,9.5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>''',
        "view-refresh": '''    <path d="M 17,11 A 6,6 0 1,1 15.2,6.8" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>
    <path d="M 15.5,3.5 L 16.2,7.5 L 12.2,7.2" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>''',
        "application-menu": '''    <line x1="4" y1="6.5" x2="18" y2="6.5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>
    <line x1="4" y1="11" x2="18" y2="11" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>
    <line x1="4" y1="15.5" x2="18" y2="15.5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>''',
        "configure": '''    <circle cx="11" cy="11" r="3" fill="none" stroke="currentColor" stroke-width="1.7"/>
    <path d="M 11,3.5 L 11,5.5 M 11,16.5 L 11,18.5 M 3.5,11 L 5.5,11 M 16.5,11 L 18.5,11 M 5.7,5.7 L 7.1,7.1 M 14.9,14.9 L 16.3,16.3 M 16.3,5.7 L 14.9,7.1 M 7.1,14.9 L 5.7,16.3" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>''',
        "system-shutdown": '''    <path d="M 7.2,6.2 A 6.2,6.2 0 1,0 14.8,6.2" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>
    <line x1="11" y1="3.5" x2="11" y2="10.5" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/>''',
        "system-reboot": '''    <path d="M 16.8,11 A 5.8,5.8 0 1,1 14.5,6.3" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>
    <path d="M 14.8,3.5 L 15.5,7.2 L 11.8,6.8" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>''',
        "system-suspend": '''    <path d="M 15.5,13.5 A 6,6 0 1,1 9.5,4.8 A 4.8,4.8 0 0,0 15.5,13.5 Z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/>''',
        "system-lock-screen": '''    <rect x="5.5" y="10" width="11" height="8.5" rx="2" fill="none" stroke="currentColor" stroke-width="1.7"/>
    <path d="M 8,10 L 8,7.2 A 3,3 0 0,1 14,7.2 L 14,10" fill="none" stroke="currentColor" stroke-width="1.7"/>''',
        "system-log-out": '''    <path d="M 12,4.5 L 6,4.5 C 4.9,4.5 4,5.4 4,6.5 L 4,15.5 C 4,16.6 4.9,17.5 6,17.5 L 12,17.5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>
    <path d="M 14.5,7.5 L 18,11 L 14.5,14.5 M 9,11 L 17.5,11" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>''',
        "list-add": '''    <path d="M 11,5 L 11,17 M 5,11 L 17,11" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/>''',
        "list-remove": '''    <line x1="5" y1="11" x2="17" y2="11" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/>''',
        "document-new": '''    <path d="M 6,3.5 L 13,3.5 L 17,7.5 L 17,18.5 L 6,18.5 Z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/>
    <path d="M 11.5,10 L 11.5,15 M 9,12.5 L 14,12.5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>''',
    }
    for stem, body in action_icons.items():
        write_svg(os.path.join(act_dir, f"{stem}.svg"), symbolic_22(body, fg))
        count += 1
    count += make_symlinks(act_dir, {
        "search": ["edit-find", "system-search"],
        "window-close": ["application-exit", "dialog-close"],
        "list-add": ["tab-new", "window-new"],
    })

    # --- devices/22 ---
    dev_dir = os.path.join(theme_root, "devices", "22")
    dev_icons = {
        "computer-laptop": '''    <rect x="4" y="5" width="14" height="9.5" rx="1.6" fill="none" stroke="currentColor" stroke-width="1.6"/>
    <line x1="2.5" y1="17" x2="19.5" y2="17" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>''',
        "drive-harddisk": '''    <rect x="4.5" y="4" width="13" height="14" rx="2" fill="none" stroke="currentColor" stroke-width="1.6"/>
    <circle cx="11" cy="10" r="3" fill="none" stroke="currentColor" stroke-width="1.5"/>
    <line x1="7.5" y1="15.2" x2="14.5" y2="15.2" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>''',
        "audio-headphones": '''    <path d="M 4.5,14 L 4.5,11 A 6.5,6.5 0 0,1 17.5,11 L 17.5,14" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>
    <rect x="3.5" y="12.5" width="3.2" height="5.5" rx="1.4" fill="currentColor"/>
    <rect x="15.3" y="12.5" width="3.2" height="5.5" rx="1.4" fill="currentColor"/>''',
    }
    for stem, body in dev_icons.items():
        write_svg(os.path.join(dev_dir, f"{stem}.svg"), symbolic_22(body, fg))
        count += 1
    count += make_symlinks(dev_dir, {
        "computer-laptop": ["computer"],
        "drive-harddisk": ["drive-removable-media"],
    })

    # --- categories/32 (Launcher categories) ---
    cat_dir = os.path.join(theme_root, "categories", "32")
    cat_icons = {
        "applications-all": circle_badge("#4285f4", "#1a73e8", '''  <circle cx="17" cy="17" r="3" fill="#ffffff"/>
  <circle cx="24" cy="17" r="3" fill="#ffffff"/>
  <circle cx="31" cy="17" r="3" fill="#ffffff"/>
  <circle cx="17" cy="24" r="3" fill="#ffffff"/>
  <circle cx="24" cy="24" r="3" fill="#ffffff"/>
  <circle cx="31" cy="24" r="3" fill="#ffffff"/>
  <circle cx="17" cy="31" r="3" fill="#ffffff"/>
  <circle cx="24" cy="31" r="3" fill="#ffffff"/>
  <circle cx="31" cy="31" r="3" fill="#ffffff"/>''', "catall"),
        "applications-internet": circle_badge("#1e88e5", "#1565c0", '''  <circle cx="24" cy="24" r="10.5" fill="none" stroke="#ffffff" stroke-width="2.2"/>
  <ellipse cx="24" cy="24" rx="5" ry="10.5" fill="none" stroke="#ffffff" stroke-width="1.8"/>
  <line x1="13.5" y1="24" x2="34.5" y2="24" stroke="#ffffff" stroke-width="1.8"/>''', "catnet"),
        "applications-office": circle_badge("#34a853", "#1e8e3e", '''  <rect x="15.5" y="13.5" width="17" height="21" rx="2.8" fill="#ffffff"/>
  <rect x="19" y="18.5" width="10" height="2" rx="1" fill="#1e8e3e"/>
  <rect x="19" y="23" width="10" height="2" rx="1" fill="#1e8e3e"/>
  <rect x="19" y="27.5" width="7" height="2" rx="1" fill="#1e8e3e"/>''', "catoff"),
        "applications-development": circle_badge("#5c6bc0", "#3949ab", '''  <path d="M 19,18 L 13.5,24 L 19,30 M 29,18 L 34.5,24 L 29,30 M 25.5,16.5 L 22.5,31.5" fill="none" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>''', "catdev"),
        "applications-graphics": circle_badge("#ec407a", "#c2185b", '''  <circle cx="24" cy="24" r="9.5" fill="none" stroke="#ffffff" stroke-width="2.2"/>
  <circle cx="20" cy="21" r="2" fill="#fbbc04"/>
  <circle cx="26.5" cy="19.5" r="2" fill="#8ab4f8"/>
  <circle cx="28" cy="25.5" r="2" fill="#81c995"/>''', "catgfx"),
        "applications-multimedia": circle_badge("#ff7043", "#d84315", '''  <path d="M 20,16.5 L 32,24 L 20,31.5 Z" fill="#ffffff" stroke="#ffffff" stroke-width="2" stroke-linejoin="round"/>''', "catmm"),
        "applications-utilities": circle_badge("#00acc1", "#00838f", '''  <path d="M 18,30 L 30,18 M 28,15 A 4.5,4.5 0 0,0 23,20 L 16.5,26.5 A 2.5,2.5 0 0,0 20,30 L 26.5,23.5 A 4.5,4.5 0 0,0 31.5,18.5" fill="none" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round"/>''', "catutl"),
        "applications-system": circle_badge("#5f6368", "#3c4043", '''  <circle cx="24" cy="24" r="7.5" fill="none" stroke="#ffffff" stroke-width="2.8"/>
  <circle cx="24" cy="24" r="2.6" fill="#ffffff"/>''', "catsys"),
    }
    for stem, svg in cat_icons.items():
        write_svg(os.path.join(cat_dir, f"{stem}.svg"), svg)
        count += 1
    count += make_symlinks(cat_dir, {
        "applications-all": ["applications-all-symbolic", "applications-other"],
        "applications-system": ["applications-system-symbolic"],
    })
    return count


def write_index_theme(theme_root: str, name: str, comment: str, inherits: str, include_apps: bool) -> None:
    if include_apps:
        dirs = "apps/scalable,places/scalable,places/22,mimetypes/scalable,preferences/scalable,devices/scalable,devices/22,emblems/22,status/22,actions/22,categories/32"
        sections = """[apps/scalable]
Context=Applications
Size=48
MinSize=16
MaxSize=512
Type=Scalable

[places/scalable]
Context=Places
Size=48
MinSize=24
MaxSize=512
Type=Scalable

[places/22]
Context=Places
Size=22
MinSize=16
MaxSize=24
Type=Scalable

[mimetypes/scalable]
Context=MimeTypes
Size=48
MinSize=16
MaxSize=512
Type=Scalable

[preferences/scalable]
Context=Applications
Size=48
MinSize=16
MaxSize=512
Type=Scalable

[devices/scalable]
Context=Devices
Size=48
MinSize=24
MaxSize=512
Type=Scalable

[devices/22]
Context=Devices
Size=22
MinSize=16
MaxSize=24
Type=Scalable

[emblems/22]
Context=Emblems
Size=22
MinSize=8
MaxSize=64
Type=Scalable

[status/22]
Context=Status
Size=22
MinSize=16
MaxSize=48
Type=Scalable

[actions/22]
Context=Actions
Size=22
MinSize=16
MaxSize=48
Type=Scalable

[categories/32]
Context=Categories
Size=32
MinSize=16
MaxSize=128
Type=Scalable
"""
    else:
        dirs = "places/scalable,places/22,status/22,actions/22,devices/22,categories/32"
        sections = """[places/scalable]
Context=Places
Size=48
MinSize=24
MaxSize=512
Type=Scalable

[places/22]
Context=Places
Size=22
MinSize=16
MaxSize=24
Type=Scalable

[status/22]
Context=Status
Size=22
MinSize=16
MaxSize=48
Type=Scalable

[actions/22]
Context=Actions
Size=22
MinSize=16
MaxSize=48
Type=Scalable

[devices/22]
Context=Devices
Size=22
MinSize=16
MaxSize=48
Type=Scalable

[categories/32]
Context=Categories
Size=32
MinSize=16
MaxSize=128
Type=Scalable
"""

    content = f"""[Icon Theme]
Name={name}
Comment={comment}
Inherits={inherits}
FollowsColorScheme=true
Example=folder-home
Directories={dirs}

{sections}"""
    os.makedirs(theme_root, exist_ok=True)
    with open(os.path.join(theme_root, "index.theme"), "w", encoding="utf-8") as f:
        f.write(content)


def main() -> None:
    # Build Light theme (complete adaptive circular apps, blue & colored folders, all 518 mimetypes, all 230 prefs, all 65 devices, all 33 emblems, light symbolics)
    write_index_theme(
        LIGHT_THEME,
        "GRID OS Material",
        "GRID OS Material You adaptive circular icons & Grid Blue folders for KDE Plasma 6",
        "breeze,hicolor",
        include_apps=True,
    )
    apps_dir = os.path.join(LIGHT_THEME, "apps", "scalable")
    places_l = os.path.join(LIGHT_THEME, "places", "scalable")
    places22_l = os.path.join(LIGHT_THEME, "places", "22")
    mime_dir = os.path.join(LIGHT_THEME, "mimetypes", "scalable")
    pref_dir = os.path.join(LIGHT_THEME, "preferences", "scalable")
    dev48_l = os.path.join(LIGHT_THEME, "devices", "scalable")
    dev22_l = os.path.join(LIGHT_THEME, "devices", "22")
    emb_dir = os.path.join(LIGHT_THEME, "emblems", "22")
    stat_l = os.path.join(LIGHT_THEME, "status", "22")
    act_l = os.path.join(LIGHT_THEME, "actions", "22")
    cat_l = os.path.join(LIGHT_THEME, "categories", "32")

    n_apps = build_app_icons(apps_dir) + ext.build_extended_apps(apps_dir)
    # Add plasma-symbolic alias in apps
    make_symlinks(apps_dir, {"start-here-gridos": ["plasma-symbolic"]})
    n_places_l = build_places_icons(places_l, places22_l, is_dark=False) + ext.build_extended_places(places_l, places22_l, is_dark=False)
    n_mime = build_mimetypes(mime_dir) + ext.build_extended_mimetypes(mime_dir)
    n_pref = build_preferences(pref_dir) + ext.build_extended_preferences(pref_dir)
    n_emb = ext.build_emblems(emb_dir)
    n_sym_l = (
        build_symbolic_sets(LIGHT_THEME, is_dark=False)
        + ext.build_extended_categories(cat_l)
        + ext.build_extended_devices(dev48_l, dev22_l, is_dark=False)
        + ext.build_extended_status(stat_l, is_dark=False)
        + ext.build_extended_actions(act_l, is_dark=False)
    )

    # Build Dark theme (lighter Material You blue folders + dark-mode symbolics + categories, inheriting colorful apps/mimes/prefs/devices/emblems from Light)
    write_index_theme(
        DARK_THEME,
        "GRID OS Material Dark",
        "GRID OS Material You adaptive circular icons for KDE Plasma 6 Dark Mode",
        "GridOS-Material,breeze-dark,hicolor",
        include_apps=False,
    )
    places_d = os.path.join(DARK_THEME, "places", "scalable")
    places22_d = os.path.join(DARK_THEME, "places", "22")
    dev22_d = os.path.join(DARK_THEME, "devices", "22")
    stat_d = os.path.join(DARK_THEME, "status", "22")
    act_d = os.path.join(DARK_THEME, "actions", "22")
    cat_d = os.path.join(DARK_THEME, "categories", "32")

    n_places_d = build_places_icons(places_d, places22_d, is_dark=True) + ext.build_extended_places(places_d, places22_d, is_dark=True)
    n_sym_d = (
        build_symbolic_sets(DARK_THEME, is_dark=True)
        + ext.build_extended_categories(cat_d)
        + ext.build_extended_devices(os.path.join(LIGHT_THEME, "devices", "scalable"), dev22_d, is_dark=True)
        + ext.build_extended_status(stat_d, is_dark=True)
        + ext.build_extended_actions(act_d, is_dark=True)
    )

    print(
        f"Built GridOS-Material (Light): apps={n_apps}, places={n_places_l}, mimetypes={n_mime}, prefs={n_pref}, emblems={n_emb}, sym/dev/cat={n_sym_l}"
    )
    print(f"Built GridOS-Material-Dark: places={n_places_d}, sym/dev/cat={n_sym_d} (inherits apps/mimes/prefs/devices/emblems + breeze-dark)")


if __name__ == "__main__":
    main()
