# GRID OS KDE 6 Theme

A complete, native **KDE Plasma 6** desktop experience built on **Material You (Material 3)** design principles — featuring **Light** and **Dark** modes, **5 dynamic accent palettes** (`Grid Blue`, `Sage`, `Lavender`, `Coral`, `Amber`) with automatic wallpaper color matching, 5 bespoke Plasma 6 plasmoids, expressive 9-slice Kvantum themes, icons, multi-DPI cursors, SDDM login screen, Plymouth boot splash, and sound theme.

<p align="center">
  <img src="previews/gridos_dark_preview.png" alt="GRID OS KDE 6 Theme — Dark Mode" width="49%" />
  <img src="previews/gridos_light_preview.png" alt="GRID OS KDE 6 Theme — Light Mode" width="49%" />
</p>

## Highlights & Included Components

| Component | Package IDs / Paths | Highlights |
| :--- | :--- | :--- |
| **Global Themes (Look-and-Feel)** | `org.gridos.material.dark`, `org.gridos.material.light` | Ties every component together with a centered, floating **48px GRID OS Shelf**, custom geometric **GRID OS Splash Screen**, frosted **Logout overlay**, **Lock Screen**, and **Material You pill OSD**. |
| **GRID OS Launcher** | `org.gridos.launcher` | Configurable Shelf button (concentric ring, 9-dot grid, search, or custom icon) bound to `Meta` tap, live KRunner search, **"Continue" recent apps strip**, **Adaptive Circular Icon Framing**, arrow-key + Enter navigation, right-click Shelf pinning & drag-and-drop, and two full configuration pages. |
| **GRID OS Quick Settings** | `org.gridos.quicksettings` | Unified bottom-right Shelf capsule (`Date · Time \| Unread Badge \| Wi-Fi \| Vol`, scroll up to **150%**, middle-click mute). Click the unread badge or banner to open the **Notification Center** (with Do Not Disturb switch, dismiss & clear all), plus **Audio Mixer, Wi-Fi, Bluetooth & Month Calendar** sub-pages, inline **"Now Playing"** media card, 150% volume boost + brightness sliders, and 5 dynamic accent dots + `Auto` wallpaper match. |
| **GRID OS Tote (Holding Space)** | `org.gridos.tote` | Clean Shelf pill for **Pinned files**, recent **Screenshots** (2-column gallery with hover Copy & Pin), and **Downloads** with drag-and-drop and configurable badge/folders. |
| **GRID OS Desks Switcher** | `org.gridos.desks` | Virtual Desktop pill (`Desk 1`, `+`, hover `×` to close extra Desks) with scroll switching, Overview trigger, auto-hide single Desk option, and 1-click enable/disable. |
| **Wallpaper & Style Hub** | `org.gridos.personalize` (`apps/gridos-personalize.desktop`) | Native Qt6/Kirigami personalization app for Light/Dark switching, 5 dynamic accents + `Auto`, 4K wallpapers, Day/Night schedule, Kvantum vs Breeze, Sound Theme, and live Shelf widget toggles. |
| **Kvantum Material 3 Widget Themes** | `kvantum/GridOS-Material-{Light,Dark}[Accent]` (10 themes) | True 9-slice cubic-Bezier Kvantum SVG themes across Light & Dark × all 5 accents with flat rounded menus (`menu-normal` + `menuitem-*`), smooth tonal hover pills, transient overlay scrollbars, and Material 3 checkboxes/radios/sliders. |
| **Plasma 6 Desktop Themes** | `GridOS-Material-Dark`, `GridOS-Material-Light` | Custom `KSvg` / `FrameSvg` `.svgz` frosted-glass Shelf, 20px rounded popups with KWin blur masks & concentric shadows, pill task indicators, switches, and sliders. |
| **KWin 6 Aurorae Decorations** | `GridOS-Material-Dark`, `GridOS-Material-Light` | 12px rounded floating corners, seamless square maximized titlebar, ultrawide active focus rim, and right-aligned circular-wash titlebar buttons (`—`, `□`, `×`). |
| **GRID OS Material Icon Themes** | `GridOS-Material`, `GridOS-Material-Dark` | 690+ bespoke flat Material SVGs + 2,300+ symlinks covering applications, System Settings KCM badges, places/devices/categories/emblems/mimetypes, and `ColorScheme-Text` dynamic symbolics. |
| **Multi-DPI Cursor Theme** | `GridOS-Cursors` | Jet-black fill with crisp white halo and drop shadow compiled in **24px, 32px, and 48px** Xcursor binaries, including 12-frame animated Grid Blue spinners. |
| **SDDM Login Theme (Qt6)** | `sddm/GridOS-Material-SDDM` | Frosted-wallpaper sign-in screen with circular avatar, pill password input + reveal toggle, embedded on-demand Virtual Keyboard (no fullscreen auto-popup), Caps Lock warning, power/session shelf pills, and seamless `#202124` handoff to Splash. |
| **Plymouth Boot Splash** | `plymouth/gridos-material` | Clean `#202124` boot animation featuring the geometric **GRID OS** emblem, animated Grid Blue progress pill, and LUKS passphrase prompt support. |
| **Sound Theme, Konsole, GTK & Browser** | `sounds/GridOS-Material`, `konsole/`, `gtk/`, `browser/` | Soft synthesized Material acoustic chimes, dark/light Konsole terminal palettes, dynamic GTK 3/4 CSS, and frame-matched Manifest V3 browser themes. |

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

