# GRID OS KDE 6 Theme

[![GRID OS Theme CI](https://github.com/webdotpulse/GRID-OS-KDE6-Theme/actions/workflows/ci.yml/badge.svg)](https://github.com/webdotpulse/GRID-OS-KDE6-Theme/actions/workflows/ci.yml)
![KDE Plasma 6](https://img.shields.io/badge/KDE_Plasma-6.x-1a73e8?style=flat-square&logo=kde&logoColor=white)
![License](https://img.shields.io/badge/License-GPL--3.0--or--later-81c995?style=flat-square)

A complete, native **KDE Plasma 6** desktop experience built on **Material You (Material 3)** design principles — spanning the entire boot-to-desktop stack (**GRUB2 → Plymouth → SDDM → KSplash → Plasma 6 → KWin → Qt/Kvantum → GTK 3/4 & Flatpak → Apps**).

<p align="center">
  <img src="previews/gridos_dark_preview.png" alt="GRID OS KDE 6 Theme — Dark Mode" width="49%" />
  <img src="previews/gridos_light_preview.png" alt="GRID OS KDE 6 Theme — Light Mode" width="49%" />
</p>

## Highlights & Included Components

| Component | Package IDs / Paths | Highlights |
| :--- | :--- | :--- |
| **Global Themes (Look-and-Feel)** | `org.gridos.material.dark`, `org.gridos.material.light` | Centered floating **48px GRID OS Shelf**, custom geometric **GRID OS Splash Screen**, frosted **Logout overlay**, **Lock Screen**, and **Material You pill OSD**. |
| **GRID OS Launcher** | `org.gridos.launcher` | Configurable Shelf button (concentric ring, 9-dot grid, search, or custom icon) bound to `Meta` tap, live KRunner search, **"Continue" recent apps strip**, **Adaptive Circular Icon Framing**, keyboard navigation, Shelf pinning, and two full configuration pages. |
| **GRID OS Quick Settings** | `org.gridos.quicksettings` | Unified bottom-right Shelf capsule (`Date · Time \| Unread Badge \| Wi-Fi \| Vol`, scroll up to **150%**, middle-click mute). Includes **Notification Center** (with DND switch & Clear All), **Clipboard History** (Klipper search & restore), **3-mode Screen Capture strip** (`Region` / `Window` / `Screen`), **Audio Mixer, Wi-Fi, Bluetooth & Calendar** sub-pages, inline **Now Playing** media card, brightness slider, and 5 dynamic accents + `Auto`. |
| **GRID OS Tote (Holding Space)** | `org.gridos.tote` | Clean Shelf pill for **Pinned files**, recent **Screenshots** (2-column gallery with hover Copy & Pin), and **Downloads** with drag-and-drop and configurable badge/folders. |
| **GRID OS Desks Switcher** | `org.gridos.desks` | Virtual Desktop pill (`Desk 1`, `+`, hover `×` to close extra Desks) with scroll switching, Overview trigger, auto-hide single Desk option, and 1-click enable/disable. |
| **Wallpaper & Style Hub** | `org.gridos.personalize` (`apps/gridos-personalize.desktop`) | Native Qt6/Kirigami personalization hub: Light/Dark switching, 5 Material You accents, **Live Wallpaper-to-Accent Sync**, 8 curated 4K wallpapers, **1-click SDDM Login Screen sync**, **Shelf Layout Presets** (*Floating / Full / Dodge / Auto-Hide*), **Alt+Tab Switcher**, **GTK/Flatpak bridge**, Day/Night schedule, Kvantum vs Breeze, and Sound Theme. |
| **KWin `Alt+Tab` Window Switcher** | `kwin/tabbox/gridos_material` | Custom Material 3 **GRID OS Material Cards** TabBox with rounded frosted previews, live window thumbnails, tonal accent focus rings, and hover close pills. |
| **Kvantum Material 3 Widget Themes** | `kvantum/GridOS-Material-{Light,Dark}[Accent]` (10 themes) | True 9-slice cubic-Bezier Kvantum SVG themes across Light & Dark × all 5 accents with flat rounded menus (`menu-normal` + `menuitem-*`), tonal hover pills, transient overlay scrollbars, and Material 3 form controls. |
| **Plasma 6 Desktop & Aurorae Themes** | `GridOS-Material-Dark`, `GridOS-Material-Light` | Custom `KSvg` / `FrameSvg` `.svgz` frosted-glass Shelf, 20px rounded popups with KWin blur masks, 12px floating Aurorae titlebars with square maximized transition, and circular-wash window buttons. |
| **Icons & Multi-DPI Cursors** | `GridOS-Material`, `GridOS-Material-Dark`, `GridOS-Cursors` | 690+ flat Material SVGs + 2,300+ symlinks with dynamic `ColorScheme-Text` symbolics, plus **24px / 32px / 48px** Xcursor binaries with 12-frame animated Grid Blue spinners. |
| **Curated 4K Wallpaper Pack** | `wallpapers/GridOS-*` (8 bundles) | 8 bespoke 4K (`3840×2160`) Material You wallpapers spanning all 5 accent families plus Light and Ultrawide compositions. |
| **GRUB2, Plymouth & SDDM Boot Chain** | `grub/gridos-material`, `plymouth/gridos-material`, `sddm/GridOS-Material-SDDM` | Seamless `#202124` handoff from **GRUB2** bootloader → **Plymouth** splash (with LUKS prompt) → **SDDM** Qt6 login screen (with embedded on-demand Virtual Keyboard) → **KSplash** → **Plasma 6**. |
| **GTK 3/4, Flatpak, Konsole & App Themes** | `gtk/`, `konsole/`, `sounds/`, `browser/`, `extras/` | Accent-synced GTK 3/4 + Libadwaita CSS with **Flatpak bridge**, Material chimes, Konsole profiles, **10 Browser Manifest V3 themes**, plus **Kate/KWrite (10)**, **VS Code & Antigravity IDE (10)**, **Telegram Desktop (10)**, **Thunderbird**, **qBittorrent v5+**, **LibreOffice**, **Okular**, **Firefox**, **Fastfetch**, **Bash `PS1` + `LS_COLORS`**, **Vim**, and **Nano**. |

## 4K Material You Wallpaper Pack

<p align="center">
  <img src="previews/wallpaper_showcase.jpg" alt="GRID OS 4K Material You Wallpaper Pack" width="98%" />
</p>

## Live UI, Icons & Cursors

<p align="center">
  <img src="previews/personalize_hub_preview.png" alt="GRID OS Wallpaper & Style Hub" width="49%" />
  <img src="previews/kvantum_preview.png" alt="GRID OS Kvantum v3.0 Material 3 Controls" width="49%" />
</p>

<p align="center">
  <img src="previews/icon_showcase.png" alt="GRID OS Material Icon Showcase" width="49%" />
  <img src="previews/cursor_showcase.png" alt="GRID OS Multi-DPI Cursors" width="49%" />
</p>

## Quick Start

```bash
git clone https://github.com/webdotpulse/GRID-OS-KDE6-Theme.git
cd GRID-OS-KDE6-Theme

# Install all user-level components (no root required)
./install.sh

# Full GRID OS Material Dark setup (theme + Shelf + accent GTK/Flatpak + UX preset + KWin TabBox + App Themes)
./install.sh --apply-dark --gtk --ux --apps

# Or Light Mode (add --live-accent to auto-sync colors whenever your wallpaper changes):
./install.sh --apply-light --gtk --ux --apps --live-accent

# Or install the optional App Theme Suite standalone anytime:
./presets/install-app-themes.sh

# Optional: Apply minimal GRID OS Files layout to Dolphin
./presets/apply-dolphin-gridos.sh

# Optional: Enable KWin Aurorae titlebars + live KDE Qt/GTK theming in Chrome/Chromium (close browser first)
./presets/apply-chromium-gridos.sh --frame native --theme qt
```

### Multi-Distro System-Wide Finish (Kvantum, Roboto, SDDM, Plymouth & GRUB2)

`presets/install-system-finish.sh` automatically detects **Debian/Ubuntu (`apt`)**, **Arch/CachyOS/EndeavourOS (`pacman`)**, **Fedora/Nobara (`dnf`)**, and **openSUSE (`zypper`)**:

```bash
# Install Kvantum Qt6, Roboto fonts, SDDM login screen, Plymouth boot splash, and GRUB2 theme
sudo ./presets/install-system-finish.sh

# Or target specific system components:
sudo ./presets/install-system-finish.sh --full-boot          # SDDM + Plymouth + GRUB2 (skip distro packages)
sudo ./presets/install-system-finish.sh --sddm-and-plymouth  # SDDM + Plymouth only
sudo ./presets/install-system-finish.sh --grub-only          # GRUB2 Material You bootloader theme only
sudo ./presets/install-system-finish.sh --sddm-only          # SDDM login theme only
```

## CLI Controls

```bash
# Instant Light <-> Dark toggle (preserves Shelf & pinned apps)
gridos-theme-switch --toggle

# Dynamic Material You accents (or 'auto' for live wallpaper-to-accent daemon!)
gridos-theme-switch --accent auto      # Extracts hue & watches future wallpaper changes
gridos-theme-switch --accent sage      # blue | sage | lavender | coral | amber
gridos-theme-switch --disable-live-accent

# Accent-synced GTK 3/4 + Libadwaita CSS & Flatpak theme bridge
gridos-theme-switch --apply-gtk
gridos-theme-switch --sync-flatpak

# Automatic Day / Night switching via systemd user timers
gridos-theme-switch --enable-schedule --day 07:30 --night 19:30
gridos-theme-switch --disable-schedule

# Live Shelf widget toggles & Shelf layout presets (zero panel reset)
gridos-shelf-toggle layout floating    # floating | full | dodge | autohide
gridos-shelf-toggle desks off          # on | off | toggle
gridos-shelf-toggle tote-dot off       # on | off | toggle

# Sync your active desktop wallpaper, Dark/Light mode & accent to the SDDM login screen
gridos-sync-sddm
```

## Optional App Themes (`extras/` & `browser/`)

Run `./presets/install-app-themes.sh` (or `./install.sh --apps`) to install matching Material You themes across your installed apps — with automatic Light/Dark/Accent sync via `gridos-theme-switch` for Kate, LibreOffice, Okular, qBittorrent, Vim, and Nano:
- **Kate & KWrite (`extras/kate/`):** All 10 Light/Dark × 5-accent `KSyntaxHighlighting` themes.
- **VS Code / Antigravity IDE / VSCodium (`extras/vscode/`):** All 10 Material You Light/Dark × 5-accent color themes, plus `"window.titleBarStyle": "native"` for KWin Aurorae titlebars.
- **Chromium-Based Browsers (`browser/`, `presets/apply-chromium-gridos.sh`):** 10 frame-matched Manifest V3 themes across Light/Dark × all 5 accents, plus native KWin titlebar & live Qt/GTK theme helper (see [`browser/README.md`](browser/README.md)).
- **Telegram Desktop (`extras/telegram/`):** 10 drag-and-drop `.tdesktop-theme` bundles (Light/Dark × all 5 accents).
- **Thunderbird (`extras/thunderbird/`):** Auto Light/Dark `userChrome.css` & `userContent.css`.
- **qBittorrent v5+ (`extras/qbittorrent/`):** Light & Dark folder themes (`config.json` + `stylesheet.qss`) with semantic transfer colors.
- **LibreOffice (`extras/libreoffice/`):** Dark & Light Application Color Schemes + matching icon style.
- **Okular (`extras/okular/`):** `#202124` / `#e8eaed` Dark Reading Mode synced with Light/Dark toggles.
- **Firefox (`extras/firefox/`):** Auto Light/Dark Material 3 pill tabs, rounded URL bar, and menus (`userChrome.css`).
- **Fastfetch (`extras/fastfetch/`):** Geometric 2×2 **GRID OS** emblem and minimal system summary.
- **Terminal & CLI (`extras/shell/`, `extras/vim/`, `extras/nano/`):** Zero-dependency Material You Bash `PS1` + `LS_COLORS`, Vim Dark/Light colorschemes, and GNU Nano palettes.

## Rebuilding Assets from Source

Every generated theme asset (icons, Kvantum SVGs, Plasma `.svgz` themes, Aurorae decorations, Xcursor binaries, color schemes, sounds, Plymouth PNGs, GRUB2 9-slices/fonts, and previews) can be regenerated locally from `build/`:

```bash
python3 build/build_accents.py
python3 build/build_plasma_theme.py
python3 build/build_aurorae.py
python3 build/build_icons.py
python3 build/build_cursors.py
python3 build/build_kvantum.py
python3 build/build_sounds.py
python3 build/build_plymouth.py
python3 build/build_grub.py
python3 build/build_app_themes.py
python3 build/build_previews.py
```

## Uninstall

```bash
./uninstall.sh                   # Remove all user-installed GRID OS files, watchers & timers
./uninstall.sh --restore-breeze  # Restore KDE Breeze + Thumbnail Grid and remove GRID OS files
./uninstall.sh --sddm --boot     # Also remove system SDDM, Plymouth & GRUB2 themes (uses sudo)
```

## License

Released under the [GNU General Public License v3.0 or later](LICENSE).
