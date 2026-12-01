# GRID OS Material You for Chromium-Based Browsers

Google Chrome, Chromium, Brave, Vivaldi, and Edge default to **Client-Side Decorations (CSD)** and a built-in theme on Linux, which bypasses both KWin's Aurorae window decoration and KDE's color scheme.

## Option 1: Native KWin Window Decoration + Live KDE / GTK Sync (Recommended)

### Live in the Browser (2 clicks — works while running)
1. Open `chrome://settings/appearance`.
2. Under **Theme**, click **Use QT** (automatically follows `GridOSMaterialDark`/`Light` and live Material You accent changes) or **Use GTK** (uses `gridos-material.css` plus the exported GRID OS Aurorae `— □ ×` buttons even in compact CSD mode).
3. Right-click empty space on the tab strip and enable **Use system title bar and borders** so KWin draws the **GRID OS Aurorae** title bar, rounded top corners, and borders.

### Automated CLI Helper (when the browser is closed)
```bash
# Native KWin Aurorae titlebar + live Qt/KDE color scheme sync:
./presets/apply-chromium-gridos.sh --frame native --theme qt

# Or keep compact CSD tab strip + GTK3 GRID OS CSS & Aurorae buttons:
./presets/apply-chromium-gridos.sh --frame csd --theme gtk
```

## Option 2: Pixel-Matched Manifest V3 Themes (10 Variants)

If you prefer a fixed Material You frame/tab/omnibox palette (Light & Dark × Grid Blue, Sage, Lavender, Coral, Amber):

1. Open `chrome://extensions` and enable **Developer mode**.
2. Click **Load unpacked** and select any `browser/gridos-browser-*` folder (for example, `browser/gridos-browser-dark`).
3. Optionally enable **Use system title bar and borders** so KWin's Aurorae frame wraps the browser seamlessly.
