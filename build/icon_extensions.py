#!/usr/bin/env python3
"""Extended GRID OS Material You Icon Catalogs (Apps, Preferences, Categories, Devices, Places, Emblems, Mimetypes, Status, Actions).

Provides 100% coverage of Breeze's apps (331+), preferences (230), places (71),
devices (65), categories (19), emblems (33), mimetypes (518), plus 150+ popular
third-party Linux/dev/cloud apps and 500+ Material Rounded symbolic status/action icons
with full `-symbolic` KDE Plasma 6 system-tray compatibility.
"""

import os

# ---------------------------------------------------------------------------
# Helpers shared with build_icons.py
# ---------------------------------------------------------------------------

def circle_badge(bg_top: str, bg_bot: str, inner_svg: str, border_col: str = "#ffffff", border_op: str = "0.24") -> str:
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48">
  <circle cx="24" cy="25.2" r="21" fill="#000000" fill-opacity="0.14"/>
  <circle cx="24" cy="24" r="21" fill="{bg_top}"/>
  <path d="M 3,24 A 21,21 0 0,0 45,24 Z" fill="{bg_bot}" fill-opacity="0.28"/>
  <circle cx="24" cy="24" r="20.5" fill="none" stroke="{border_col}" stroke-opacity="{border_op}" stroke-width="1"/>
{inner_svg}
</svg>
'''


def white_badge(inner_svg: str) -> str:
    return circle_badge("#ffffff", "#e8eaed", inner_svg, border_col="#dadce0", border_op="0.90")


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
            if alias == target_stem or not alias:
                continue
            lp = os.path.join(directory, f"{alias}.svg")
            if os.path.lexists(lp):
                os.unlink(lp)
            os.symlink(target, lp)
            count += 1
    return count


def add_symbolic_symlinks(directory: str) -> int:
    """Create `<name>-symbolic.svg` -> `<name>.svg` for every non-symbolic icon in a 22px dir."""
    count = 0
    for fn in list(os.listdir(directory)):
        if not fn.endswith(".svg") or fn.endswith("-symbolic.svg"):
            continue
        sym_name = fn[:-4] + "-symbolic.svg"
        sym_path = os.path.join(directory, sym_name)
        if not os.path.lexists(sym_path):
            os.symlink(fn, sym_path)
            count += 1
    return count


# ---------------------------------------------------------------------------
# 1. EXTENDED BESPOKE APP ICONS + 100% BREEZE & POPULAR LINUX APP ALIASES
# ---------------------------------------------------------------------------

def build_extended_apps(apps_dir: str) -> int:
    extra_apps = {
        # Browsers & Web
        "brave-browser": circle_badge("#fb542b", "#d84315", '''  <path d="M 24,13 L 33,18 L 31,30 L 24,35 L 17,30 L 15,18 Z" fill="#ffffff"/>
  <path d="M 24,17 L 29,21 L 24,29 L 19,21 Z" fill="#fb542b"/>'''),
        "microsoft-edge": circle_badge("#0078d4", "#005a9e", '''  <path d="M 33.5,27 C 31.5,31.5 26.8,34 22,33.5 C 16.5,33 13,28.5 13.5,23 C 14,17.5 18.8,13.5 24.5,14 C 29.8,14.5 34,18.5 34,23.5 L 22,23.5 C 22,26.8 24.8,29 28.2,28.5 C 30.2,28.2 32,27.5 33.5,27 Z" fill="#50e6ff"/>
  <circle cx="22.5" cy="24.5" r="4.5" fill="#0078d4"/>'''),
        "opera": circle_badge("#ff1b2d", "#c4001d", '''  <ellipse cx="24" cy="24" rx="9" ry="11.5" fill="none" stroke="#ffffff" stroke-width="4.2"/>'''),
        "tor-browser": circle_badge("#7d4698", "#512da8", '''  <circle cx="24" cy="24" r="11" fill="none" stroke="#ffffff" stroke-width="2.4"/>
  <path d="M 24,13 A 11,11 0 0,1 24,35" fill="none" stroke="#d1c4e9" stroke-width="2.4"/>
  <path d="M 24,17 A 7,7 0 0,1 24,31" fill="none" stroke="#ffffff" stroke-width="2.4"/>
  <circle cx="24" cy="24" r="3" fill="#ffffff"/>'''),
        "plasma-browser-integration": circle_badge("#4285f4", "#1a73e8", '''  <circle cx="24" cy="24" r="10.5" fill="none" stroke="#ffffff" stroke-width="2.4"/>
  <circle cx="24" cy="24" r="4" fill="#ffffff"/>
  <circle cx="32.5" cy="15.5" r="3" fill="#fbbc04"/>'''),

        # Dev, Containers, Databases & Git
        "docker": circle_badge("#2496ed", "#0d6efd", '''  <path d="M 12,26 C 12,31 16.5,34 23,34 C 29.5,34 34.5,30.5 36,25 L 12,25 Z" fill="#ffffff"/>
  <rect x="15" y="20.5" width="3.8" height="3.5" rx="0.6" fill="#ffffff"/>
  <rect x="20" y="20.5" width="3.8" height="3.5" rx="0.6" fill="#ffffff"/>
  <rect x="25" y="20.5" width="3.8" height="3.5" rx="0.6" fill="#ffffff"/>
  <rect x="20" y="16" width="3.8" height="3.5" rx="0.6" fill="#bbdefb"/>
  <rect x="25" y="16" width="3.8" height="3.5" rx="0.6" fill="#bbdefb"/>'''),
        "kdevelop": circle_badge("#26a69a", "#00695c", '''  <circle cx="24" cy="24" r="10" fill="none" stroke="#ffffff" stroke-width="3"/>
  <path d="M 20,20 L 28,24 L 20,28 Z" fill="#ffffff"/>'''),
        "git": circle_badge("#f05032", "#c62828", '''  <circle cx="19" cy="17.5" r="3" fill="#ffffff"/>
  <circle cx="19" cy="30.5" r="3" fill="#ffffff"/>
  <circle cx="30" cy="22" r="3" fill="#ffffff"/>
  <line x1="19" y1="20.5" x2="19" y2="27.5" stroke="#ffffff" stroke-width="2.4"/>
  <path d="M 19,20.5 C 19,24 27,24 30,22" fill="none" stroke="#ffffff" stroke-width="2.4"/>'''),
        "dbeaver": circle_badge("#6d4c41", "#4e342e", '''  <ellipse cx="24" cy="17" rx="9" ry="3.5" fill="#ffffff"/>
  <path d="M 15,17 L 15,31 C 15,33 19,34.5 24,34.5 C 29,34.5 33,33 33,31 L 33,17" fill="none" stroke="#ffffff" stroke-width="2.4"/>
  <path d="M 15,24 C 15,26 19,27.5 24,27.5 C 29,27.5 33,26 33,24" fill="none" stroke="#ffffff" stroke-width="2.2"/>'''),
        "postman": circle_badge("#ff6c37", "#e64a19", '''  <path d="M 15,24 L 33,15 L 28,33 L 23,26 Z" fill="#ffffff"/>'''),
        "kdiff3": circle_badge("#5c6bc0", "#3949ab", '''  <rect x="13" y="14" width="9" height="20" rx="2" fill="#ffffff"/>
  <rect x="26" y="14" width="9" height="20" rx="2" fill="#c5cae9"/>
  <line x1="15.5" y1="19" x2="19.5" y2="19" stroke="#3949ab" stroke-width="2"/>
  <line x1="28.5" y1="24" x2="32.5" y2="24" stroke="#3949ab" stroke-width="2"/>'''),
        "okteta": circle_badge("#455a64", "#263238", '''  <text x="24" y="22.5" text-anchor="middle" font-family="Noto Sans Mono, monospace" font-weight="700" font-size="9.5" fill="#81c995">0F 4A</text>
  <text x="24" y="32" text-anchor="middle" font-family="Noto Sans Mono, monospace" font-weight="700" font-size="9.5" fill="#8ab4f8">C2 9E</text>'''),
        "wireshark": circle_badge("#1679a7", "#0d47a1", '''  <path d="M 13,30 L 35,30 M 17,30 C 17,21 22,15 29,14 C 26,19 26,24 29,30" fill="none" stroke="#ffffff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'''),
        "filezilla": circle_badge("#bf360c", "#870000", '''  <path d="M 16,32 L 20,15 L 32,15 M 18.5,22.5 L 30.5,22.5 L 24,31.5 L 32,31.5" fill="none" stroke="#ffffff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'''),
        "remmina": circle_badge("#26a69a", "#00695c", '''  <rect x="13" y="15" width="22" height="15" rx="2.5" fill="none" stroke="#ffffff" stroke-width="2.4"/>
  <path d="M 19,20 L 23,22.5 L 19,25 M 29,25 L 25,22.5 L 29,20" fill="none" stroke="#ffffff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
  <line x1="19" y1="33.5" x2="29" y2="33.5" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round"/>'''),
        "virtualbox": circle_badge("#1e88e5", "#1565c0", '''  <rect x="13" y="13" width="22" height="22" rx="4" fill="none" stroke="#ffffff" stroke-width="2.4"/>
  <path d="M 15,24 L 19,24 L 21.5,30 L 25,17 L 28,26 L 30.5,21 L 33,24" fill="none" stroke="#ffffff" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"/>'''),
        "android-studio": circle_badge("#3ddc84", "#00a152", '''  <path d="M 17,27 A 7,7 0 0,1 31,27 Z" fill="#ffffff"/>
  <line x1="19.5" y1="19" x2="17" y2="15" stroke="#ffffff" stroke-width="2" stroke-linecap="round"/>
  <line x1="28.5" y1="19" x2="31" y2="15" stroke="#ffffff" stroke-width="2" stroke-linecap="round"/>
  <circle cx="21.2" cy="24" r="1.2" fill="#00a152"/>
  <circle cx="26.8" cy="24" r="1.2" fill="#00a152"/>
  <rect x="17" y="29" width="14" height="3" rx="1.5" fill="#ffffff"/>'''),

        # Communication, Social & News
        "whatsapp": circle_badge("#25d366", "#128c7e", '''  <circle cx="24" cy="23.5" r="10" fill="none" stroke="#ffffff" stroke-width="2.6"/>
  <path d="M 15,32.5 L 17.5,27.5 L 21,30.5 Z" fill="#ffffff"/>
  <path d="M 20,20 C 20,24.5 23.5,28 28,28" fill="none" stroke="#ffffff" stroke-width="2.6" stroke-linecap="round"/>'''),
        "zoom": circle_badge("#2d8cff", "#1a73e8", '''  <rect x="13" y="17.5" width="15" height="13" rx="3" fill="#ffffff"/>
  <path d="M 29.5,21.5 L 35.5,18 L 35.5,30 L 29.5,26.5 Z" fill="#ffffff"/>'''),
        "akregator": circle_badge("#ff9800", "#ef6c00", '''  <circle cx="17.5" cy="30.5" r="2.6" fill="#ffffff"/>
  <path d="M 15,23 A 10,10 0 0,1 25,33" fill="none" stroke="#ffffff" stroke-width="2.8" stroke-linecap="round"/>
  <path d="M 15,16 A 17,17 0 0,1 32,33" fill="none" stroke="#ffffff" stroke-width="2.8" stroke-linecap="round"/>'''),
        "konversation": circle_badge("#42a5f5", "#1976d2", '''  <path d="M 14,17 C 14,15.3 15.3,14 17,14 L 31,14 C 32.7,14 34,15.3 34,17 L 34,26 C 34,27.7 32.7,29 31,29 L 21,29 L 16,34 L 16,29 L 17,29 C 15.3,29 14,27.7 14,26 Z" fill="#ffffff"/>
  <circle cx="20" cy="21.5" r="1.7" fill="#1976d2"/>
  <circle cx="24" cy="21.5" r="1.7" fill="#1976d2"/>
  <circle cx="28" cy="21.5" r="1.7" fill="#1976d2"/>'''),
        "crow-translate": circle_badge("#4285f4", "#1a73e8", '''  <text x="19" y="25" text-anchor="middle" font-family="Noto Sans, sans-serif" font-weight="700" font-size="12" fill="#ffffff">A</text>
  <text x="29.5" y="32" text-anchor="middle" font-family="Noto Sans, sans-serif" font-weight="700" font-size="11" fill="#d3e3fd">文</text>'''),

        # Finance, Notes, Productivity & Education
        "kmymoney": circle_badge("#2e7d32", "#1b5e20", '''  <circle cx="24" cy="24" r="10.5" fill="none" stroke="#ffffff" stroke-width="2.4"/>
  <text x="24" y="29" text-anchor="middle" font-family="Noto Sans, sans-serif" font-weight="700" font-size="14" fill="#ffffff">€</text>'''),
        "kalarm": circle_badge("#ef5350", "#c62828", '''  <circle cx="24" cy="25" r="9.5" fill="none" stroke="#ffffff" stroke-width="2.4"/>
  <path d="M 24,20 L 24,25.5 L 28,27.5" fill="none" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round"/>
  <path d="M 15,16 L 19,13 M 33,16 L 29,13" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round"/>'''),
        "zanshin": circle_badge("#26a69a", "#00796b", '''  <rect x="14" y="14" width="20" height="20" rx="4" fill="none" stroke="#ffffff" stroke-width="2.4"/>
  <path d="M 19,24.5 L 22.5,28 L 29.5,20" fill="none" stroke="#ffffff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'''),
        "calibre": circle_badge("#8d6e63", "#5d4037", '''  <path d="M 14,16 C 18,14.5 22,15.5 24,17.5 C 26,15.5 30,14.5 34,16 L 34,32 C 30,30.5 26,31.5 24,33.5 C 22,31.5 18,30.5 14,32 Z" fill="#ffffff"/>
  <line x1="24" y1="17.5" x2="24" y2="33" stroke="#5d4037" stroke-width="1.8"/>'''),
        "kstars": circle_badge("#283593", "#1a237e", '''  <path d="M 24,13 L 26.8,20.5 L 34.5,21 L 28.5,26 L 30.5,33.5 L 24,29 L 17.5,33.5 L 19.5,26 L 13.5,21 L 21.2,20.5 Z" fill="#fbbc04"/>'''),
        "kalzium": circle_badge("#00acc1", "#006064", '''  <ellipse cx="24" cy="24" rx="11" ry="4.5" fill="none" stroke="#ffffff" stroke-width="1.9"/>
  <ellipse cx="24" cy="24" rx="11" ry="4.5" fill="none" stroke="#ffffff" stroke-width="1.9" transform="rotate(60 24 24)"/>
  <ellipse cx="24" cy="24" rx="11" ry="4.5" fill="none" stroke="#ffffff" stroke-width="1.9" transform="rotate(120 24 24)"/>
  <circle cx="24" cy="24" r="2.6" fill="#ffffff"/>'''),
        "kgeography": circle_badge("#1e88e5", "#1565c0", '''  <circle cx="24" cy="24" r="10.5" fill="#4285f4" stroke="#ffffff" stroke-width="2.2"/>
  <path d="M 17,20 C 20,18 23,21 22,25 C 20,27 17,26 16,23 Z M 26,18 C 29,18 32,21 31,26 C 28,28 26,25 26,22 Z" fill="#81c995"/>'''),
        "labplot2": circle_badge("#3949ab", "#283593", '''  <path d="M 14,32 L 14,15 M 14,32 L 34,32" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round"/>
  <path d="M 16,29 C 19,20 23,18 26,24 C 28.5,28 31,22 33,17" fill="none" stroke="#8ab4f8" stroke-width="2.4" stroke-linecap="round"/>'''),

        # Graphics, Photo, Camera & Video
        "kamoso": circle_badge("#ec407a", "#ad1457", '''  <rect x="13" y="17" width="22" height="16" rx="3.5" fill="#ffffff"/>
  <path d="M 19,17 L 20.5,14 L 27.5,14 L 29,17 Z" fill="#ffffff"/>
  <circle cx="24" cy="25" r="4.8" fill="#ec407a"/>
  <circle cx="24" cy="25" r="2.2" fill="#ffffff"/>'''),
        "kcolorchooser": circle_badge("#ab47bc", "#6a1b9a", '''  <path d="M 16,32 L 21,31 L 31,21 L 27,17 L 17,27 Z" fill="#ffffff"/>
  <path d="M 27,17 L 30,14 C 31,13 33,15 32,16 L 29,19" fill="#fbbc04"/>'''),
        "kolourpaint": circle_badge("#ef5350", "#c62828", '''  <circle cx="24" cy="24" r="10.5" fill="#ffffff"/>
  <circle cx="20" cy="20" r="2.2" fill="#ea4335"/>
  <circle cx="27" cy="19" r="2.2" fill="#4285f4"/>
  <circle cx="29" cy="25.5" r="2.2" fill="#34a853"/>
  <circle cx="22" cy="28" r="2.2" fill="#fbbc04"/>'''),
        "kdenlive": circle_badge("#5c6bc0", "#283593", '''  <line x1="24" y1="13" x2="24" y2="35" stroke="#ea4335" stroke-width="2.4" stroke-linecap="round"/>
  <rect x="13" y="17" width="9" height="4.5" rx="1.5" fill="#ffffff"/>
  <rect x="15" y="24" width="7" height="4.5" rx="1.5" fill="#8ab4f8"/>
  <rect x="26" y="20" width="9" height="4.5" rx="1.5" fill="#81c995"/>
  <rect x="26" y="27" width="7" height="4.5" rx="1.5" fill="#ffffff"/>'''),
        "k3b": circle_badge("#546e7a", "#37474f", '''  <circle cx="24" cy="24" r="11" fill="#ffffff"/>
  <circle cx="24" cy="24" r="3.6" fill="#37474f"/>
  <path d="M 24,13 A 11,11 0 0,1 35,24 L 27.6,24 A 3.6,3.6 0 0,0 24,20.4 Z" fill="#8ab4f8"/>'''),

        # System, Security, Files & Utilities
        "kleopatra": circle_badge("#1e8e3e", "#137333", '''  <circle cx="20" cy="24" r="5" fill="none" stroke="#ffffff" stroke-width="2.6"/>
  <path d="M 25,24 L 35,24 M 31,24 L 31,28 M 34,24 L 34,27" stroke="#ffffff" stroke-width="2.6" stroke-linecap="round"/>'''),
        "plasmavault": circle_badge("#1a73e8", "#0d47a1", '''  <rect x="14" y="21" width="20" height="13.5" rx="3" fill="#ffffff"/>
  <path d="M 18,21 L 18,17 A 6,6 0 0,1 30,17 L 30,21" fill="none" stroke="#ffffff" stroke-width="2.8"/>
  <circle cx="24" cy="27.5" r="2.2" fill="#1a73e8"/>'''),
        "accessories-character-map": circle_badge("#7e57c2", "#512da8", '''  <text x="24" y="30.5" text-anchor="middle" font-family="Noto Sans, sans-serif" font-weight="700" font-size="19" fill="#ffffff">Ω</text>'''),
        "utilities-log-viewer": circle_badge("#5f6368", "#3c4043", '''  <rect x="14" y="13" width="20" height="22" rx="3" fill="#ffffff"/>
  <rect x="17" y="17" width="14" height="2" rx="1" fill="#1a73e8"/>
  <rect x="17" y="21.5" width="10" height="2" rx="1" fill="#5f6368"/>
  <rect x="17" y="26" width="13" height="2" rx="1" fill="#ea4335"/>
  <rect x="17" y="30.5" width="8" height="2" rx="1" fill="#5f6368"/>'''),
        "kruler": circle_badge("#fbbc04", "#f29900", '''  <rect x="12" y="18" width="24" height="12" rx="2.5" fill="#ffffff"/>
  <path d="M 16,18 L 16,23 M 20,18 L 20,25 M 24,18 L 24,23 M 28,18 L 28,25 M 32,18 L 32,23" stroke="#f29900" stroke-width="2" stroke-linecap="round"/>'''),
        "calamares": circle_badge("#1a73e8", "#1557b0", '''  <circle cx="24" cy="24" r="10.5" fill="none" stroke="#ffffff" stroke-width="2.4"/>
  <line x1="24" y1="17.5" x2="24" y2="27.5" stroke="#ffffff" stroke-width="2.6" stroke-linecap="round"/>
  <path d="M 19.5,23.5 L 24,28.5 L 28.5,23.5" fill="none" stroke="#ffffff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'''),
        "wayland": circle_badge("#fbbc04", "#e37400", '''  <path d="M 14.5,17 L 19,31 L 24,20 L 29,31 L 33.5,17" fill="none" stroke="#ffffff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'''),
        "xorg": circle_badge("#5f6368", "#303134", '''  <path d="M 16,16 L 32,32 M 32,16 L 16,32" stroke="#ffffff" stroke-width="3.2" stroke-linecap="round"/>'''),
        "tools-check-spelling": circle_badge("#34a853", "#1e8e3e", '''  <text x="24" y="24.5" text-anchor="middle" font-family="Noto Sans, sans-serif" font-weight="700" font-size="11" fill="#ffffff">ABC</text>
  <path d="M 18,29.5 L 22,33 L 30,26" fill="none" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'''),
        "redshift-status-on": circle_badge("#f9ab00", "#e37400", '''  <path d="M 28.5,29.5 A 9,9 0 1,1 20,15.5 A 7.2,7.2 0 0,0 28.5,29.5 Z" fill="#ffffff"/>'''),
        "network-wireless-hotspot": circle_badge("#1a73e8", "#0d47a1", '''  <circle cx="24" cy="26" r="2.6" fill="#ffffff"/>
  <path d="M 18.5,29 A 7,7 0 1,1 29.5,29" fill="none" stroke="#ffffff" stroke-width="2.3" stroke-linecap="round"/>
  <path d="M 15,32 A 11.5,11.5 0 1,1 33,32" fill="none" stroke="#ffffff" stroke-width="2.3" stroke-linecap="round"/>'''),
        "preferences-desktop-emoticons": circle_badge("#fbbc04", "#f29900", '''  <circle cx="24" cy="24" r="10.5" fill="none" stroke="#ffffff" stroke-width="2.2"/>
  <circle cx="20.5" cy="21.5" r="1.6" fill="#ffffff"/>
  <circle cx="27.5" cy="21.5" r="1.6" fill="#ffffff"/>
  <path d="M 19,26.5 C 20.5,29.5 27.5,29.5 29,26.5" fill="none" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round"/>'''),
        "ox": circle_badge("#1e88e5", "#1565c0", '''  <text x="24" y="29" text-anchor="middle" font-family="Noto Sans, sans-serif" font-weight="700" font-size="14" fill="#ffffff">OX</text>'''),
    }

    for stem, svg in extra_apps.items():
        write_svg(os.path.join(apps_dir, f"{stem}.svg"), svg)

    # Massive symlink map covering ALL 331 Breeze apps + 150+ popular Linux apps
    extra_aliases = {
        "internet-web-browser": ["konqueror", "qupzilla", "rekonq", "zen-browser", "floorp", "waterfox", "librewolf", "org.kde.falkon", "falkon", "vivaldi-stable"],
        "brave-browser": ["brave"],
        "microsoft-edge": ["microsoft-edge-stable", "edge"],
        "org.kde.dolphin": ["krusader_user", "krusader_root", "krename", "org.kde.krename", "smb4k"],
        "utilities-terminal": ["yakuake", "terminator", "tilix", "foot", "ghostty", "tmux"],
        "systemsettings": ["breeze-settings", "kwin", "kuser", "kdeapp", "homerun", "latte-dock", "plank", "plasma-nano", "ntfs-config", "fingerprint-gui"],
        "plasmadiscover": ["apper", "muon", "muondiscover", "flatseal", "gnome-software", "pamac-manager"],
        "accessories-calculator": ["kalgebra", "org.kde.kalgebra", "kalgebrabackend", "cantor", "org.kde.cantor", "octave", "octavebackend", "juliabackend", "kmplot", "org.kde.kmplot", "kbruch", "org.kde.kbruch", "kig", "org.kde.kig"],
        "kate": ["kile", "org.kde.kile", "nota", "org.kde.nota", "buho", "org.kde.nota", "geany", "mousepad", "pluma", "leafpad"],
        "kwrite": ["knotes", "knotes-symbolic", "org.kde.knotes", "notion", "logseq", "joplin"],
        "okular": ["graphics-viewer-document", "skanpage", "foliate", "mupdf"],
        "org.kde.koko": ["digikam", "org.kde.digikam", "showfoto", "kphotoalbum", "org.kde.kphotoalbum", "kimagemapeditor", "photolayoutseditor", "kipi-dngconverter", "kipi-expoblending", "kipi-panorama"],
        "spectacle": ["accessories-screenshot-tool", "ksnapshot", "org.xfce.screenshooter"],
        "vlc": ["kaffeine", "kmplayer", "plasma-media-center", "stremio", "kodi", "plex", "jellyfin", "handbrake", "subtitlecomposer"],
        "juk": ["org.kde.juk", "amarok", "org.kde.amarok", "vvave", "org.kde.vvave", "minuet", "org.kde.minuet", "kwave", "phonon-gstreamer", "multimedia-volume-control", "kmix", "elisa-symbolic"],
        "kmail": ["mail-client", "kube-mail", "ktnef", "blogilo", "kblogger"],
        "korganizer": ["calindori", "korg-todo", "korgac", "plan", "planner", "planwork", "kplato", "calligraplan", "calligraplanwork", "org.kde.kongress"],
        "krunner": ["org.kde.kfind"],
        "org.kde.kontact": ["kontact", "kaddressbook"],
        "libreoffice-writer": ["calligrawords", "words", "kword", "abiword"],
        "libreoffice-calc": ["calligrasheets", "sheets", "kspread", "gnumeric"],
        "libreoffice-impress": ["calligrastage", "stage", "kpresenter"],
        "libreoffice-draw": ["calligrakarbon", "karbon", "kchart", "kxstitch", "org.kde.kxstitch", "symboleditor"],
        "ark": ["utilities-file-archiver"],
        "utilities-system-monitor": ["ksysguardd", "utilities-energy-monitor", "kcachegrind", "org.kde.kcachegrind", "massif-visualizer", "org.kde.massif-visualizer", "mission-center", "stacer"],
        "partitionmanager": ["kfloppy"],
        "kwalletmanager": ["kwalletmanager2", "org.kde.kwalletmanager5"],
        "kleopatra": ["org.kde.kleopatra", "seahorse"],
        "kdevelop": ["org.kde.kdevelop", "kapptemplate", "kde-builder", "kdesrc-build", "kuiviewer", "org.kde.kuiviewer", "umbrello", "org.kde.umbrello", "cuttlefish", "org.kde.Ikona", "org.kde.iconexplorer", "kirigami-gallery"],
        "git": ["cervisia", "kdesvn", "gitkraken", "github-desktop", "sublime-merge"],
        "kdiff3": ["org.kde.kdiff3", "kompare", "meld"],
        "okteta": ["org.kde.okteta"],
        "dbeaver": ["kexi", "calligrakexi", "sqlitebrowser", "pgadmin4"],
        "remmina": ["krdc", "org.kde.krdc", "krfb", "org.kde.krfb", "anydesk", "rustdesk", "teamviewer"],
        "virtualbox": ["virt-manager", "vmware-workstation", "boxes", "org.gnome.Boxes"],
        "docker": ["podman-desktop", "rancher-desktop"],
        "code": ["jetbrains-pycharm", "jetbrains-webstorm", "jetbrains-clion", "jetbrains-goland", "zed", "lapce"],
        "ktorrent": ["org.kde.ktorrent", "kget", "org.kde.kget"],
        "akregator": ["org.kde.akregator", "alligator", "org.kde.alligator", "planetkde"],
        "konversation": ["org.kde.konversation", "kopete", "org.kde.kopete", "choqok", "org.kde.neochat", "neochat", "telepathy-kde", "kde-im-log-viewer", "internet-telephony", "pidgin", "hexchat"],
        "crow-translate": ["org.kde.CrowTranslate.svg", "lokalize", "org.kde.lokalize", "artikulate", "org.kde.artikulate", "kiten", "org.kde.kiten", "parley", "kanagram", "org.kde.kanagram", "khangman", "org.kde.khangman", "ktouch", "org.kde.ktouch", "anki"],
        "kmymoney": ["skrooge", "skrooge-black", "skrooge-initial", "org.kde.skrooge", "gnucash"],
        "kalarm": ["kronometer", "org.kde.kronometer", "ktimer", "ktimetracker", "org.kde.ktimetracker", "kteatime", "org.kde.kteatime"],
        "kstars": ["org.kde.kstars", "step", "rocs"],
        "kalzium": ["org.kde.kalzium"],
        "kgeography": ["org.kde.kgeography", "puremaps", "ktrip", "org.kde.ktrip", "marble"],
        "labplot2": ["labplot", "org.kde.labplot2"],
        "kamoso": ["org.kde.kamoso", "cheese", "webcamoid"],
        "kcolorchooser": ["org.kde.kcolorchooser"],
        "kolourpaint": ["org.kde.kolourpaint", "krita", "org.kde.krita", "mypaint", "pinta"],
        "kdenlive": ["org.kde.kdenlive", "shotcut", "openshot", "davinci-resolve"],
        "org.gnome.SimpleScan": ["skanlite", "org.kde.skanlite", "scanner", "xsane"],
        "rpi-imager": ["usb-creator-kde", "balena-etcher", "ventoy"],
        "calamares": ["org.fedoraproject.AnacondaInstaller", "ubiquity-kde"],
        "kruler": ["org.kde.kruler"],
        "utilities-log-viewer": ["org.kde.kjournaldbrowser"],
        "network-vpn": ["firewall-config", "network-manager", "protonvpn", "tailscale", "wireguard"],
        "help-browser": ["system-help"],
        "smartphone": ["plasma-mobile-phone"],
        "sweeper": ["bleachbit"],
        "kup": ["timeshift", "deja-dup", "syncthing"],
        "applications-games": [
            "blinken", "org.kde.blinken", "bomber", "org.kde.bomber", "bovo", "org.kde.bovo",
            "fifteenpuzzle", "gcompris-qt", "granatier", "org.kde.granatier", "kajongg",
            "kapman", "org.kde.kapman", "katomic", "org.kde.katomic", "kblackbox", "org.kde.kblackbox",
            "kblocks", "org.kde.kblocks", "kbreakout", "org.kde.kbreakout", "kdiamond", "org.kde.kdiamond",
            "kfourinline", "org.kde.kfourinline", "kiriki", "org.kde.kiriki", "kirogi",
            "kjumpingcube", "org.kde.kjumpingcube", "klines", "kmahjongg", "knights", "org.kde.knights",
            "kolf", "org.kde.kolf", "kpat", "org.kde.kpat", "kshisen", "ksirk", "org.kde.ksirk",
            "skladnik", "minecraft", "retroarch", "prismlauncher", "xonotic",
        ],
    }
    lc = make_symlinks(apps_dir, extra_aliases)
    return len(extra_apps) + lc


