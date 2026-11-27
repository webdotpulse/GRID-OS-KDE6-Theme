#!/usr/bin/env bash
# GRID OS UX Preset for KDE Plasma 6
# Configures:
#   1. Meta/Super key tap -> GRID OS Everything Button Launcher
#   2. GRID OS window snapping & Overview shortcuts (Alt+[, Alt+], Meta+Tab)
#      while preserving Plasma defaults (Meta+Left, Meta+Right, Meta+W, Meta+L)
#   3. Smooth GRID OS KWin animations (Blur, Scale, Slide, Sliding Popups)
#   4. Ultrawide 3-column 25%/50%/25% tiling preset (padding=8px)
#   5. Lock Screen wallpaper synced to active GRID OS Material You wallpaper
#   6. GRID OS Typography (Roboto / Roboto Mono if installed; clean Noto Sans fallback)

set -euo pipefail

LOCAL_SHARE="${XDG_DATA_HOME:-$HOME/.local/share}"
LOCAL_CONFIG="${XDG_CONFIG_HOME:-$HOME/.config}"
BACKUP_DIR="$LOCAL_CONFIG/gridos-ux-backup-$(date +%Y%m%d-%H%M%S)"
FONTS_ONLY=false

while [[ $# -gt 0 ]]; do
    case "$1" in
        --fonts) FONTS_ONLY=true; shift ;;
        *) echo "Usage: $0 [--fonts]" >&2; exit 1 ;;
    esac
done

apply_fonts() {
    local ui_font="Noto Sans"
    local mono_font="Noto Sans Mono"
    if command -v fc-list >/dev/null 2>&1; then
        fc-cache -f >/dev/null 2>&1 || true
        local fam_list
        fam_list="$(fc-list : family 2>/dev/null || true)"
        if grep -qE '(^|,)Roboto(,|$)' <<< "$fam_list"; then
            ui_font="Roboto"
        fi
        if grep -qE '(^|,)Roboto Mono(,|$)' <<< "$fam_list"; then
            mono_font="Roboto Mono"
        fi
    fi

    echo "-> Configuring GRID OS typography: UI='${ui_font}', Mono='${mono_font}'..."
    kwriteconfig6 --file kdeglobals --group General --key font "${ui_font},10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
    kwriteconfig6 --file kdeglobals --group General --key fixed "${mono_font},10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
    kwriteconfig6 --file kdeglobals --group General --key menuFont "${ui_font},10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
    kwriteconfig6 --file kdeglobals --group General --key smallestReadableFont "${ui_font},8,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
    kwriteconfig6 --file kdeglobals --group General --key toolBarFont "${ui_font},10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
    kwriteconfig6 --file kdeglobals --group WM --key activeFont "${ui_font},10,-1,5,500,0,0,0,0,0,0,0,0,0,0,1"
}

if $FONTS_ONLY; then
    apply_fonts
    qdbus6 org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true
    exit 0
fi

# Safe backup of user configs before editing
mkdir -p "$BACKUP_DIR"
for cfg in kwinrc kglobalshortcutsrc kdeglobals kscreenlockerrc; do
    [[ -f "$LOCAL_CONFIG/$cfg" ]] && cp -a "$LOCAL_CONFIG/$cfg" "$BACKUP_DIR/"
done
echo "-> Backed up existing configs to $BACKUP_DIR"

# 1. Meta/Super key tap -> GRID OS Everything Button Launcher
echo "-> Binding Super/Meta tap to GRID OS Launcher..."
kwriteconfig6 --file kwinrc --group ModifierOnlyShortcuts --key Meta "org.kde.plasmashell,/PlasmaShell,org.kde.PlasmaShell,activateLauncherMenu"

# 2. GRID OS Window Snapping & Overview shortcuts (appended cleanly alongside KDE defaults!)
echo "-> Configuring GRID OS shortcuts (Alt+[, Alt+], Meta+Tab Overview)..."
python3 - << 'PYEOF'
import os, re

path = os.path.expanduser("~/.config/kglobalshortcutsrc")
if not os.path.exists(path):
    raise SystemExit(0)

text = open(path, encoding="utf-8").read()