# Full GRID OS Material Dark setup (theme + Shelf + GTK 3/4 + UX shortcuts/animations)
./install.sh --apply-dark --gtk --ux

# Or Light Mode:
./install.sh --apply-light --gtk --ux

# Optional: Apply minimal GRID OS Files layout to Dolphin
./presets/apply-dolphin-gridos.sh
```

### System-Wide Finish (Kvantum Qt6, Roboto Fonts, SDDM Login & Plymouth Boot Splash)

```bash
# Installs qt6-style-kvantum, fonts-roboto, GridOS-Material-SDDM, and gridos-material Plymouth splash
sudo ./presets/install-system-finish.sh

# Or SDDM + Plymouth only (if Kvantum & Roboto are already installed):
sudo ./presets/install-system-finish.sh --sddm-and-plymouth
```

## CLI Controls

```bash
# Instant Light <-> Dark toggle
gridos-theme-switch --toggle

# Dynamic Material You accent (or auto-extract from active wallpaper)
gridos-theme-switch --accent auto
gridos-theme-switch --accent sage    # blue | sage | lavender | coral | amber

# Automatic Day / Night switching via systemd user timers
gridos-theme-switch --enable-schedule --day 07:30 --night 19:30
gridos-theme-switch --disable-schedule

# Live Shelf widget toggles
gridos-shelf-toggle desks off        # Hide GRID OS Desks switcher
gridos-shelf-toggle desks on         # Show GRID OS Desks switcher
gridos-shelf-toggle tote-dot off     # Hide Tote indicator dot
```

## Rebuilding Assets from Source

Every generated theme asset (icons, Kvantum SVGs, Plasma `.svgz` themes, Aurorae decorations, Xcursor binaries, color schemes, sounds, Plymouth PNGs, and previews) can be regenerated locally from `build/`:

```bash
python3 build/build_accents.py
python3 build/build_plasma_theme.py
python3 build/build_aurorae.py
python3 build/build_icons.py
python3 build/build_cursors.py
python3 build/build_kvantum.py
python3 build/build_sounds.py
python3 build/build_plymouth.py
python3 build/build_previews.py
```

## Uninstall

```bash
./uninstall.sh                   # Remove all user-installed GRID OS files & timers
./uninstall.sh --restore-breeze  # Restore KDE Breeze and remove all GRID OS files
./uninstall.sh --sddm            # Also remove /usr/share/sddm/themes/GridOS-Material-SDDM
```

## License

Released under the [GNU General Public License v3.0 or later](LICENSE).