# ---------------------------------------------------------------------------
# 2. COMPLETE SYSTEM SETTINGS PREFERENCES (ALL 230 BREEZE NAMES!)
# ---------------------------------------------------------------------------

def build_extended_preferences(pref_dir: str) -> int:
    extra_prefs = {
        "preferences-desktop-activities": circle_badge("#4285f4", "#1967d2", '''  <rect x="13" y="15" width="9.5" height="8" rx="2" fill="#ffffff"/>
  <rect x="25.5" y="15" width="9.5" height="8" rx="2" fill="#d3e3fd"/>
  <rect x="13" y="25.5" width="9.5" height="8" rx="2" fill="#d3e3fd"/>
  <rect x="25.5" y="25.5" width="9.5" height="8" rx="2" fill="#ffffff"/>'''),
        "preferences-desktop-baloo": circle_badge("#4285f4", "#1a73e8", '''  <circle cx="22" cy="22" r="7" fill="none" stroke="#ffffff" stroke-width="2.6"/>
  <line x1="27" y1="27" x2="34" y2="34" stroke="#ffffff" stroke-width="3" stroke-linecap="round"/>'''),
        "preferences-desktop-default-applications": circle_badge("#34a853", "#1e8e3e", '''  <path d="M 24,13.5 L 26.8,20.5 L 34,21.2 L 28.5,26 L 30.2,33.2 L 24,29.5 L 17.8,33.2 L 19.5,26 L 14,21.2 L 21.2,20.5 Z" fill="#ffffff"/>'''),
        "preferences-desktop-feedback": circle_badge("#26a69a", "#00796b", '''  <path d="M 14,16 C 14,14.9 14.9,14 16,14 L 32,14 C 33.1,14 34,14.9 34,16 L 34,27 C 34,28.1 33.1,29 32,29 L 21,29 L 16,34 L 16,29 C 14.9,29 14,28.1 14,27 Z" fill="#ffffff"/>
  <rect x="18" y="18.5" width="12" height="2.2" rx="1" fill="#00796b"/>
  <rect x="18" y="23" width="8" height="2.2" rx="1" fill="#00796b"/>'''),
        "preferences-desktop-filetype-association": circle_badge("#5c6bc0", "#3949ab", '''  <rect x="14" y="13" width="12" height="16" rx="2" fill="#ffffff"/>
  <rect x="22" y="19" width="12" height="16" rx="2" fill="#c5cae9"/>'''),
        "preferences-desktop-gaming": circle_badge("#34a853", "#1e8e3e", '''  <rect x="12.5" y="18" width="23" height="12" rx="6" fill="#ffffff"/>
  <path d="M 18.5,21.5 L 18.5,26.5 M 16,24 L 21,24" stroke="#1e8e3e" stroke-width="2" stroke-linecap="round"/>
  <circle cx="29" cy="22.5" r="1.4" fill="#ea4335"/>
  <circle cx="31.5" cy="25" r="1.4" fill="#4285f4"/>'''),
        "preferences-desktop-thunderbolt": circle_badge("#1a73e8", "#0d47a1", '''  <path d="M 26,12.5 L 17,24.5 L 23.5,24.5 L 21,35.5 L 31,22.5 L 24.5,22.5 Z" fill="#ffffff"/>'''),
        "preferences-devices-printer": circle_badge("#607d8b", "#455a64", '''  <rect x="17.5" y="13" width="13" height="6.5" rx="1.2" fill="#e8eaed"/>
  <rect x="13" y="19" width="22" height="10.5" rx="2.5" fill="#ffffff"/>
  <rect x="17.5" y="26" width="13" height="8.5" rx="1.2" fill="#d3e3fd"/>'''),
        "preferences-smart-status": circle_badge("#00acc1", "#00838f", '''  <rect x="15" y="13" width="18" height="22" rx="3" fill="#ffffff"/>
  <path d="M 19,25 L 22.5,28.5 L 29.5,20.5" fill="none" stroke="#00838f" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'''),
        "preferences-system-session-services": circle_badge("#5f6368", "#3c4043", '''  <circle cx="24" cy="24" r="9.5" fill="none" stroke="#ffffff" stroke-width="2.5"/>
  <path d="M 21.5,19.5 L 29,24 L 21.5,28.5 Z" fill="#ffffff"/>'''),
        "preferences-web-browser-shortcuts": circle_badge("#4285f4", "#1565c0", '''  <circle cx="24" cy="24" r="10" fill="none" stroke="#ffffff" stroke-width="2.2"/>
  <ellipse cx="24" cy="24" rx="4.5" ry="10" fill="none" stroke="#ffffff" stroke-width="1.8"/>
  <line x1="14" y1="24" x2="34" y2="24" stroke="#ffffff" stroke-width="1.8"/>'''),
        "preferences-security": circle_badge("#1e8e3e", "#137333", '''  <path d="M 24,13 L 33,17 L 33,24.5 C 33,29.5 29,33.5 24,35.5 C 19,33.5 15,29.5 15,24.5 L 15,17 Z" fill="#ffffff"/>
  <path d="M 20,24.5 L 23,27.5 L 28.5,21.5" fill="none" stroke="#1e8e3e" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'''),
        "preferences-desktop-accessibility": circle_badge("#1a73e8", "#0d47a1", '''  <circle cx="24" cy="16" r="2.6" fill="#ffffff"/>
  <line x1="15.5" y1="21" x2="32.5" y2="21" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round"/>
  <path d="M 24,21 L 24,27 L 20,34 M 24,27 L 28,34" fill="none" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'''),
        "preferences-virtualization-vm": circle_badge("#7e57c2", "#512da8", '''  <path d="M 24,13 L 33.5,18.5 L 33.5,29.5 L 24,35 L 14.5,29.5 L 14.5,18.5 Z" fill="none" stroke="#ffffff" stroke-width="2.3" stroke-linejoin="round"/>
  <path d="M 14.5,18.5 L 24,24 L 33.5,18.5 M 24,24 L 24,35" fill="none" stroke="#ffffff" stroke-width="2.2"/>'''),
        "preferences-system-backup": circle_badge("#26a69a", "#00695c", '''  <path d="M 16,24 A 8,8 0 1,1 24,32" fill="none" stroke="#ffffff" stroke-width="2.6" stroke-linecap="round"/>
  <path d="M 13.5,22.5 L 16,25.5 L 19,22.5" fill="none" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'''),
        "preferences-system-disks": circle_badge("#546e7a", "#37474f", '''  <rect x="15" y="13" width="18" height="22" rx="3" fill="#ffffff"/>
  <circle cx="24" cy="22" r="5" fill="none" stroke="#1a73e8" stroke-width="2.4"/>
  <circle cx="24" cy="22" r="1.6" fill="#37474f"/>'''),
        "preferences-devices-cpu": circle_badge("#455a64", "#263238", '''  <rect x="17" y="17" width="14" height="14" rx="2.5" fill="#ffffff"/>
  <rect x="20.5" y="20.5" width="7" height="7" rx="1" fill="#1a73e8"/>
  <path d="M 20,13 L 20,16 M 24,13 L 24,16 M 28,13 L 28,16 M 20,32 L 20,35 M 24,32 L 24,35 M 28,32 L 28,35 M 13,20 L 16,20 M 13,24 L 16,24 M 13,28 L 16,28 M 32,20 L 35,20 M 32,24 L 35,24 M 32,28 L 35,28" stroke="#ffffff" stroke-width="2" stroke-linecap="round"/>'''),
        "preferences-plugin": circle_badge("#00acc1", "#00838f", '''  <path d="M 16,18 L 21,18 A 2.5,2.5 0 0,1 26,18 L 31,18 L 31,23 A 2.5,2.5 0 0,1 31,28 L 31,33 L 16,33 Z" fill="#ffffff"/>'''),
        "preferences-desktop-emoticons": circle_badge("#fbbc04", "#f29900", '''  <circle cx="24" cy="24" r="10.5" fill="none" stroke="#ffffff" stroke-width="2.2"/>
  <circle cx="20.5" cy="21.5" r="1.6" fill="#ffffff"/>
  <circle cx="27.5" cy="21.5" r="1.6" fill="#ffffff"/>
  <path d="M 19,26.5 C 20.5,29.5 27.5,29.5 29,26.5" fill="none" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round"/>'''),
        "preferences-desktop-gestures-touch": circle_badge("#4285f4", "#1a73e8", '''  <circle cx="24" cy="21" r="6" fill="none" stroke="#ffffff" stroke-width="2" stroke-dasharray="3 2"/>
  <path d="M 24,20 L 24,33" stroke="#ffffff" stroke-width="3.2" stroke-linecap="round"/>'''),
    }

    for stem, svg in extra_prefs.items():
        write_svg(os.path.join(pref_dir, f"{stem}.svg"), svg)

    pref_aliases = {
        "preferences-desktop-theme": [
            "preferences", "preferences-desktop-plasma", "preferences-desktop-screensaver",
            "preferences-gtk-config", "gtkconfig", "kde-gtk-config", "plasmagik", "plasma", "plasmashell",
            "preferences-desktop-launch-feedback", "preferences-desktop-menu-edit", "preferences-other",
            "yast-misc-group", "yast-sysconfig", "yast-alternatives",
        ],
        "preferences-desktop-accessibility": ["kaccess", "preferences-desktop-text-to-speech"],
        "preferences-desktop-activities": ["preferences-tabs", "window-duplicate"],
        "preferences-desktop-baloo": ["preferences-desktop-search", "preferences-desktop-filter", "krunner", "plasma-search"],
        "preferences-desktop-default-applications": ["yast-software-group", "yast-addon", "yast-addon-extension", "yast-sw_source", "yast-update", "yast-update-online", "yast-update-online-configuration"],
        "preferences-desktop-display-randr": [
            "preferences-desktop-display", "preferences-system-windows-behavior", "preferences-system-windows-move",
            "preferences-desktop-navigation", "preferences-scroll",
        ],
        "preferences-desktop-gestures-touch": ["preferences-desktop-gestures-screenedges", "preferences-desktop-peripherals"],
        "preferences-desktop-sound": ["preferences-desktop-multimedia", "mediacontrol", "podcast-amarok", "yast-sound"],
        "preferences-desktop-font": ["amarok_change_language", "yast-fonts", "yast-language"],
        "preferences-desktop-keyboard": ["yast-keyboard"],
        "preferences-desktop-notification-bell": ["preferences-desktop-notification", "yast-messages"],
        "preferences-desktop-emoticons": ["face-smile"],
        "preferences-devices-printer": ["yast-printer", "preferences-devices-scanner", "yast-scanner"],
        "preferences-devices-cpu": ["preferences-devices-tree", "preferences-system-performance", "preferences-system-linux", "yast-device-tree", "yast-hardware-group", "yast-hwinfo", "yast-kernel", "yast-bootloader"],
        "preferences-system-disks": ["preferences-devices-drive-optical-check", "device-notifier", "drive-removable-media", "yast-disk", "yast-checkmedia"],
        "preferences-system-backup": ["yast-snapper"],
        "preferences-system-network": [
            "preferences-system-network-dsl", "preferences-system-network-ethernet", "preferences-system-network-iscsi",
            "preferences-system-network-ldap", "preferences-system-network-nis", "preferences-system-network-ntp",
            "preferences-system-network-remote", "preferences-system-network-server", "preferences-system-network-server-boot",
            "preferences-system-network-server-dhcp", "preferences-system-network-server-dns", "preferences-system-network-server-ftp",
            "preferences-system-network-server-installation", "preferences-system-network-server-iscsi",
            "preferences-system-network-server-kerberos", "preferences-system-network-server-ldap",
            "preferences-system-network-server-mail", "preferences-system-network-server-nis",
            "preferences-system-network-server-share", "preferences-system-network-server-share-windows",
            "preferences-system-network-server-slp", "preferences-system-network-server-web",
            "preferences-system-network-share", "preferences-system-network-share-windows",
            "preferences-system-network-sharing", "preferences-system-network-vpn", "preferences-system-network-wakeonlan",
            "preferences-kde-connect", "kdeconnect", "yast-dhcp-server", "yast-dns-server", "yast-dsl", "yast-fcoe",
            "yast-ftp-server", "yast-host", "yast-http-server", "yast-instserver", "yast-iscsi-client", "yast-iscsi-server",
            "yast-lan", "yast-ldap-server", "yast-mail", "yast-network-group", "yast-nfs", "yast-nfs-server",
            "yast-nis", "yast-nis-server", "yast-ntp-client", "yast-proxy", "yast-remote", "yast-samba-client",
            "yast-samba-server", "yast-slp-server", "yast-tftp-server", "yast-vpn", "yast-wol",
        ],
        "preferences-system-bluetooth": [
            "preferences-system-bluetooth-activated-symbolic", "preferences-system-bluetooth-battery-symbolic",
            "preferences-system-bluetooth-inactive-symbolic", "preferences-system-bluetooth-symbolic",
        ],
        "preferences-security": [
            "preferences-security-firewall", "preferences-security-apparmor", "preferences-security-kerberos",
            "preferences-desktop-cryptography", "system-lock-screen", "yast-apparmor", "yast-auth-client",
            "yast-firewall", "yast-kerberos-server", "yast-ldap-kerberos", "yast-security", "yast-security-group",
            "yast-sudo", "preferences-system-user-sudo",
        ],
        "preferences-system-users": ["preferences-desktop-user", "preferences-online-accounts", "yast-users"],
        "preferences-system-time": ["financial-schedule", "yast-timezone"],
        "preferences-system-session-services": [
            "preferences-system-services", "preferences-system-startup", "kded5", "ksmserver",
            "yast-services-manager", "yast-system-group", "yast-autoyast",
        ],
        "preferences-virtualization-vm": [
            "preferences-virtualization-container", "preferences-virtualization-vm-install",
            "preferences-virtualization-vm-migrate", "preferences-virtualization-vm-new",
            "yast-create-new-vm", "yast-docker", "yast-vm-group", "yast-vm-install", "yast-vm-migrate",
        ],
        "preferences-web-browser-shortcuts": [
            "preferences-web-browser-adblock", "preferences-web-browser-cache", "preferences-web-browser-cookies",
            "preferences-web-browser-identification", "preferences-web-browser-ssl", "preferences-web-browser-stylesheets",
        ],
        "preferences-desktop-feedback": ["preferences-log", "preferences-releasenotes", "preferences-document", "preferences-git", "yast-journal", "yast-release-notes", "yast-support", "yast-support-group"],
    }
    lc = make_symlinks(pref_dir, pref_aliases)
    return len(extra_prefs) + lc