# Map shortcut key -> additional GRID OS binding to append with \t if not already present
ADDITIONS = {
    "Window Quick Tile Left": "Alt+[",
    "Window Quick Tile Right": "Alt+]",
    "Overview": "Meta+Tab",
}

lines = text.splitlines(keepends=True)
in_kwin = False
out = []
for line in lines:
    stripped = line.strip()
    if stripped.startswith("["):
        in_kwin = (stripped == "[kwin]")
        out.append(line)
        continue
    if in_kwin and "=" in line:
        key, rest = line.split("=", 1)
        if key in ADDITIONS:
            parts = rest.rstrip("\n").split(",", 2)
            if len(parts) == 3:
                active, default, label = parts
                extra = ADDITIONS[key]
                existing = [s for s in active.split("\\t") if s and s != "none"]
                if extra not in existing:
                    existing.append(extra)
                new_active = "\\t".join(existing)
                line = f"{key}={new_active},{default},{label}\n"
    out.append(line)

with open(path, "w", encoding="utf-8") as f:
    f.writelines(out)
PYEOF

# 3. Smooth GRID OS KWin Animations, Frosted Blur & Material Cards Alt+Tab Switcher
echo "-> Enabling smooth GRID OS KWin animations, frosted blur & Alt+Tab cards..."
kwriteconfig6 --file kwinrc --group Plugins --key blurEnabled true
kwriteconfig6 --file kwinrc --group Plugins --key scaleEnabled true
kwriteconfig6 --file kwinrc --group Plugins --key slideEnabled true
kwriteconfig6 --file kwinrc --group Plugins --key slidingpopupsEnabled true
kwriteconfig6 --file kwinrc --group Plugins --key kwin4_effect_fadingpopupsEnabled true
kwriteconfig6 --file kwinrc --group TabBox --key LayoutName "gridos_material"
kwriteconfig6 --file kdeglobals --group KDE --key AnimationDurationFactor 1

# 4. Ultrawide 3-Column Tiling Preset (25% | 50% | 25% with crisp 8px GRID OS gap)
echo "-> Tuning 3-column ultrawide tiling gap (25% | 50% | 25%, 8px padding)..."
python3 - << 'PYEOF'
import os

path = os.path.expanduser("~/.config/kwinrc")
if os.path.exists(path):
    lines = open(path, encoding="utf-8").read().splitlines(keepends=True)
    in_tiling = False
    out = []
    for line in lines:
        s = line.strip()
        if s.startswith("["):
            in_tiling = s.startswith("[Tiling][")
            out.append(line)
            continue
        if in_tiling and s.startswith("padding="):
            out.append("padding=8\n")
            continue
        out.append(line)
    with open(path, "w", encoding="utf-8") as f:
        f.writelines(out)
PYEOF

# 5. Sync Lock Screen wallpaper to active GRID OS 4K wallpaper
cur_mode="dark"
[[ -f "$LOCAL_CONFIG/gridos-theme-state" ]] && source "$LOCAL_CONFIG/gridos-theme-state" || true
if [[ "${MODE:-dark}" == "light" ]]; then
    LOCK_WALL="$LOCAL_SHARE/wallpapers/GridOS-Material-Day/contents/images/3840x2160.png"
else
    LOCK_WALL="$LOCAL_SHARE/wallpapers/GridOS-Material-Night/contents/images/3840x2160.png"
fi
if [[ -f "$LOCK_WALL" ]]; then
    echo "-> Syncing Lock Screen wallpaper to GRID OS 4K backdrop..."
    kwriteconfig6 --file kscreenlockerrc --group Greeter --key WallpaperPlugin "org.kde.image"
    kwriteconfig6 --file kscreenlockerrc --group Greeter --group Wallpaper --group org.kde.image --group General --key Image "file://$LOCK_WALL"
fi

# 6. Typography (Roboto if installed, Noto Sans fallback)
apply_fonts

# Reload KWin & KGlobalAccel live
if command -v qdbus6 >/dev/null 2>&1; then
    qdbus6 org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true
    qdbus6 org.kde.kglobalaccel /kglobalaccel org.kde.KGlobalAccel.blockGlobalShortcuts false >/dev/null 2>&1 || true
fi

echo "-> GRID OS UX preset applied cleanly!"