# ---------------------------------------------------------------------------
# 3. COMPLETE CATEGORIES (ALL 19 BREEZE CATEGORIES!)
# ---------------------------------------------------------------------------

def build_extended_categories(cat_dir: str) -> int:
    extra_cats = {
        "applications-accessories": circle_badge("#26a69a", "#00796b", '''  <rect x="15" y="15" width="18" height="18" rx="4" fill="#ffffff"/>
  <circle cx="24" cy="24" r="4.2" fill="#00796b"/>'''),
        "applications-education": circle_badge("#4285f4", "#1967d2", '''  <path d="M 12,21 L 24,15 L 36,21 L 24,27 Z" fill="#ffffff"/>
  <path d="M 17,24 L 17,30 C 17,32 20,33.5 24,33.5 C 28,33.5 31,32 31,30 L 31,24" fill="none" stroke="#ffffff" stroke-width="2.2"/>'''),
        "applications-science": circle_badge("#00acc1", "#00838f", '''  <path d="M 20,14 L 28,14 M 22,14 L 22,21 L 15,32 C 14.5,33 15.2,34 16.3,34 L 31.7,34 C 32.8,34 33.5,33 33,32 L 26,21 L 26,14" fill="none" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M 18,28 L 30,28 L 32,33 L 16,33 Z" fill="#b2ebf2"/>'''),
        "applications-engineering": circle_badge("#f9ab00", "#e37400", '''  <circle cx="24" cy="24" r="7" fill="none" stroke="#ffffff" stroke-width="3.2"/>
  <path d="M 24,13 L 24,16 M 24,32 L 24,35 M 13,24 L 16,24 M 32,24 L 35,24" stroke="#ffffff" stroke-width="3" stroke-linecap="round"/>'''),
        "applications-games": circle_badge("#34a853", "#1e8e3e", '''  <rect x="12.5" y="17.5" width="23" height="13" rx="6.5" fill="#ffffff"/>
  <path d="M 18.5,21.5 L 18.5,26.5 M 16,24 L 21,24" stroke="#1e8e3e" stroke-width="2" stroke-linecap="round"/>
  <circle cx="29" cy="22.3" r="1.4" fill="#ea4335"/>
  <circle cx="31.5" cy="25" r="1.4" fill="#4285f4"/>'''),
    }
    for stem, svg in extra_cats.items():
        write_svg(os.path.join(cat_dir, f"{stem}.svg"), svg)

    lc = make_symlinks(cat_dir, {
        "applications-education": ["applications-education-language", "applications-education-mathematics", "applications-education-science"],
        "applications-internet": ["applications-network"],
    })
    return len(extra_cats) + lc


# ---------------------------------------------------------------------------
# 4. COMPLETE PLACES & 12 COLORED GRID OS MATERIAL FOLDERS (ALL 71 BREEZE!)
# ---------------------------------------------------------------------------

def build_extended_places(places_dir: str, places_22_dir: str, is_dark: bool) -> int:
    tab_col = "#1967d2" if not is_dark else "#4285f4"
    front_top = "#4285f4" if not is_dark else "#8ab4f8"
    front_bot = "#1a73e8" if not is_dark else "#669df6"
    glyph_col = "#ffffff" if not is_dark else "#1a2b4a"
    sheet_col = "#e8f0fe" if not is_dark else "#d2e3fc"

    def make_folder(front_t: str, front_b: str, tab: str, sheet: str, glyph_svg: str = "", gcol: str = "#ffffff") -> str:
        return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48">
  <rect x="4" y="16.2" width="40" height="24.8" rx="4.5" fill="#000000" fill-opacity="0.14"/>
  <path d="M 4,12.5 C 4,10.3 5.8,8.5 8,8.5 L 18.5,8.5 C 19.6,8.5 20.6,9 21.3,9.8 L 24,13 L 40,13 C 42.2,13 44,14.8 44,17 L 44,35.5 C 44,37.7 42.2,39.5 40,39.5 L 8,39.5 C 5.8,39.5 4,37.7 4,35.5 Z" fill="{tab}"/>
  <rect x="7" y="13.8" width="34" height="5" rx="2" fill="{sheet}"/>
  <rect x="4" y="15.8" width="40" height="24" rx="4.2" fill="{front_t}"/>
  <path d="M 4,33 L 44,33 L 44,35.6 C 44,37.9 42.1,39.8 39.8,39.8 L 8.2,39.8 C 5.9,39.8 4,37.9 4,35.6 Z" fill="{front_b}" fill-opacity="0.42"/>
  <line x1="8.2" y1="16.6" x2="39.8" y2="16.6" stroke="#ffffff" stroke-opacity="0.35" stroke-width="1" stroke-linecap="round"/>
  <g fill="{gcol}" stroke="{gcol}">
{glyph_svg}
  </g>
</svg>
'''

    # Material You colored folders (for Dolphin folder color customization!)
    color_variants = {
        "folder-red":     ("#ea4335", "#c5221f", "#b31412", "#fad2cf"),
        "folder-green":   ("#34a853", "#1e8e3e", "#137333", "#ceead6"),
        "folder-yellow":  ("#fbbc04", "#f29900", "#e37400", "#fef7e0"),
        "folder-orange":  ("#ff7043", "#e64a19", "#bf360c", "#ffe0b2"),
        "folder-violet":  ("#9334e6", "#7627bb", "#5e1b99", "#e9d2fd"),
        "folder-magenta": ("#ec407a", "#c2185b", "#ad1457", "#f8bbd0"),
        "folder-cyan":    ("#26c6da", "#0097a7", "#00838f", "#b2ebf2"),
        "folder-brown":   ("#8d6e63", "#6d4c41", "#5d4037", "#d7ccc8"),
        "folder-grey":    ("#9aa0a6", "#5f6368", "#4a4d52", "#e8eaed"),
        "folder-black":   ("#4a4d52", "#202124", "#141517", "#9aa0a6"),
    }
    extra_places = {}
    for name, (ft, fb, tb, sh) in color_variants.items():
        extra_places[name] = make_folder(ft, fb, tb, sh)

    # Specialized semantic folders
    extra_places["folder-games"] = make_folder(front_top, front_bot, tab_col, sheet_col, '''    <rect x="17.5" y="24" width="13" height="7" rx="3.5" stroke="none"/>''', glyph_col)
    extra_places["folder-mail"] = make_folder(front_top, front_bot, tab_col, sheet_col, '''    <rect x="17.5" y="23" width="13" height="9" rx="1.5" fill="none" stroke-width="1.7"/>
    <path d="M 18.5,24 L 24,28 L 29.5,24" fill="none" stroke-width="1.6"/>''', glyph_col)
    extra_places["folder-html"] = make_folder(front_top, front_bot, tab_col, sheet_col, '''    <circle cx="24" cy="27.5" r="5" fill="none" stroke-width="1.6"/>
    <line x1="19" y1="27.5" x2="29" y2="27.5" stroke-width="1.4"/>''', glyph_col)
    extra_places["folder-script"] = make_folder(front_top, front_bot, tab_col, sheet_col, '''    <path d="M 19,24.5 L 23,27.5 L 19,30.5 M 25,30.5 L 29,30.5" fill="none" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>''', glyph_col)
    extra_places["folder-tar"] = make_folder(front_top, front_bot, tab_col, sheet_col, '''    <rect x="22.8" y="21" width="2.4" height="7" stroke="none"/>
    <rect x="21.5" y="28" width="5" height="3.5" rx="0.8" stroke="none"/>''', glyph_col)
    extra_places["folder-important"] = make_folder(front_top, front_bot, tab_col, sheet_col, '''    <line x1="24" y1="22.5" x2="24" y2="28.5" stroke-width="2.4" stroke-linecap="round"/>
    <circle cx="24" cy="31.8" r="1.3" stroke="none"/>''', glyph_col)
    extra_places["folder-book"] = make_folder(front_top, front_bot, tab_col, sheet_col, '''    <path d="M 18,23.5 C 20,22.5 22.5,23 24,24.2 C 25.5,23 28,22.5 30,23.5 L 30,32 C 28,31 25.5,31.5 24,32.5 C 22.5,31.5 20,31 18,32 Z" stroke="none"/>''', glyph_col)
    extra_places["folder-unlocked"] = make_folder(front_top, front_bot, tab_col, sheet_col, '''    <rect x="19.5" y="26.5" width="9" height="6.5" rx="1.4" stroke="none"/>
    <path d="M 21.5,26.5 L 21.5,24 A 2.5,2.5 0 0,1 26.5,23.5" fill="none" stroke-width="1.8" stroke-linecap="round"/>''', glyph_col)
    extra_places["folder-temp"] = make_folder(front_top, front_bot, tab_col, sheet_col, '''    <circle cx="24" cy="27.5" r="5" fill="none" stroke-width="1.6" stroke-dasharray="2.5 1.8"/>''', glyph_col)
    extra_places["certificate-server"] = circle_badge("#1e8e3e", "#137333", '''  <path d="M 24,13 L 33,17 L 33,24.5 C 33,29.5 29,33.5 24,35.5 C 19,33.5 15,29.5 15,24.5 L 15,17 Z" fill="#ffffff"/>''')

    for stem, svg in extra_places.items():
        write_svg(os.path.join(places_dir, f"{stem}.svg"), svg)

    lc = make_symlinks(places_dir, {
        "folder": ["stock_folder", "folder-activities", "folder-print"],
        "user-desktop": ["desktop", "user-desktop-symbolic"],
        "folder-favorites": ["favorites"],
        "folder-cloud": ["folder-dropbox", "folder-onedrive", "folder-owncloud"],
        "folder-documents": ["folder-text", "folder-txt"],
        "folder-pictures": ["folder-picture", "folder-image-people"],
        "folder-videos": ["folder-video"],
        "folder-music": ["folder-sound", "library-music"],
        "folder-locked": ["folder-encrypted"],
        "folder-unlocked": ["folder-decrypted"],
        "folder-book": ["folder-comic", "folder-library"],
        "folder-html": ["folder_html"],
        "folder-publicshare": ["folder-public"],
    })

    # Add missing 22px sidebar symbolic places + `-symbolic` variants
    fg = "#e8eaed" if is_dark else "#202124"
    extra_22 = {
        "folder-cloud": '<path d="M 6,16 C 4.3,16 3,14.7 3,13 C 3,11.5 4,10.3 5.4,10.1 C 6.1,7.7 8.3,6 11,6 C 14,6 16.5,8.3 16.7,11.2 C 18,11.6 19,12.7 19,14 C 19,15.1 18.1,16 17,16 Z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/>',
        "folder-network": '<circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="1.6"/><ellipse cx="11" cy="11" rx="3.2" ry="7" fill="none" stroke="currentColor" stroke-width="1.4"/><line x1="4" y1="11" x2="18" y2="11" stroke="currentColor" stroke-width="1.4"/>',
        "folder-recent": '<circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M 11,7 L 11,11.5 L 14,13" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>',
        "folder-favorites": '<path d="M 11,4 L 13,8.5 L 18,9 L 14.2,12.2 L 15.4,17 L 11,14.4 L 6.6,17 L 7.8,12.2 L 4,9 L 9,8.5 Z" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/>',
        "folder-root": '<rect x="4" y="4" width="14" height="14" rx="2.5" fill="none" stroke="currentColor" stroke-width="1.6"/><line x1="9" y1="15" x2="13" y2="7" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>',
        "user-trash-full": '<path d="M 5,6.5 L 17,6.5 M 8.5,4 L 13.5,4 M 6.5,6.5 L 7.5,17.5 L 14.5,17.5 L 15.5,6.5" fill="currentColor" fill-opacity="0.25" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>',
    }
    for stem, body in extra_22.items():
        write_svg(os.path.join(places_22_dir, f"{stem}.svg"), symbolic_22(body, fg))
    lc += make_symlinks(places_22_dir, {
        "folder": ["inode-directory", "folder-blue", "folder-open"],
        "user-home": ["folder-home"],
        "folder-download": ["folder-downloads"],
        "folder-pictures": ["folder-images"],
        "folder-favorites": ["favorites", "folder-bookmark"],
        "folder-cloud": ["folder-remote", "folder-nextcloud", "folder-dropbox", "folder-onedrive"],
        "folder-network": ["network-server", "network-workgroup"],
        "folder-recent": ["folder-open-recent", "document-open-recent"],
    })
    lc += add_symbolic_symlinks(places_22_dir)
    return len(extra_places) + len(extra_22) + lc


# ---------------------------------------------------------------------------
# 5. COMPLETE DEVICES (ALL 65 BREEZE DEVICES — 48px Scalable + 22px Symbolic)
# ---------------------------------------------------------------------------

def build_extended_devices(dev_scalable: str, dev_22: str, is_dark: bool) -> int:
    devs_48 = {
        "computer": circle_badge("#546e7a", "#37474f", '''  <rect x="13" y="15" width="22" height="14.5" rx="2.5" fill="#ffffff"/>
  <rect x="15" y="17" width="18" height="10.5" rx="1" fill="#4285f4"/>
  <line x1="19" y1="33" x2="29" y2="33" stroke="#ffffff" stroke-width="2.6" stroke-linecap="round"/>
  <line x1="24" y1="29.5" x2="24" y2="33" stroke="#ffffff" stroke-width="2.6"/>'''),
        "computer-laptop": circle_badge("#4285f4", "#1967d2", '''  <rect x="14.5" y="16" width="19" height="13" rx="2" fill="#ffffff"/>
  <rect x="16.5" y="18" width="15" height="9" rx="0.8" fill="#d3e3fd"/>
  <line x1="11.5" y1="31.5" x2="36.5" y2="31.5" stroke="#ffffff" stroke-width="2.8" stroke-linecap="round"/>'''),
        "drive-harddisk": circle_badge("#607d8b", "#455a64", '''  <rect x="15" y="13" width="18" height="22" rx="3" fill="#ffffff"/>
  <circle cx="24" cy="22" r="5" fill="none" stroke="#4285f4" stroke-width="2.4"/>
  <circle cx="24" cy="22" r="1.6" fill="#455a64"/>
  <rect x="18" y="30" width="12" height="2" rx="1" fill="#90a4ae"/>'''),
        "drive-removable-media-usb": circle_badge("#26a69a", "#00796b", '''  <rect x="17" y="17" width="14" height="17" rx="3" fill="#ffffff"/>
  <rect x="19.5" y="12.5" width="9" height="5" rx="1" fill="#b2dfdb"/>
  <circle cx="24" cy="25.5" r="2.6" fill="#00796b"/>'''),
        "drive-optical": circle_badge("#5c6bc0", "#3949ab", '''  <circle cx="24" cy="24" r="11" fill="#ffffff"/>
  <circle cx="24" cy="24" r="3.6" fill="#3949ab"/>
  <path d="M 24,13 A 11,11 0 0,1 35,24 L 27.6,24 A 3.6,3.6 0 0,0 24,20.4 Z" fill="#c5cae9"/>'''),
        "media-flash": circle_badge("#f9ab00", "#e37400", '''  <path d="M 17,13 L 28,13 L 32,17 L 32,35 L 17,35 Z" fill="#ffffff"/>
  <rect x="19.5" y="16" width="2" height="4.5" fill="#e37400"/>
  <rect x="23" y="16" width="2" height="4.5" fill="#e37400"/>
  <rect x="26.5" y="16" width="2" height="4.5" fill="#e37400"/>'''),
        "audio-headphones": circle_badge("#00acc1", "#00838f", '''  <path d="M 15,26 L 15,23 A 9,9 0 0,1 33,23 L 33,26" fill="none" stroke="#ffffff" stroke-width="2.6" stroke-linecap="round"/>
  <rect x="13" y="24" width="4.5" height="8.5" rx="2" fill="#ffffff"/>
  <rect x="30.5" y="24" width="4.5" height="8.5" rx="2" fill="#ffffff"/>'''),
        "audio-speakers": circle_badge("#4285f4", "#1a73e8", '''  <rect x="16" y="13" width="16" height="22" rx="3" fill="#ffffff"/>
  <circle cx="24" cy="27" r="4.5" fill="#1a73e8"/>
  <circle cx="24" cy="27" r="1.8" fill="#ffffff"/>
  <circle cx="24" cy="18" r="2" fill="#5f6368"/>'''),
        "audio-input-microphone": circle_badge("#ea4335", "#c5221f", '''  <rect x="20" y="13" width="8" height="13" rx="4" fill="#ffffff"/>
  <path d="M 16.5,23 A 7.5,7.5 0 0,0 31.5,23 M 24,30.5 L 24,34.5 M 20,34.5 L 28,34.5" fill="none" stroke="#ffffff" stroke-width="2.3" stroke-linecap="round"/>'''),
        "camera-photo": circle_badge("#ec407a", "#c2185b", '''  <rect x="13" y="17" width="22" height="16" rx="3.2" fill="#ffffff"/>
  <path d="M 19,17 L 20.5,14 L 27.5,14 L 29,17 Z" fill="#ffffff"/>
  <circle cx="24" cy="25" r="4.8" fill="#c2185b"/>
  <circle cx="24" cy="25" r="2" fill="#ffffff"/>'''),
        "battery": circle_badge("#34a853", "#1e8e3e", '''  <rect x="18" y="15" width="12" height="19.5" rx="2.5" fill="none" stroke="#ffffff" stroke-width="2.4"/>
  <rect x="21" y="12" width="6" height="3" rx="1" fill="#ffffff"/>
  <rect x="20.5" y="18.5" width="7" height="13" rx="1" fill="#ffffff"/>'''),
        "cpu": circle_badge("#455a64", "#263238", '''  <rect x="17" y="17" width="14" height="14" rx="2.5" fill="#ffffff"/>
  <rect x="20.5" y="20.5" width="7" height="7" rx="1" fill="#1a73e8"/>'''),
        "input-keyboard": circle_badge("#5f6368", "#3c4043", '''  <rect x="12.5" y="17" width="23" height="14" rx="3" fill="#ffffff"/>
  <rect x="18" y="26" width="12" height="2.4" rx="1" fill="#1a73e8"/>'''),
        "input-mouse": circle_badge("#78909c", "#455a64", '''  <rect x="17.5" y="13" width="13" height="22" rx="6.5" fill="none" stroke="#ffffff" stroke-width="2.4"/>
  <line x1="24" y1="17.5" x2="24" y2="22" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round"/>'''),
        "input-gamepad": circle_badge("#34a853", "#1e8e3e", '''  <rect x="12.5" y="17.5" width="23" height="13" rx="6.5" fill="#ffffff"/>
  <circle cx="29" cy="22.5" r="1.4" fill="#ea4335"/>
  <circle cx="31.5" cy="25" r="1.4" fill="#4285f4"/>'''),
        "phone": circle_badge("#4285f4", "#1565c0", '''  <rect x="17.5" y="12" width="13" height="24" rx="2.8" fill="#ffffff"/>
  <rect x="19.5" y="15.5" width="9" height="16" rx="1" fill="#d3e3fd"/>'''),
        "printer": circle_badge("#607d8b", "#455a64", '''  <rect x="17.5" y="13" width="13" height="7" rx="1.4" fill="#e8eaed"/>
  <rect x="13" y="19" width="22" height="11" rx="2.5" fill="#ffffff"/>
  <rect x="17.5" y="25.5" width="13" height="9" rx="1.4" fill="#d3e3fd"/>'''),
        "network-card": circle_badge("#1a73e8", "#1557b0", '''  <rect x="14" y="15" width="20" height="18" rx="3" fill="#ffffff"/>
  <rect x="18" y="19" width="12" height="8" rx="1.2" fill="#1a73e8"/>
  <rect x="21" y="27" width="6" height="3" fill="#1a73e8"/>'''),
        "scanner": circle_badge("#26c6da", "#00838f", '''  <rect x="14.5" y="13" width="19" height="22" rx="3" fill="#ffffff"/>
  <line x1="12" y1="24" x2="36" y2="24" stroke="#00acc1" stroke-width="2.6" stroke-linecap="round"/>'''),
    }

    for stem, svg in devs_48.items():
        write_svg(os.path.join(dev_scalable, f"{stem}.svg"), svg)

    lc = make_symlinks(dev_scalable, {
        "computer": ["monitor", "video-display", "tv", "video-television"],
        "drive-harddisk": ["drive-harddisk-encrypted", "drive-harddisk-root", "drive-multidisk", "drive-multipartition", "drive-partition", "drive-removable-media"],
        "drive-removable-media-usb": ["drive-removable-media-usb-pendrive"],
        "drive-optical": ["media-optical", "media-optical-audio", "media-optical-blu-ray", "media-optical-data", "media-optical-dvd", "media-optical-recordable", "media-optical-video", "media-write-cd", "media-write-dvd"],
        "media-flash": ["media-flash-memory-stick", "media-flash-sd-mmc", "media-flash-smart-media", "auth-sim"],
        "audio-headphones": ["audio-headphones-bluetooth", "audio-headset", "audio-headset-bluetooth"],
        "audio-speakers": ["audio-speakers-bluetooth", "audio-card", "audio-card-bluetooth"],
        "camera-photo": ["camera-video", "camera-web"],
        "cpu": ["memory"],
        "input-mouse": ["input-touchpad", "input-touchscreen", "input-tablet", "input-tvremote"],
        "input-gamepad": ["input-gaming"],
        "phone": ["phone-apple-iphone", "smartphone", "multimedia-player"],
        "printer": ["printer-laser", "cups", "cupsprinter"],
        "network-card": ["network-rj11-female", "network-rj45-female"],
    })

    # Extended 22px symbolic devices + `-symbolic` symlinks
    fg = "#e8eaed" if is_dark else "#202124"
    devs_22 = {
        "drive-removable-media-usb": '<rect x="6.5" y="7" width="9" height="11" rx="2" fill="none" stroke="currentColor" stroke-width="1.6"/><rect x="8" y="3.5" width="6" height="3.5" rx="0.8" fill="none" stroke="currentColor" stroke-width="1.5"/>',
        "drive-optical": '<circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="1.6"/><circle cx="11" cy="11" r="2.2" fill="none" stroke="currentColor" stroke-width="1.5"/>',
        "audio-input-microphone": '<rect x="8.5" y="3.5" width="5" height="9" rx="2.5" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M 6,10.5 A 5,5 0 0,0 16,10.5 M 11,15.5 L 11,18.5 M 8.5,18.5 L 13.5,18.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>',
        "audio-speakers": '<rect x="5.5" y="3.5" width="11" height="15" rx="2" fill="none" stroke="currentColor" stroke-width="1.6"/><circle cx="11" cy="13" r="3" fill="none" stroke="currentColor" stroke-width="1.5"/><circle cx="11" cy="7" r="1.2" fill="currentColor"/>',
        "camera-photo": '<rect x="3.5" y="6.5" width="15" height="11" rx="2" fill="none" stroke="currentColor" stroke-width="1.6"/><circle cx="11" cy="12" r="3" fill="none" stroke="currentColor" stroke-width="1.5"/>',
        "phone": '<rect x="6.5" y="3" width="9" height="16" rx="2" fill="none" stroke="currentColor" stroke-width="1.6"/><circle cx="11" cy="16.2" r="0.9" fill="currentColor"/>',
        "printer": '<rect x="6.5" y="3.5" width="9" height="4" rx="0.8" fill="none" stroke="currentColor" stroke-width="1.5"/><rect x="3.5" y="7.5" width="15" height="7" rx="1.6" fill="none" stroke="currentColor" stroke-width="1.6"/><rect x="6.5" y="12.5" width="9" height="5.5" rx="0.8" fill="none" stroke="currentColor" stroke-width="1.5"/>',
        "input-keyboard": '<rect x="3" y="6" width="16" height="10" rx="2" fill="none" stroke="currentColor" stroke-width="1.6"/><line x1="7" y1="13" x2="15" y2="13" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>',
        "input-mouse": '<rect x="6.5" y="3.5" width="9" height="15" rx="4.5" fill="none" stroke="currentColor" stroke-width="1.6"/><line x1="11" y1="6.5" x2="11" y2="9.5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>',
        "video-display": '<rect x="3" y="4.5" width="16" height="11" rx="1.8" fill="none" stroke="currentColor" stroke-width="1.6"/><line x1="7.5" y1="18" x2="14.5" y2="18" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>',
        "network-wired": '<rect x="4" y="4.5" width="14" height="11" rx="2" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M 8,15.5 L 8,18 M 14,15.5 L 14,18 M 11,8 L 11,12" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>',
    }
    for stem, body in devs_22.items():
        write_svg(os.path.join(dev_22, f"{stem}.svg"), symbolic_22(body, fg))
    lc += make_symlinks(dev_22, {
        "drive-removable-media-usb": ["drive-removable-media-usb-pendrive", "media-flash"],
        "audio-headphones": ["audio-headset", "audio-headphones-bluetooth", "audio-headset-bluetooth"],
        "audio-speakers": ["audio-card", "audio-speakers-bluetooth"],
        "camera-photo": ["camera-web", "camera-video"],
        "phone": ["smartphone"],
        "video-display": ["monitor", "tv"],
    })
    lc += add_symbolic_symlinks(dev_22)
    return len(devs_48) + len(devs_22) + lc


# ---------------------------------------------------------------------------
# 6. COMPLETE EMBLEMS (ALL 33 BREEZE EMBLEMS!)
# ---------------------------------------------------------------------------

def build_emblems(emblem_dir: str) -> int:
    def emb(bg: str, inner: str) -> str:
        return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 22 22">
  <circle cx="11" cy="11" r="9" fill="{bg}"/>
{inner}
</svg>
'''

    emblems = {
        "emblem-checked": emb("#34a853", '  <path d="M 7,11.2 L 10,14.2 L 15.5,8" fill="none" stroke="#ffffff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'),
        "emblem-added": emb("#1a73e8", '  <path d="M 11,6.5 L 11,15.5 M 6.5,11 L 15.5,11" stroke="#ffffff" stroke-width="2" stroke-linecap="round"/>'),
        "emblem-remove": emb("#ea4335", '  <line x1="6.5" y1="11" x2="15.5" y2="11" stroke="#ffffff" stroke-width="2" stroke-linecap="round"/>'),
        "emblem-error": emb("#ea4335", '  <path d="M 7.5,7.5 L 14.5,14.5 M 14.5,7.5 L 7.5,14.5" stroke="#ffffff" stroke-width="2" stroke-linecap="round"/>'),
        "emblem-warning": emb("#fbbc04", '  <line x1="11" y1="6.5" x2="11" y2="12" stroke="#202124" stroke-width="2" stroke-linecap="round"/><circle cx="11" cy="15" r="1.2" fill="#202124"/>'),
        "emblem-information": emb("#1a73e8", '  <circle cx="11" cy="7.5" r="1.2" fill="#ffffff"/><line x1="11" y1="10.2" x2="11" y2="15.2" stroke="#ffffff" stroke-width="2" stroke-linecap="round"/>'),
        "emblem-question": emb("#1a73e8", '  <text x="11" y="15" text-anchor="middle" font-family="Noto Sans, sans-serif" font-weight="700" font-size="11.5" fill="#ffffff">?</text>'),
        "emblem-locked": emb("#5f6368", '  <rect x="7.5" y="10.5" width="7" height="5.5" rx="1.2" fill="#ffffff"/><path d="M 9,10.5 L 9,8.5 A 2,2 0 0,1 13,8.5 L 13,10.5" fill="none" stroke="#ffffff" stroke-width="1.6"/>'),
        "emblem-unlocked": emb("#34a853", '  <rect x="7.5" y="10.5" width="7" height="5.5" rx="1.2" fill="#ffffff"/><path d="M 9,10.5 L 9,8.5 A 2,2 0 0,1 13,8" fill="none" stroke="#ffffff" stroke-width="1.6"/>'),
        "emblem-symbolic-link": emb("#5f6368", '  <path d="M 8,14 L 14,8 M 9.5,8 L 14,8 L 14,12.5" fill="none" stroke="#ffffff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'),
        "emblem-favorite": emb("#fbbc04", '  <path d="M 11,5.5 L 12.6,9 L 16.5,9.5 L 13.6,12 L 14.4,15.8 L 11,13.8 L 7.6,15.8 L 8.4,12 L 5.5,9.5 L 9.4,9 Z" fill="#ffffff"/>'),
        "emblem-shared": emb("#1a73e8", '  <circle cx="14" cy="7.5" r="1.8" fill="#ffffff"/><circle cx="7.5" cy="11" r="1.8" fill="#ffffff"/><circle cx="14" cy="14.5" r="1.8" fill="#ffffff"/><path d="M 9,10.2 L 12.5,8.3 M 9,11.8 L 12.5,13.7" stroke="#ffffff" stroke-width="1.4"/>'),
        "emblem-pause": emb("#f9ab00", '  <rect x="7.8" y="7" width="2.2" height="8" rx="0.8" fill="#ffffff"/><rect x="12" y="7" width="2.2" height="8" rx="0.8" fill="#ffffff"/>'),
        "emblem-mounted": emb("#34a853", '  <path d="M 7.5,12.5 L 11,8 L 14.5,12.5 Z M 7.5,14.5 L 14.5,14.5" fill="#ffffff" stroke="#ffffff" stroke-width="1.2" stroke-linejoin="round"/>'),
        "emblem-unmounted": emb("#80868b", '  <path d="M 7.5,12.5 L 11,8 L 14.5,12.5 Z M 7.5,14.5 L 14.5,14.5" fill="#ffffff" stroke="#ffffff" stroke-width="1.2" stroke-linejoin="round"/>'),
        "rating": '''<?xml version="1.0" encoding="UTF-8"?><svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 22 22"><path d="M 11,3 L 13.4,8.2 L 19,8.9 L 14.8,12.8 L 16,18.5 L 11,15.6 L 6,18.5 L 7.2,12.8 L 3,8.9 L 8.6,8.2 Z" fill="#fbbc04"/></svg>''',
        "rating-unrated": '''<?xml version="1.0" encoding="UTF-8"?><svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 22 22"><path d="M 11,3 L 13.4,8.2 L 19,8.9 L 14.8,12.8 L 16,18.5 L 11,15.6 L 6,18.5 L 7.2,12.8 L 3,8.9 L 8.6,8.2 Z" fill="none" stroke="#9aa0a6" stroke-width="1.6" stroke-linejoin="round"/></svg>''',
        "rating-half": '''<?xml version="1.0" encoding="UTF-8"?><svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 22 22"><path d="M 11,3 L 13.4,8.2 L 19,8.9 L 14.8,12.8 L 16,18.5 L 11,15.6 L 6,18.5 L 7.2,12.8 L 3,8.9 L 8.6,8.2 Z" fill="none" stroke="#fbbc04" stroke-width="1.6" stroke-linejoin="round"/><path d="M 11,3 L 11,15.6 L 6,18.5 L 7.2,12.8 L 3,8.9 L 8.6,8.2 Z" fill="#fbbc04"/></svg>''',
    }
    for stem, svg in emblems.items():
        write_svg(os.path.join(emblem_dir, f"{stem}.svg"), svg)

    lc = make_symlinks(emblem_dir, {
        "emblem-checked": ["checkmark", "emblem-success", "emblem-default", "emblem-synchronized", "vcs-normal"],
        "emblem-added": ["vcs-added"],
        "emblem-remove": ["vcs-removed"],
        "emblem-error": ["emblem-unavailable", "vcs-conflicting"],
        "emblem-warning": ["emblem-important", "vcs-locally-modified", "vcs-locally-modified-unstaged", "vcs-update-required"],
        "emblem-locked": ["emblem-encrypted-locked", "emblem-readonly"],
        "emblem-unlocked": ["emblem-encrypted-unlocked"],
        "rating-half": ["rating-half-rtl"],
    })
    return len(emblems) + lc


# ---------------------------------------------------------------------------
# 7. COMPLETE MIMETYPES (ALL 518 BREEZE MIMETYPES COVERED!)
# ---------------------------------------------------------------------------

def build_extended_mimetypes(mime_dir: str) -> int:
    def doc_card(accent: str, light_tint: str, glyph_svg: str, label: str = "") -> str:
        lbl = (
            f'  <rect x="11.5" y="30.5" width="25" height="8" rx="2" fill="{accent}"/>\n'
            f'  <text x="24" y="36.6" text-anchor="middle" font-family="Noto Sans, sans-serif" font-weight="700" font-size="6.1" fill="#ffffff">{label}</text>'
            if label else ""
        )
        return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48">
  <path d="M 10,8 C 10,6.3 11.3,5 13,5 L 29,5 L 38,14 L 38,41 C 38,42.7 36.7,44 35,44 L 13,44 C 11.3,44 10,42.7 10,41 Z" fill="#000000" fill-opacity="0.12" transform="translate(0,1.2)"/>
  <path d="M 10,8 C 10,6.3 11.3,5 13,5 L 29,5 L 38,14 L 38,41 C 38,42.7 36.7,44 35,44 L 13,44 C 11.3,44 10,42.7 10,41 Z" fill="#ffffff" stroke="#dadce0" stroke-width="1"/>
  <path d="M 29,5 L 29,12 C 29,13.1 29.9,14 31,14 L 38,14 Z" fill="{light_tint}"/>
  <rect x="10" y="5" width="3.5" height="39" rx="1.7" fill="{accent}"/>
{glyph_svg}
{lbl}
</svg>
'''

    code_g = '  <path d="M 20,18 L 16.5,22.5 L 20,27 M 28,18 L 31.5,22.5 L 28,27 M 25.2,17 L 22.8,28" fill="none" stroke="{c}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>'

    extra_mimes = {
        "text-css": doc_card("#1e88e5", "#bbdefb", code_g.format(c="#1e88e5"), "CSS"),
        "application-javascript": doc_card("#f9ab00", "#fef7e0", code_g.format(c="#f29900"), "JS"),
        "text-rust": doc_card("#e64a19", "#ffccbc", code_g.format(c="#e64a19"), "RUST"),
        "text-x-go": doc_card("#00acc1", "#b2ebf2", code_g.format(c="#00acc1"), "GO"),
        "text-x-csrc": doc_card("#3949ab", "#c5cae9", code_g.format(c="#3949ab"), "C"),
        "text-x-c++src": doc_card("#1e88e5", "#bbdefb", code_g.format(c="#1e88e5"), "C++"),
        "text-x-java": doc_card("#ea4335", "#fad2cf", code_g.format(c="#ea4335"), "JAVA"),
        "text-x-csharp": doc_card("#7e57c2", "#d1c4e9", code_g.format(c="#7e57c2"), "C#"),
        "application-x-php": doc_card("#5c6bc0", "#c5cae9", code_g.format(c="#5c6bc0"), "PHP"),
        "application-x-ruby": doc_card("#d93025", "#fad2cf", code_g.format(c="#d93025"), "RUBY"),
        "text-x-lua": doc_card("#1a73e8", "#d3e3fd", code_g.format(c="#1a73e8"), "LUA"),
        "text-x-qml": doc_card("#34a853", "#ceead6", code_g.format(c="#34a853"), "QML"),
        "text-dockerfile": doc_card("#2496ed", "#bbdefb", code_g.format(c="#2496ed"), "DOCK"),
        "application-sql": doc_card("#00897b", "#b2dfdb", '  <ellipse cx="24" cy="18" rx="6" ry="2.2" fill="none" stroke="#00897b" stroke-width="1.8"/><path d="M 18,18 L 18,26 C 18,27.2 20.7,28 24,28 C 27.3,28 30,27.2 30,26 L 30,18" fill="none" stroke="#00897b" stroke-width="1.8"/>', "SQL"),
        "application-toml": doc_card("#5f6368", "#e8eaed", '  <rect x="17" y="17" width="14" height="2" rx="1" fill="#5f6368"/><rect x="17" y="21.5" width="11" height="2" rx="1" fill="#1a73e8"/><rect x="17" y="26" width="13" height="2" rx="1" fill="#5f6368"/>', "CONF"),
        "application-xml": doc_card("#f29900", "#fef7e0", code_g.format(c="#f29900"), "XML"),
        "text-x-patch": doc_card("#1e8e3e", "#ceead6", '  <path d="M 18,19 L 22,19 M 20,17 L 20,21 M 26,25 L 30,25" stroke="#1e8e3e" stroke-width="2" stroke-linecap="round"/>', "DIFF"),
        "text-x-tex": doc_card("#00796b", "#b2dfdb", '  <text x="24" y="25.5" text-anchor="middle" font-family="Noto Sans, sans-serif" font-weight="700" font-size="10" fill="#00796b">TeX</text>', "TEX"),
        "application-epub+zip": doc_card("#8d6e63", "#d7ccc8", '  <path d="M 17,16 C 19.5,15 22,15.5 24,17 C 26,15.5 28.5,15 31,16 L 31,27 C 28.5,26 26,26.5 24,28 C 22,26.5 19.5,26 17,27 Z" fill="#8d6e63"/>', "EPUB"),
        "application-x-deb": doc_card("#d93025", "#fad2cf", '  <path d="M 24,15 L 30,18.5 L 30,25.5 L 24,29 L 18,25.5 L 18,18.5 Z" fill="none" stroke="#d93025" stroke-width="1.9"/>', "DEB"),
        "application-x-rpm": doc_card("#c62828", "#fad2cf", '  <path d="M 24,15 L 30,18.5 L 30,25.5 L 24,29 L 18,25.5 L 18,18.5 Z" fill="none" stroke="#c62828" stroke-width="1.9"/>', "RPM"),
        "application-vnd.android.package-archive": doc_card("#34a853", "#ceead6", '  <path d="M 19,25 A 5,5 0 0,1 29,25 Z" fill="#34a853"/>', "APK"),
        "application-vnd.appimage": doc_card("#1a73e8", "#d3e3fd", '  <path d="M 24,15 L 30,18.5 L 30,25.5 L 24,29 L 18,25.5 L 18,18.5 Z" fill="#1a73e8"/>', "APP"),
        "application-x-cd-image": doc_card("#5c6bc0", "#c5cae9", '  <circle cx="24" cy="22" r="6" fill="none" stroke="#5c6bc0" stroke-width="2.4"/><circle cx="24" cy="22" r="1.8" fill="#5c6bc0"/>', "ISO"),
        "application-certificate": doc_card("#1e8e3e", "#ceead6", '  <path d="M 24,15 L 30,17.5 L 30,22.5 C 30,26 27.3,28.5 24,29.5 C 20.7,28.5 18,26 18,22.5 L 18,17.5 Z" fill="#1e8e3e"/>', "CERT"),
        "application-pgp-keys": doc_card("#f9ab00", "#fef7e0", '  <circle cx="21" cy="22" r="3" fill="none" stroke="#f29900" stroke-width="2"/><line x1="24" y1="22" x2="31" y2="22" stroke="#f29900" stroke-width="2"/>', "KEY"),
        "encrypted": doc_card("#3c4043", "#dadce0", '  <rect x="19" y="21" width="10" height="7" rx="1.4" fill="#3c4043"/><path d="M 21,21 L 21,18.5 A 3,3 0 0,1 27,18.5 L 27,21" fill="none" stroke="#3c4043" stroke-width="1.8"/>', "LOCK"),
        "application-x-bittorrent": doc_card("#29b6f6", "#b3e5fc", '  <line x1="24" y1="16" x2="24" y2="26" stroke="#0288d1" stroke-width="2.2" stroke-linecap="round"/><path d="M 20,22.5 L 24,26.8 L 28,22.5" fill="none" stroke="#0288d1" stroke-width="2.2" stroke-linecap="round"/>', "TORR"),
        "application-vnd.oasis.opendocument.drawing": doc_card("#ea4335", "#fad2cf", '  <circle cx="21.5" cy="20.5" r="4" fill="#ea4335"/><rect x="23" y="21.5" width="6.5" height="6.5" rx="1" fill="#fbbc04"/>', "DRAW"),
        "application-vnd.oasis.opendocument.database": doc_card("#7e57c2", "#d1c4e9", '  <ellipse cx="24" cy="18" rx="6" ry="2.2" fill="none" stroke="#7e57c2" stroke-width="1.8"/><path d="M 18,18 L 18,26 C 18,27.2 20.7,28 24,28 C 27.3,28 30,27.2 30,26 L 30,18" fill="none" stroke="#7e57c2" stroke-width="1.8"/>', "DB"),
        "image-svg+xml": doc_card("#f9ab00", "#fef7e0", '  <circle cx="20" cy="25" r="2.2" fill="#f29900"/><circle cx="28" cy="18" r="2.2" fill="#f29900"/><path d="M 20,25 C 20,18 28,25 28,18" fill="none" stroke="#f29900" stroke-width="2"/>', "SVG"),
        "image-x-psd": doc_card("#1565c0", "#bbdefb", '  <text x="24" y="25.5" text-anchor="middle" font-family="Noto Sans, sans-serif" font-weight="700" font-size="11" fill="#1565c0">Ps</text>', "PSD"),
        "application-x-blender": doc_card("#ef6c00", "#ffe0b2", '  <circle cx="24" cy="22" r="5.5" fill="none" stroke="#ef6c00" stroke-width="2.4"/><circle cx="24" cy="22" r="2" fill="#1a73e8"/>', "3D"),
        "virtualbox-vdi": doc_card("#1e88e5", "#bbdefb", '  <rect x="17.5" y="16" width="13" height="11" rx="2" fill="none" stroke="#1e88e5" stroke-width="2"/>', "VM"),
        "message-rfc822": doc_card("#ea4335", "#fad2cf", '  <rect x="17" y="17" width="14" height="10" rx="1.6" fill="none" stroke="#ea4335" stroke-width="1.8"/><path d="M 18,18 L 24,23 L 30,18" fill="none" stroke="#ea4335" stroke-width="1.6"/>', "MAIL"),
        "text-calendar": doc_card("#1a73e8", "#d3e3fd", '  <rect x="17.5" y="16" width="13" height="11.5" rx="1.8" fill="none" stroke="#1a73e8" stroke-width="1.8"/><line x1="17.5" y1="20" x2="30.5" y2="20" stroke="#1a73e8" stroke-width="1.8"/>', "CAL"),
        "text-x-vcard": doc_card("#26a69a", "#b2dfdb", '  <circle cx="24" cy="19.5" r="2.6" fill="#26a69a"/><path d="M 19,27 C 19,24.2 21.2,23 24,23 C 26.8,23 29,24.2 29,27 Z" fill="#26a69a"/>', "VCF"),
        "application-x-gameboy-rom": doc_card("#34a853", "#ceead6", '  <rect x="17" y="18" width="14" height="8.5" rx="4" fill="#34a853"/>', "ROM"),
        "application-x-desktop": doc_card("#4285f4", "#d3e3fd", '  <circle cx="24" cy="22" r="5" fill="#4285f4"/><circle cx="24" cy="22" r="2" fill="#ffffff"/>', "APP"),
        "text-csv": doc_card("#1e8e3e", "#ceead6", '  <rect x="17.5" y="16" width="13" height="11" rx="1" fill="none" stroke="#1e8e3e" stroke-width="1.6"/><line x1="17.5" y1="20" x2="30.5" y2="20" stroke="#1e8e3e" stroke-width="1.4"/><line x1="23.5" y1="16" x2="23.5" y2="27" stroke="#1e8e3e" stroke-width="1.4"/>', "CSV"),
        "text-x-cmake": doc_card("#00897b", "#b2dfdb", code_g.format(c="#00897b"), "MAKE"),
    }

    for stem, svg in extra_mimes.items():
        write_svg(os.path.join(mime_dir, f"{stem}.svg"), svg)

    # Programmatically classify ALL remaining Breeze mimetypes into exact GRID OS Material document cards!
    breeze_mime_dir = "/usr/share/icons/breeze/mimetypes/64"
    auto_map: dict[str, list[str]] = {}
    if os.path.isdir(breeze_mime_dir):
        existing = {f[:-4] for f in os.listdir(mime_dir) if f.endswith(".svg")}
        for fn in sorted(os.listdir(breeze_mime_dir)):
            if not fn.endswith(".svg"):
                continue
            name = fn[:-4]
            if name in existing or name == "inode-directory":
                continue
            low = name.lower()
            if "vlc-plugin" in low or ".kml+" in low:
                continue
            if "pdf" in low or low == "viewpdf":
                tgt = "application-pdf"
            elif any(k in low for k in ("spreadsheet", "excel", "calc", "xls", "gnumeric", "quattropro", "siag", "ods")):
                tgt = "application-vnd.oasis.opendocument.spreadsheet"
            elif any(k in low for k in ("presentation", "powerpoint", "impress", "ppt", "pot", "odp", "stage")):
                tgt = "application-vnd.oasis.opendocument.presentation"
            elif any(k in low for k in ("drawing", "draw", "illustrator", "visio", "kontour", "wmf", "emf", "eps", "xfig", "dwg", "dgn", "scribus", "karbon", "tgif", "svg")):
                tgt = "image-svg+xml" if "svg" in low else "application-vnd.oasis.opendocument.drawing"
            elif any(k in low for k in ("database", "sqlite", "access", "kexi", "sql")):
                tgt = "application-sql" if "sql" in low else "application-vnd.oasis.opendocument.database"
            elif any(k in low for k in ("word", "mswrite", "abiword", "rtf", "sxw", "writer", "kword", "lyx", "publisher", "msonenote", "odf", "office-document", "text-template", "text-master", "libreoffice-text", "libreoffice-master", "wps-office.doc", "wps-office.dot")):
                tgt = "application-vnd.oasis.opendocument.text"
            elif any(k in low for k in ("formula", "math")):
                tgt = "text-x-tex"
            elif low.startswith("audio-") or low in ("application-ogg", "audiobook", "podcast", "x-media-podcast", "application-x-cda", "application-x-audacity-project", "application-x-audacity-project+sqlite3"):
                tgt = "audio-x-generic"
            elif low.startswith("video-") or any(k in low for k in ("flash-video", "mplayer", "realmedia", "kdenlive", "shockwave", "subrip", "srt", "microdvd", "mpsub", "ssa", "subviewer", "sami", "vtt")):
                tgt = "video-x-generic"
            elif any(k in low for k in ("psd", "xcf", "krita")):
                tgt = "image-x-psd"
            elif low.startswith("image-") or any(k in low for k in ("djvu", "dicom", "qpicture", "it87", "iccprofile")):
                tgt = "image-x-generic"
            elif any(k in low for k in ("font-", "x-font-", "fonts-package")):
                tgt = "font-x-generic"
            elif any(k in low for k in ("android", "apk")):
                tgt = "application-vnd.android.package-archive"
            elif "deb" in low:
                tgt = "application-x-deb"
            elif "rpm" in low:
                tgt = "application-x-rpm"
            elif any(k in low for k in ("appimage", "flatpak", "snap", "plasma", "desktop", "extension", "xpinstall", "jar", "java-archive")):
                tgt = "application-vnd.appimage"
            elif any(k in low for k in ("iso", "cd-image", "apple-diskimage", "raw-disk-image", "squashfs", "wim", "k3b", "cue")):
                tgt = "application-x-cd-image"
            elif any(k in low for k in ("virtualbox", "vdi", "vhd", "vmdk", "qemu", "ova", "ovf")):
                tgt = "virtualbox-vdi"
            elif any(k in low for k in ("zip", "tar", "gzip", "bzip", "xz", "lzma", "lzop", "7z", "rar", "arj", "ace", "lha", "zoo", "cpio", "pak", "compress", "archive", "ar", "package-x-generic", "binhex", "macbinary", "tzo")):
                tgt = "application-x-archive"
            elif any(k in low for k in ("cert", "x509", "pkcs", "pkix")):
                tgt = "application-certificate"
            elif any(k in low for k in ("pgp", "pem", "key", "kleopatra")):
                tgt = "application-pgp-keys"
            elif any(k in low for k in ("encrypt", "vpn", "openvpn")):
                tgt = "encrypted"
            elif any(k in low for k in ("torrent", "nzb", "kgetlist", "partial-download")):
                tgt = "application-x-bittorrent"
            elif any(k in low for k in ("epub", "fictionbook", "chm", "comic")):
                tgt = "application-epub+zip"
            elif any(k in low for k in ("rom", "snes", "nes", "n64", "gba", "gameboy", "gamecube", "nintendo")):
                tgt = "application-x-gameboy-rom"
            elif any(k in low for k in ("blender", "godot", "qet", "marble", "kplato", "xmind", "labplot")):
                tgt = "application-x-blender"
            elif any(k in low for k in ("mail", "message", "outlook", "rmail", "news", "opml", "rss", "atom")):
                tgt = "message-rfc822"
            elif any(k in low for k in ("calendar", "vcalendar")):
                tgt = "text-calendar"
            elif any(k in low for k in ("vcard", "contact", "address-book")):
                tgt = "text-x-vcard"
            elif any(k in low for k in ("html", "xhtml", "wml", "viewhtml")):
                tgt = "text-html"
            elif any(k in low for k in ("css", "sass", "scss")):
                tgt = "text-css"
            elif any(k in low for k in ("xml", "dtd", "xsd", "xslt", "rdf", "sgml", "relaxng", "kml", "xliff", "xslfo", "qt.resource", "linguist")):
                tgt = "application-xml"
            elif any(k in low for k in ("python",)):
                tgt = "text-x-python"
            elif any(k in low for k in ("javascript", "ecmascript")):
                tgt = "application-javascript"
            elif any(k in low for k in ("rust",)):
                tgt = "text-rust"
            elif any(k in low for k in ("text-x-go",)):
                tgt = "text-x-go"
            elif any(k in low for k in ("c++", "cpp")):
                tgt = "text-x-c++src"
            elif any(k in low for k in ("csrc", "chdr", "objc", "adasrc", "pascal", "nim", "haskell", "scala", "kotlin", "d-src")):
                tgt = "text-x-csrc"
            elif any(k in low for k in ("java",)):
                tgt = "text-x-java"
            elif any(k in low for k in ("csharp",)):
                tgt = "text-x-csharp"
            elif any(k in low for k in ("php",)):
                tgt = "application-x-php"
            elif any(k in low for k in ("ruby",)):
                tgt = "application-x-ruby"
            elif any(k in low for k in ("lua", "tcl", "perl", "awk", "m4", "rdata", "text-x-r", "gdscript")):
                tgt = "text-x-lua"
            elif any(k in low for k in ("shellscript", "script", "executable-script")):
                tgt = "text-x-script"
            elif any(k in low for k in ("cmake", "makefile", "rpm-spec")):
                tgt = "text-x-cmake"
            elif any(k in low for k in ("patch", "diff")):
                tgt = "text-x-patch"
            elif any(k in low for k in ("tex", "bibtex", "lilypond", "typst", "dvi", "postscript", "viewps", "viewdvi", "viewbib")):
                tgt = "text-x-tex"
            elif any(k in low for k in ("markdown", "wiki")):
                tgt = "text-markdown"
            elif any(k in low for k in ("executable", "sharedlib", "octet-stream", "object", "core", "dos-executable", "msdownload", "hex")):
                tgt = "application-x-executable"
            elif any(k in low for k in ("toml", "yaml", "ini", "kcsrc", "theme", "shortcut", "mswinurl", "uri-")):
                tgt = "application-toml"
            elif any(k in low for k in ("plain", "text-", "log", "readme", "authors", "changelog", "copying", "credits", "install", "nfo", "po", "gettext", "troff", "ldif", "enriched", "apport", "kcrash")):
                tgt = "text-plain"
            else:
                tgt = "unknown"
            auto_map.setdefault(tgt, []).append(name)

    lc = make_symlinks(mime_dir, auto_map)
    return len(extra_mimes) + lc


# ---------------------------------------------------------------------------
# 8. COMPLETE MATERIAL ROUNDED STATUS & SYSTEM TRAY ICONS (+ -symbolic!)
# ---------------------------------------------------------------------------

def build_extended_status(status_dir: str, is_dark: bool) -> int:
    fg = "#e8eaed" if is_dark else "#202124"
    err = "#f28b82" if is_dark else "#d93025"
    warn = "#fdd663" if is_dark else "#e37400"
    ok = "#81c995" if is_dark else "#1e8e3e"
    acc = "#8ab4f8" if is_dark else "#1a73e8"

    extra_status = {
        # Wi-Fi signal levels (00, 20, 25, 40, 60, 80, 100) + wired + VPN + airplane + hotspot
        "network-wireless-connected-00": '''    <path d="M 2.5,8.5 C 7.2,4.2 14.8,4.2 19.5,8.5" fill="none" stroke="currentColor" stroke-opacity="0.28" stroke-width="1.8" stroke-linecap="round"/>
    <path d="M 5.5,11.8 C 8.6,9 13.4,9 16.5,11.8" fill="none" stroke="currentColor" stroke-opacity="0.28" stroke-width="1.8" stroke-linecap="round"/>
    <path d="M 8.5,14.8 C 10,13.5 12,13.5 13.5,14.8" fill="none" stroke="currentColor" stroke-opacity="0.28" stroke-width="1.8" stroke-linecap="round"/>
    <circle cx="11" cy="17.5" r="1.6" fill="currentColor" fill-opacity="0.35"/>''',
        "network-wireless-connected-25": '''    <path d="M 2.5,8.5 C 7.2,4.2 14.8,4.2 19.5,8.5" fill="none" stroke="currentColor" stroke-opacity="0.28" stroke-width="1.8" stroke-linecap="round"/>
    <path d="M 5.5,11.8 C 8.6,9 13.4,9 16.5,11.8" fill="none" stroke="currentColor" stroke-opacity="0.28" stroke-width="1.8" stroke-linecap="round"/>
    <path d="M 8.5,14.8 C 10,13.5 12,13.5 13.5,14.8" fill="none" stroke="currentColor" stroke-opacity="0.28" stroke-width="1.8" stroke-linecap="round"/>
    <circle cx="11" cy="17.5" r="1.6" fill="currentColor"/>''',
        "network-wired-activated": '''    <rect x="4" y="4.5" width="14" height="10.5" rx="2" fill="none" stroke="currentColor" stroke-width="1.7"/>
    <path d="M 8,15 L 8,18 M 14,15 L 14,18 M 6,18 L 16,18" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>''',
        "network-wired-unavailable": '''    <rect x="4" y="4.5" width="14" height="10.5" rx="2" fill="none" stroke="currentColor" stroke-opacity="0.4" stroke-width="1.7"/>
    <line x1="4" y1="4" x2="18" y2="18" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>''',
        "network-vpn": f'''    <path d="M 11,3.5 L 17.5,6.2 L 17.5,11.5 C 17.5,15.2 14.8,18 11,19.2 C 7.2,18 4.5,15.2 4.5,11.5 L 4.5,6.2 Z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/>
    <path d="M 8.5,11.5 L 10.3,13.3 L 14,9.2" fill="none" stroke="{ok}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>''',
        "network-flightmode-on": '''    <path d="M 11,3.5 L 12.5,9.5 L 18.5,12 L 18.5,13.8 L 12.5,12.5 L 12.5,16.5 L 14.8,18 L 14.8,19.2 L 11,18.2 L 7.2,19.2 L 7.2,18 L 9.5,16.5 L 9.5,12.5 L 3.5,13.8 L 3.5,12 L 9.5,9.5 Z" fill="currentColor"/>''',

        # Bluetooth states
        "network-bluetooth-inactive": '''    <path d="M 7,7 L 15,14.5 L 11,18.5 L 11,3.5 L 15,7.5 L 7,15" fill="none" stroke="currentColor" stroke-opacity="0.38" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>''',
        "network-bluetooth-activated": f'''    <path d="M 7,7 L 15,14.5 L 11,18.5 L 11,3.5 L 15,7.5 L 7,15" fill="none" stroke="{acc}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>''',

        # Microphone & Audio extras
        "microphone-sensitivity-high": '''    <rect x="8.5" y="3.5" width="5" height="9" rx="2.5" fill="currentColor"/>
    <path d="M 6,10.5 A 5,5 0 0,0 16,10.5 M 11,15.5 L 11,18.5 M 8.5,18.5 L 13.5,18.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>''',
        "microphone-sensitivity-muted": f'''    <rect x="8.5" y="3.5" width="5" height="9" rx="2.5" fill="currentColor" fill-opacity="0.38"/>
    <path d="M 6,10.5 A 5,5 0 0,0 16,10.5 M 11,15.5 L 11,18.5 M 8.5,18.5 L 13.5,18.5" fill="none" stroke="currentColor" stroke-opacity="0.38" stroke-width="1.6" stroke-linecap="round"/>
    <line x1="4" y1="4" x2="18" y2="18" stroke="{err}" stroke-width="1.8" stroke-linecap="round"/>''',

        # Notifications states (active, disabled/DND, unread)
        "notifications-disabled": '''    <path d="M 11,3.5 C 8,3.5 6,5.8 6,9 L 6,13.5 L 4,15.5 L 18,15.5 L 16,13.5 L 16,9 C 16,5.8 14,3.5 11,3.5 Z" fill="none" stroke="currentColor" stroke-opacity="0.4" stroke-width="1.7" stroke-linejoin="round"/>
    <line x1="4" y1="4" x2="18" y2="18" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>''',
        "notification-unread": f'''    <path d="M 11,3.5 C 8,3.5 6,5.8 6,9 L 6,13.5 L 4,15.5 L 18,15.5 L 16,13.5 L 16,9 C 16,5.8 14,3.5 11,3.5 Z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/>
    <circle cx="16.5" cy="5.5" r="2.6" fill="{acc}"/>''',

        # Night Light / Brightness / Updates / Security / Dialogs / Media / Keyboard / Clipboard
        "redshift-status-on": f'''    <path d="M 15.5,13.5 A 6,6 0 1,1 9.5,4.8 A 4.8,4.8 0 0,0 15.5,13.5 Z" fill="{warn}"/>''',
        "redshift-status-off": '''    <path d="M 15.5,13.5 A 6,6 0 1,1 9.5,4.8 A 4.8,4.8 0 0,0 15.5,13.5 Z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/>''',
        "update-none": f'''    <circle cx="11" cy="11" r="7.5" fill="none" stroke="currentColor" stroke-width="1.6"/>
    <path d="M 7.8,11.2 L 10,13.5 L 14.5,8.5" fill="none" stroke="{ok}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>''',
        "update-high": f'''    <circle cx="11" cy="11" r="7.5" fill="none" stroke="{acc}" stroke-width="1.7"/>
    <path d="M 11,14.5 L 11,7.5 M 8,10.2 L 11,7.2 L 14,10.2" fill="none" stroke="{acc}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>''',
        "security-high": f'''    <path d="M 11,3.2 L 17.5,6 L 17.5,11.5 C 17.5,15.2 14.8,18 11,19.2 C 7.2,18 4.5,15.2 4.5,11.5 L 4.5,6 Z" fill="none" stroke="{ok}" stroke-width="1.7" stroke-linejoin="round"/>
    <path d="M 8.2,11.5 L 10.2,13.5 L 14.2,9" fill="none" stroke="{ok}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>''',
        "security-medium": f'''    <path d="M 11,3.2 L 17.5,6 L 17.5,11.5 C 17.5,15.2 14.8,18 11,19.2 C 7.2,18 4.5,15.2 4.5,11.5 L 4.5,6 Z" fill="none" stroke="{warn}" stroke-width="1.7" stroke-linejoin="round"/>
    <line x1="11" y1="8" x2="11" y2="12.5" stroke="{warn}" stroke-width="1.8" stroke-linecap="round"/><circle cx="11" cy="15" r="1.1" fill="{warn}"/>''',
        "security-low": f'''    <path d="M 11,3.2 L 17.5,6 L 17.5,11.5 C 17.5,15.2 14.8,18 11,19.2 C 7.2,18 4.5,15.2 4.5,11.5 L 4.5,6 Z" fill="none" stroke="{err}" stroke-width="1.7" stroke-linejoin="round"/>
    <path d="M 8.5,9 L 13.5,14 M 13.5,9 L 8.5,14" stroke="{err}" stroke-width="1.8" stroke-linecap="round"/>''',
        "dialog-information": f'''    <circle cx="11" cy="11" r="7.5" fill="none" stroke="{acc}" stroke-width="1.7"/>
    <circle cx="11" cy="7.5" r="1.1" fill="{acc}"/><line x1="11" y1="10.2" x2="11" y2="15" stroke="{acc}" stroke-width="1.8" stroke-linecap="round"/>''',
        "dialog-warning": f'''    <path d="M 11,4 L 18.5,17.5 L 3.5,17.5 Z" fill="none" stroke="{warn}" stroke-width="1.7" stroke-linejoin="round"/>
    <line x1="11" y1="9" x2="11" y2="13" stroke="{warn}" stroke-width="1.7" stroke-linecap="round"/><circle cx="11" cy="15.3" r="1" fill="{warn}"/>''',
        "dialog-error": f'''    <circle cx="11" cy="11" r="7.5" fill="none" stroke="{err}" stroke-width="1.7"/>
    <path d="M 8,8 L 14,14 M 14,8 L 8,14" stroke="{err}" stroke-width="1.8" stroke-linecap="round"/>''',
        "dialog-question": f'''    <circle cx="11" cy="11" r="7.5" fill="none" stroke="{acc}" stroke-width="1.7"/>
    <text x="11" y="14.5" text-anchor="middle" font-family="Noto Sans, sans-serif" font-weight="700" font-size="10.5" fill="{acc}">?</text>''',
        "dialog-password": '''    <circle cx="8" cy="11" r="3" fill="none" stroke="currentColor" stroke-width="1.7"/>
    <path d="M 11,11 L 18,11 M 15.5,11 L 15.5,14 M 17.5,11 L 17.5,13.5" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>''',
        "klipper": '''    <rect x="5" y="5" width="12" height="14" rx="2" fill="none" stroke="currentColor" stroke-width="1.6"/>
    <rect x="8" y="3" width="6" height="3" rx="1" fill="none" stroke="currentColor" stroke-width="1.5"/>
    <line x1="8" y1="10.5" x2="14" y2="10.5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
    <line x1="8" y1="14" x2="12.5" y2="14" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>''',
        "media-playback-playing": '''    <circle cx="11" cy="11" r="7.5" fill="none" stroke="currentColor" stroke-width="1.6"/>
    <path d="M 9.5,7.8 L 14.5,11 L 9.5,14.2 Z" fill="currentColor"/>''',
        "media-playback-paused": '''    <circle cx="11" cy="11" r="7.5" fill="none" stroke="currentColor" stroke-width="1.6"/>
    <rect x="8.3" y="7.8" width="2" height="6.4" rx="0.7" fill="currentColor"/>
    <rect x="11.7" y="7.8" width="2" height="6.4" rx="0.7" fill="currentColor"/>''',
        "input-caps-on": '''    <rect x="4" y="4" width="14" height="14" rx="2.5" fill="none" stroke="currentColor" stroke-width="1.6"/>
    <path d="M 11,7 L 15,12 L 13,12 L 13,15 L 9,15 L 9,12 L 7,12 Z" fill="currentColor"/>''',
    }

    # Generate crisp granular battery levels 000..100 + charging!
    for pct in range(0, 110, 10):
        code = f"{pct:03d}"
        bar_h = max(0.0, round(10.0 * pct / 100.0, 1))
        bar_y = round(16.8 - bar_h, 1)
        col = err if pct <= 20 else "currentColor"
        fill_rect = f'    <rect x="8" y="{bar_y}" width="6" height="{bar_h}" rx="0.7" fill="{col}"/>' if bar_h > 0 else ""
        extra_status[f"battery-{code}"] = f'''    <rect x="6" y="4.5" width="10" height="14.5" rx="2" fill="none" stroke="{col}" stroke-width="1.7"/>
    <rect x="9" y="2.5" width="4" height="2" rx="0.8" fill="{col}"/>
{fill_rect}'''
        extra_status[f"battery-{code}-charging"] = f'''    <rect x="6" y="4.5" width="10" height="14.5" rx="2" fill="none" stroke="currentColor" stroke-width="1.7"/>
    <rect x="9" y="2.5" width="4" height="2" rx="0.8" fill="currentColor"/>
    <path d="M 11.8,7.2 L 8.5,12.2 L 11,12.2 L 10.2,16.4 L 13.5,11.4 L 11,11.4 Z" fill="{ok}"/>'''

    for stem, svg in extra_status.items():
        write_svg(os.path.join(status_dir, f"{stem}.svg"), symbolic_22(svg, fg))

    # Aliases for Plasma 6 tray + battery power profiles + volume variants
    status_aliases = {
        "network-wireless-connected-00": ["network-wireless-signal-none", "network-wireless-acquiring"],
        "network-wireless-connected-25": ["network-wireless-connected-20", "network-wireless-signal-weak"],
        "network-wireless-connected-50": ["network-wireless-connected-40", "network-wireless-connected-60"],
        "network-wireless-connected-75": ["network-wireless-connected-80"],
        "network-wireless-disconnected": ["network-wireless-off", "network-wireless-unavailable"],
        "network-wired-activated": ["network-wired", "network-wired-available"],
        "network-wired-unavailable": ["network-wired-disconnected"],
        "network-bluetooth": ["bluetooth-active"],
        "network-bluetooth-inactive": ["bluetooth-disabled"],
        "audio-volume-high": ["audio-volume-high-warning", "audio-volume-high-danger", "audio-on", "audio-ready"],
        "audio-volume-muted": ["audio-off"],
        "microphone-sensitivity-high": ["microphone-sensitivity-medium", "microphone-sensitivity-low", "audio-input-microphone-high"],
        "microphone-sensitivity-muted": ["audio-input-microphone-muted"],
        "notifications": ["notification-empty", "notification-progress-active"],
        "notifications-disabled": ["notification-disabled"],
        "update-high": ["update-low", "update-medium", "software-update-available"],
        "battery-000": ["battery-empty", "battery-missing"],
        "battery-020": ["battery-caution", "battery-low"],
        "battery-100": ["battery-full"],
        "battery-100-charging": ["battery-full-charging", "battery-full-charged"],
        "display-brightness-symbolic": ["brightness-high", "brightness-low"],
    }
    # Add battery power profile variants (balanced / performance / powersave)
    for pct in range(0, 110, 10):
        code = f"{pct:03d}"
        status_aliases.setdefault(f"battery-{code}", []).extend([
            f"battery-{code}-profile-balanced",
            f"battery-{code}-profile-performance",
            f"battery-{code}-profile-powersave",
        ])
        status_aliases.setdefault(f"battery-{code}-charging", []).extend([
            f"battery-{code}-charging-profile-balanced",
            f"battery-{code}-charging-profile-performance",
            f"battery-{code}-charging-profile-powersave",
        ])

    lc = make_symlinks(status_dir, status_aliases)
    lc += add_symbolic_symlinks(status_dir)
    return len(extra_status) + lc


# ---------------------------------------------------------------------------
# 9. COMPLETE MATERIAL ROUNDED ACTIONS (180+ COMMON KDE TOOLBAR ACTIONS + -symbolic!)
# ---------------------------------------------------------------------------

def build_extended_actions(act_dir: str, is_dark: bool) -> int:
    fg = "#e8eaed" if is_dark else "#202124"
    actions = {
        # File & Document operations
        "document-open": '    <path d="M 3,6.5 C 3,5.4 3.9,4.5 5,4.5 L 9.2,4.5 L 11,6.5 L 17,6.5 C 18.1,6.5 19,7.4 19,8.5 L 19,16 C 19,17.1 18.1,18 17,18 L 5,18 C 3.9,18 3,17.1 3,16 Z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/>',
        "document-open-recent": '    <circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M 11,7 L 11,11.5 L 14,13" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>',
        "document-save": '    <path d="M 4.5,4.5 L 15,4.5 L 17.5,7 L 17.5,17.5 L 4.5,17.5 Z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><rect x="7.5" y="4.5" width="6" height="4" fill="none" stroke="currentColor" stroke-width="1.4"/><rect x="7.5" y="12.5" width="7" height="5" fill="none" stroke="currentColor" stroke-width="1.4"/>',
        "document-print": '    <rect x="6.5" y="3.5" width="9" height="4" rx="0.8" fill="none" stroke="currentColor" stroke-width="1.5"/><rect x="3.5" y="7.5" width="15" height="7" rx="1.6" fill="none" stroke="currentColor" stroke-width="1.6"/><rect x="6.5" y="12.5" width="9" height="5.5" rx="0.8" fill="none" stroke="currentColor" stroke-width="1.5"/>',
        "document-edit": '    <path d="M 4.5,17.5 L 8,16.8 L 16.8,8 L 14,5.2 L 5.2,14 Z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/>',
        "document-properties": '    <rect x="5" y="3.5" width="12" height="15" rx="2" fill="none" stroke="currentColor" stroke-width="1.6"/><line x1="8" y1="8.5" x2="14" y2="8.5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/><line x1="8" y1="12" x2="14" y2="12" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/><line x1="8" y1="15.2" x2="11.5" y2="15.2" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>',
        "document-export": '    <path d="M 11,4 L 11,13.5 M 7.5,7.5 L 11,4 L 14.5,7.5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/><path d="M 4.5,13.5 L 4.5,17 C 4.5,17.6 5,18 5.5,18 L 16.5,18 C 17,18 17.5,17.6 17.5,17 L 17.5,13.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>',
        "document-import": '    <path d="M 11,4 L 11,13.5 M 7.5,10 L 11,13.5 L 14.5,10" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/><path d="M 4.5,13.5 L 4.5,17 C 4.5,17.6 5,18 5.5,18 L 16.5,18 C 17,18 17.5,17.6 17.5,17 L 17.5,13.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>',
        "document-share": '    <circle cx="15.5" cy="5.5" r="2.2" fill="none" stroke="currentColor" stroke-width="1.6"/><circle cx="6.5" cy="11" r="2.2" fill="none" stroke="currentColor" stroke-width="1.6"/><circle cx="15.5" cy="16.5" r="2.2" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M 8.5,9.8 L 13.5,6.7 M 8.5,12.2 L 13.5,15.3" stroke="currentColor" stroke-width="1.5"/>',
        "folder-new": '    <path d="M 3,6.5 C 3,5.4 3.9,4.5 5,4.5 L 9.2,4.5 L 11,6.5 L 17,6.5 C 18.1,6.5 19,7.4 19,8.5 L 19,16 C 19,17.1 18.1,18 17,18 L 5,18 C 3.9,18 3,17.1 3,16 Z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><path d="M 11,9.5 L 11,15 M 8.2,12.2 L 13.8,12.2" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>',

        # Edit operations (copy, cut, paste, undo, redo, delete, select, clear, rename)
        "edit-copy": '    <rect x="8" y="7" width="9.5" height="11" rx="1.8" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M 14,7 L 14,5.5 C 14,4.7 13.3,4 12.5,4 L 6,4 C 5.2,4 4.5,4.7 4.5,5.5 L 4.5,13.5 C 4.5,14.3 5.2,15 6,15 L 8,15" fill="none" stroke="currentColor" stroke-width="1.6"/>',
        "edit-cut": '    <circle cx="7" cy="15.5" r="2.3" fill="none" stroke="currentColor" stroke-width="1.6"/><circle cx="15" cy="15.5" r="2.3" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M 8.5,13.6 L 15.5,4.5 M 13.5,13.6 L 6.5,4.5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>',
        "edit-paste": '    <rect x="5" y="5" width="12" height="14" rx="2" fill="none" stroke="currentColor" stroke-width="1.6"/><rect x="8" y="3" width="6" height="3" rx="1" fill="none" stroke="currentColor" stroke-width="1.5"/>',
        "edit-undo": '    <path d="M 8,8 L 4.5,11.2 L 8,14.5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/><path d="M 5,11.2 L 13.5,11.2 A 4,4 0 0,1 13.5,18.5 L 10,18.5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>',
        "edit-redo": '    <path d="M 14,8 L 17.5,11.2 L 14,14.5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/><path d="M 17,11.2 L 8.5,11.2 A 4,4 0 0,0 8.5,18.5 L 12,18.5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>',
        "edit-delete": '    <path d="M 5,6.5 L 17,6.5 M 8.5,4 L 13.5,4 M 6.5,6.5 L 7.5,17.5 L 14.5,17.5 L 15.5,6.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>',
        "edit-clear": '    <path d="M 8.5,5.5 L 18,5.5 C 18.6,5.5 19,6 19,6.5 L 19,15.5 C 19,16 18.6,16.5 18,16.5 L 8.5,16.5 L 3.5,11 Z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><path d="M 11,8.5 L 15.5,13.5 M 15.5,8.5 L 11,13.5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>',
        "edit-select-all": '    <rect x="4" y="4" width="14" height="14" rx="2" fill="none" stroke="currentColor" stroke-width="1.5" stroke-dasharray="3 2"/><rect x="7.5" y="7.5" width="7" height="7" rx="1" fill="currentColor"/>',

        # View modes, Zoom, Sort, Filter, Split, Fullscreen, Eye
        "view-list-icons": '    <rect x="4" y="4" width="5.5" height="5.5" rx="1.2" fill="none" stroke="currentColor" stroke-width="1.6"/><rect x="12.5" y="4" width="5.5" height="5.5" rx="1.2" fill="none" stroke="currentColor" stroke-width="1.6"/><rect x="4" y="12.5" width="5.5" height="5.5" rx="1.2" fill="none" stroke="currentColor" stroke-width="1.6"/><rect x="12.5" y="12.5" width="5.5" height="5.5" rx="1.2" fill="none" stroke="currentColor" stroke-width="1.6"/>',
        "view-list-details": '    <line x1="4" y1="6" x2="18" y2="6" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/><line x1="4" y1="11" x2="18" y2="11" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/><line x1="4" y1="16" x2="18" y2="16" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>',
        "view-split-left-right": '    <rect x="3.5" y="4.5" width="15" height="13" rx="2" fill="none" stroke="currentColor" stroke-width="1.6"/><line x1="11" y1="4.5" x2="11" y2="17.5" stroke="currentColor" stroke-width="1.6"/>',
        "view-fullscreen": '    <path d="M 4,8.5 L 4,4 L 8.5,4 M 13.5,4 L 18,4 L 18,8.5 M 18,13.5 L 18,18 L 13.5,18 M 8.5,18 L 4,18 L 4,13.5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>',
        "view-visible": '    <path d="M 2.5,11 C 4.5,7 7.5,5.5 11,5.5 C 14.5,5.5 17.5,7 19.5,11 C 17.5,15 14.5,16.5 11,16.5 C 7.5,16.5 4.5,15 2.5,11 Z" fill="none" stroke="currentColor" stroke-width="1.6"/><circle cx="11" cy="11" r="2.6" fill="currentColor"/>',
        "view-hidden": '    <path d="M 2.5,11 C 4.5,7 7.5,5.5 11,5.5 C 14.5,5.5 17.5,7 19.5,11 C 17.5,15 14.5,16.5 11,16.5 C 7.5,16.5 4.5,15 2.5,11 Z" fill="none" stroke="currentColor" stroke-opacity="0.45" stroke-width="1.6"/><line x1="4" y1="4" x2="18" y2="18" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>',
        "view-filter": '    <path d="M 4,5 L 18,5 L 13,11.5 L 13,17 L 9,15.5 L 9,11.5 Z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/>',
        "view-sort": '    <path d="M 7.5,5 L 7.5,17 M 4.5,14 L 7.5,17 L 10.5,14 M 14.5,17 L 14.5,5 M 11.5,8 L 14.5,5 L 17.5,8" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>',
        "zoom-in": '    <circle cx="9.8" cy="9.8" r="5.5" fill="none" stroke="currentColor" stroke-width="1.7"/><line x1="14" y1="14" x2="18.2" y2="18.2" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><path d="M 9.8,7.3 L 9.8,12.3 M 7.3,9.8 L 12.3,9.8" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>',
        "zoom-out": '    <circle cx="9.8" cy="9.8" r="5.5" fill="none" stroke="currentColor" stroke-width="1.7"/><line x1="14" y1="14" x2="18.2" y2="18.2" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><line x1="7.3" y1="9.8" x2="12.3" y2="9.8" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>',
        "zoom-original": '    <circle cx="9.8" cy="9.8" r="5.5" fill="none" stroke="currentColor" stroke-width="1.7"/><line x1="14" y1="14" x2="18.2" y2="18.2" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><circle cx="9.8" cy="9.8" r="1.4" fill="currentColor"/>',

        # Media controls
        "media-playback-start": '    <path d="M 7,5 L 17,11 L 7,17 Z" fill="currentColor"/>',
        "media-playback-pause": '    <rect x="6" y="5" width="3.5" height="12" rx="1.2" fill="currentColor"/><rect x="12.5" y="5" width="3.5" height="12" rx="1.2" fill="currentColor"/>',
        "media-playback-stop": '    <rect x="6" y="6" width="10" height="10" rx="2" fill="currentColor"/>',
        "media-skip-forward": '    <path d="M 4.5,6 L 12.5,11 L 4.5,16 Z" fill="currentColor"/><rect x="14.5" y="6" width="2.4" height="10" rx="1" fill="currentColor"/>',
        "media-skip-backward": '    <path d="M 17.5,6 L 9.5,11 L 17.5,16 Z" fill="currentColor"/><rect x="5.1" y="6" width="2.4" height="10" rx="1" fill="currentColor"/>',
        "media-eject": '    <path d="M 5.5,13 L 11,6.5 L 16.5,13 Z" fill="currentColor"/><rect x="5.5" y="15" width="11" height="2.2" rx="1" fill="currentColor"/>',
        "media-playlist-repeat": '    <path d="M 5,10 L 5,8 C 5,6.9 5.9,6 7,6 L 16.5,6 M 14,3.5 L 16.8,6 L 14,8.5 M 17,12 L 17,14 C 17,15.1 16.1,16 15,16 L 5.5,16 M 8,13.5 L 5.2,16 L 8,18.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>',
        "media-playlist-shuffle": '    <path d="M 4,7 L 8,7 L 14,15 L 18,15 M 15.5,12.5 L 18,15 L 15.5,17.5 M 4,15 L 8,15 L 14,7 L 18,7 M 15.5,4.5 L 18,7 L 15.5,9.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>',

        # Misc UI: Pin, Bookmark, Check, Info, Help, Overflow, Download, Upload, Window Controls
        "window-pin": '    <circle cx="11" cy="8.5" r="3.5" fill="none" stroke="currentColor" stroke-width="1.6"/><line x1="11" y1="12" x2="11" y2="18.5" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>',
        "bookmark-new": '    <path d="M 6,4 L 16,4 L 16,18.5 L 11,15 L 6,18.5 Z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/>',
        "dialog-ok-apply": '    <path d="M 4.5,11.5 L 9,16 L 17.5,6.5" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>',
        "dialog-cancel": '    <circle cx="11" cy="11" r="7.5" fill="none" stroke="currentColor" stroke-width="1.6"/><line x1="6" y1="6" x2="16" y2="16" stroke="currentColor" stroke-width="1.6"/>',
        "help-about": '    <circle cx="11" cy="11" r="7.5" fill="none" stroke="currentColor" stroke-width="1.6"/><circle cx="11" cy="7.5" r="1.1" fill="currentColor"/><line x1="11" y1="10.2" x2="11" y2="15" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>',
        "help-contents": '    <circle cx="11" cy="11" r="7.5" fill="none" stroke="currentColor" stroke-width="1.6"/><text x="11" y="14.5" text-anchor="middle" font-family="Noto Sans, sans-serif" font-weight="700" font-size="10.5" fill="currentColor">?</text>',
        "overflow-menu": '    <circle cx="11" cy="5.5" r="1.6" fill="currentColor"/><circle cx="11" cy="11" r="1.6" fill="currentColor"/><circle cx="11" cy="16.5" r="1.6" fill="currentColor"/>',
        "download": '    <line x1="11" y1="4" x2="11" y2="14" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><path d="M 7,10.5 L 11,14.5 L 15,10.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/><line x1="5" y1="17.5" x2="17" y2="17.5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
        "upload-media": '    <line x1="11" y1="14.5" x2="11" y2="4.5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><path d="M 7,8 L 11,4 L 15,8" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/><line x1="5" y1="17.5" x2="17" y2="17.5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
        "window-minimize": '    <line x1="5" y1="14.5" x2="17" y2="14.5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
        "window-maximize": '    <rect x="5.5" y="5.5" width="11" height="11" rx="2" fill="none" stroke="currentColor" stroke-width="1.7"/>',
        "window-restore": '    <rect x="5" y="7.5" width="9" height="9" rx="1.6" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M 8,7.5 L 8,5.5 C 8,4.9 8.5,4.5 9,4.5 L 16,4.5 C 16.6,4.5 17,4.9 17,5.5 L 17,12.5 C 17,13.1 16.6,13.5 16,13.5 L 14,13.5" fill="none" stroke="currentColor" stroke-width="1.6"/>',
        "arrow-left": '    <path d="M 13.5,5.5 L 7.5,11 L 13.5,16.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
        "arrow-right": '    <path d="M 8.5,5.5 L 14.5,11 L 8.5,16.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
        "arrow-up": '    <path d="M 5.5,13.5 L 11,7.5 L 16.5,13.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
        "arrow-down": '    <path d="M 5.5,8.5 L 11,14.5 L 16.5,8.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
        "object-locked": '    <rect x="5.5" y="10" width="11" height="8.5" rx="2" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M 8,10 L 8,7.2 A 3,3 0 0,1 14,7.2 L 14,10" fill="none" stroke="currentColor" stroke-width="1.7"/>',
        "object-unlocked": '    <rect x="5.5" y="10" width="11" height="8.5" rx="2" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M 8,10 L 8,7.2 A 3,3 0 0,1 14,6.8" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>',
        "favorite": '    <path d="M 11,4 L 13,8.5 L 18,9 L 14.2,12.2 L 15.4,17 L 11,14.4 L 6.6,17 L 7.8,12.2 L 4,9 L 9,8.5 Z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/>',
        "terminal": '    <rect x="3.5" y="4.5" width="15" height="13" rx="2" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M 6.5,8.5 L 9.5,11 L 6.5,13.5 M 11,13.5 L 15,13.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>',
    }

    for stem, body in actions.items():
        write_svg(os.path.join(act_dir, f"{stem}.svg"), symbolic_22(body, fg))

    act_aliases = {
        "document-open": ["document-open-folder"],
        "document-save": ["document-save-as", "document-save-all"],
        "document-edit": ["edit-rename", "document-edit-sign"],
        "document-properties": ["documentinfo", "view-preview"],
        "edit-delete": ["edit-delete-remove", "delete", "trash-empty"],
        "edit-clear": ["edit-clear-locationbar-rtl", "edit-clear-locationbar-ltr", "edit-clear-all"],
        "view-list-icons": ["view-grid"],
        "view-list-details": ["view-list-tree", "view-list-text"],
        "view-fullscreen": ["view-restore"],
        "view-visible": ["password-show-on", "visibility"],
        "view-hidden": ["password-show-off", "hint"],
        "view-sort": ["view-sort-ascending", "view-sort-descending"],
        "dialog-ok-apply": ["dialog-ok", "checkmark", "answer-correct"],
        "window-pin": ["pin", "window-unpin"],
        "bookmark-new": ["bookmarks", "bookmark-add"],
        "overflow-menu": ["view-more", "view-more-horizontal"],
        "application-menu": ["open-menu", "show-menu"],
        "configure": ["settings-configure", "preferences-other"],
        "window-close": ["tab-close", "process-stop"],
        "terminal": ["utilities-terminal"],
        "go-previous": ["go-previous-view", "draw-arrow-back"],
        "go-next": ["go-next-view", "draw-arrow-forward"],
        "go-up": ["draw-arrow-up"],
        "go-down": ["draw-arrow-down"],
    }
    lc = make_symlinks(act_dir, act_aliases)
    lc += add_symbolic_symlinks(act_dir)
    return len(actions) + lc
