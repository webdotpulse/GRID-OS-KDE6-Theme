#!/usr/bin/env bash
# GRID OS Material You Full Theme Suite Installer for KDE Plasma 6
# Installs BOTH Light & Dark variants cleanly into ~/.local/share/ & ~/.config/ (no root needed),
# with optional one-click --apply-light / --apply-dark, --gtk, --live-accent, --ux, and --sddm.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOCAL_SHARE="${XDG_DATA_HOME:-$HOME/.local/share}"
LOCAL_CONFIG="${XDG_CONFIG_HOME:-$HOME/.config}"
LOCAL_BIN="$HOME/.local/bin"

APPLY_MODE=""
APPLY_LAYOUT=true
INSTALL_SDDM=false
APPLY_GTK=false
APPLY_UX=false
APPLY_APPS=false
LIVE_ACCENT=false
DRY_RUN=false

usage() {
    cat << 'EOF'
GRID OS KDE 6 Theme for KDE Plasma 6 — Installer

Usage:
  ./install.sh [OPTIONS]

Options:
  --apply-light     Install all components AND apply GRID OS Material Light now
  --apply-dark      Install all components AND apply GRID OS Material Dark now
  --no-layout       When applying, keep your existing Plasma panels/widgets intact
  --gtk             Enable accent-synced GTK 3/4 + Libadwaita CSS (+ Flatpak bridge if installed)
  --apps            Also install matching GRID OS app themes (Kate, VS Code/IDE, Thunderbird,
                    qBittorrent, LibreOffice, Okular, Telegram, Bash, Vim, Nano)
  --live-accent     Enable systemd user path watcher for live wallpaper-to-accent Material You sync
  --ux              Apply GRID OS shortcuts (Meta launcher, Alt+[/], Meta+Tab), KWin TabBox,
                    smooth animations, 3-column ultrawide tiling, and Roboto/Noto fonts
  --sddm            Also install the SDDM login screen to /usr/share/sddm/themes/ (uses sudo)
  --dry-run         Print what would be installed without modifying your system
  -h, --help        Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --apply-light) APPLY_MODE="light"; shift ;;
        --apply-dark)  APPLY_MODE="dark"; shift ;;
        --no-layout)   APPLY_LAYOUT=false; shift ;;
        --gtk)         APPLY_GTK=true; shift ;;
        --apps)        APPLY_APPS=true; shift ;;
        --live-accent) LIVE_ACCENT=true; shift ;;
        --ux)          APPLY_UX=true; shift ;;
        --sddm)        INSTALL_SDDM=true; shift ;;
        --dry-run)     DRY_RUN=true; shift ;;
        -h|--help)     usage; exit 0 ;;
        *)             echo "Unknown option: $1" >&2; usage; exit 1 ;;
    esac
done

run_cmd() {
    if $DRY_RUN; then
        echo "[dry-run] $*"
    else
        "$@"
    fi
}

copy_dir() {
    local src="$1"
    local dst="$2"
    run_cmd mkdir -p "$(dirname "$dst")"
    run_cmd rm -rf "$dst"
    run_cmd cp -a "$src" "$dst"
}

echo "================================================================"
echo "  Installing GRID OS KDE 6 Theme for KDE Plasma 6"
echo "================================================================"

# Detect Aurorae v2 (Plasma 6.3+) vs v1 (Plasma 6.0-6.2)
AURORAE_LIB="org.kde.kwin.aurorae.v2"
if ! find /usr/lib* -name "org.kde.kwin.aurorae.v2.so" 2>/dev/null | grep -q .; then
    AURORAE_LIB="org.kde.kwin.aurorae"
fi
echo "-> Detected KWin Aurorae library: $AURORAE_LIB"

# 1. Color Schemes (Light & Dark + all 5 Material You dynamic accents)
echo "-> Installing Material You Color Schemes (10 Light/Dark accent variants)..."
run_cmd mkdir -p "$LOCAL_SHARE/color-schemes"
for cs in "$SCRIPT_DIR"/color-schemes/GridOSMaterial*.colors; do
    run_cmd cp -f "$cs" "$LOCAL_SHARE/color-schemes/"
done

# 2. Plasma 6 Desktop Themes (Plasma Styles)
echo "-> Installing Plasma Desktop Themes..."
copy_dir "$SCRIPT_DIR/plasma/desktoptheme/GridOS-Material-Light" "$LOCAL_SHARE/plasma/desktoptheme/GridOS-Material-Light"
copy_dir "$SCRIPT_DIR/plasma/desktoptheme/GridOS-Material-Dark"  "$LOCAL_SHARE/plasma/desktoptheme/GridOS-Material-Dark"

# 3. Aurorae KWin 6 Window Decorations & Material Cards Alt+Tab Switcher
echo "-> Installing Aurorae Window Decorations..."
copy_dir "$SCRIPT_DIR/aurorae/themes/GridOS-Material-Light" "$LOCAL_SHARE/aurorae/themes/GridOS-Material-Light"
copy_dir "$SCRIPT_DIR/aurorae/themes/GridOS-Material-Dark"  "$LOCAL_SHARE/aurorae/themes/GridOS-Material-Dark"
if [[ -d "$SCRIPT_DIR/kwin/tabbox/gridos_material" ]]; then
    echo "-> Installing KWin Material Cards Window Switcher (Alt+Tab TabBox)..."
    copy_dir "$SCRIPT_DIR/kwin/tabbox/gridos_material" "$LOCAL_SHARE/kwin/tabbox/gridos_material"
fi

# 4. GRID OS Material Icon Themes (Light & Dark)
echo "-> Installing GRID OS Material Icon Themes..."
copy_dir "$SCRIPT_DIR/icons/GridOS-Material"      "$LOCAL_SHARE/icons/GridOS-Material"
copy_dir "$SCRIPT_DIR/icons/GridOS-Material-Dark" "$LOCAL_SHARE/icons/GridOS-Material-Dark"

# 5. GRID OS Multi-DPI Cursor Theme (install to both ~/.icons and ~/.local/share/icons)
echo "-> Installing GRID OS Cursor Theme..."
copy_dir "$SCRIPT_DIR/cursors/GridOS-Cursors" "$LOCAL_SHARE/icons/GridOS-Cursors"
copy_dir "$SCRIPT_DIR/cursors/GridOS-Cursors" "$HOME/.icons/GridOS-Cursors"

# 6. Curated 4K GRID OS Material You Wallpaper Pack
echo "-> Installing 4K GRID OS Material You Wallpapers..."
for wdir in "$SCRIPT_DIR"/wallpapers/GridOS-*; do
    [[ -d "$wdir" ]] && copy_dir "$wdir" "$LOCAL_SHARE/wallpapers/$(basename "$wdir")"
done

# 7. Native Plasma 6 Plasmoids (Launcher, Quick Settings, Tote, Desks, Wallpaper & Style Hub)
echo "-> Installing GRID OS Launcher (org.gridos.launcher)..."
copy_dir "$SCRIPT_DIR/plasma/plasmoids/org.gridos.launcher" "$LOCAL_SHARE/plasma/plasmoids/org.gridos.launcher"
echo "-> Installing GRID OS Quick Settings Pill (org.gridos.quicksettings)..."
copy_dir "$SCRIPT_DIR/plasma/plasmoids/org.gridos.quicksettings" "$LOCAL_SHARE/plasma/plasmoids/org.gridos.quicksettings"
echo "-> Installing GRID OS Tote / Holding Space (org.gridos.tote)..."
copy_dir "$SCRIPT_DIR/plasma/plasmoids/org.gridos.tote" "$LOCAL_SHARE/plasma/plasmoids/org.gridos.tote"
echo "-> Installing GRID OS Desks Switcher (org.gridos.desks)..."
copy_dir "$SCRIPT_DIR/plasma/plasmoids/org.gridos.desks" "$LOCAL_SHARE/plasma/plasmoids/org.gridos.desks"
echo "-> Installing GRID OS Wallpaper & Style Hub (org.gridos.personalize)..."
copy_dir "$SCRIPT_DIR/plasma/plasmoids/org.gridos.personalize" "$LOCAL_SHARE/plasma/plasmoids/org.gridos.personalize"
run_cmd mkdir -p "$LOCAL_SHARE/applications"
run_cmd cp -f "$SCRIPT_DIR/apps/gridos-personalize.desktop" "$LOCAL_SHARE/applications/"

# 8. CLI Tools (~/.local/bin/gridos-theme-switch, gridos-shelf-toggle, gridos-sync-sddm)
echo "-> Installing GRID OS CLI tools (~/.local/bin/gridos-*)..."
run_cmd mkdir -p "$LOCAL_BIN"
run_cmd cp -f "$SCRIPT_DIR/switch-theme.sh" "$LOCAL_BIN/gridos-theme-switch"
run_cmd chmod +x "$LOCAL_BIN/gridos-theme-switch"
if [[ -f "$SCRIPT_DIR/presets/toggle-shelf-widget.sh" ]]; then
    run_cmd cp -f "$SCRIPT_DIR/presets/toggle-shelf-widget.sh" "$LOCAL_BIN/gridos-shelf-toggle"
    run_cmd chmod +x "$LOCAL_BIN/gridos-shelf-toggle"
fi
if [[ -f "$SCRIPT_DIR/presets/sync-sddm.sh" ]]; then
    run_cmd cp -f "$SCRIPT_DIR/presets/sync-sddm.sh" "$LOCAL_BIN/gridos-sync-sddm"
    run_cmd chmod +x "$LOCAL_BIN/gridos-sync-sddm"
fi

# 9. Global Themes (Look-and-Feel + Splash + Logout + Lockscreen + GRID OS Shelf Layout)
echo "-> Installing Global Themes (Look-and-Feel)..."
copy_dir "$SCRIPT_DIR/plasma/look-and-feel/org.gridos.material.light" "$LOCAL_SHARE/plasma/look-and-feel/org.gridos.material.light"
copy_dir "$SCRIPT_DIR/plasma/look-and-feel/org.gridos.material.dark"  "$LOCAL_SHARE/plasma/look-and-feel/org.gridos.material.dark"
if ! $DRY_RUN; then
    sed -i "s/^library=.*/library=$AURORAE_LIB/" \
        "$LOCAL_SHARE/plasma/look-and-feel/org.gridos.material.light/contents/defaults" \
        "$LOCAL_SHARE/plasma/look-and-feel/org.gridos.material.dark/contents/defaults"
fi

# 10. Kvantum Material You Widget Themes (all 10 Light/Dark x 5 Accent variants)
if [[ -d "$SCRIPT_DIR/kvantum/GridOS-Material-Light" ]]; then
    echo "-> Installing Kvantum Material You Widget Themes (10 true 9-slice accent variants)..."
    for kvdir in "$SCRIPT_DIR"/kvantum/GridOS-Material-*; do
        [[ -d "$kvdir" ]] && copy_dir "$kvdir" "$LOCAL_CONFIG/Kvantum/$(basename "$kvdir")"
    done
fi

# 11. GRID OS Material You Sound Theme
if [[ -d "$SCRIPT_DIR/sounds/GridOS-Material" ]]; then
    echo "-> Installing GRID OS Material Sound Theme (~/.local/share/sounds/GridOS-Material)..."
    copy_dir "$SCRIPT_DIR/sounds/GridOS-Material" "$LOCAL_SHARE/sounds/GridOS-Material"
fi

# 12. Konsole GRID OS Terminal Color Schemes & Profile
echo "-> Installing Konsole GRID OS Terminal Themes..."
run_cmd mkdir -p "$LOCAL_SHARE/konsole"
run_cmd cp -f "$SCRIPT_DIR/konsole/GridOS-Terminal-Dark.colorscheme"  "$LOCAL_SHARE/konsole/"
run_cmd cp -f "$SCRIPT_DIR/konsole/GridOS-Terminal-Light.colorscheme" "$LOCAL_SHARE/konsole/"
run_cmd cp -f "$SCRIPT_DIR/konsole/GridOS-Terminal.profile"           "$LOCAL_SHARE/konsole/"

# Refresh Icon, Plasma SVG & KDE Caches
if ! $DRY_RUN; then
    rm -f "$HOME/.cache/plasma_theme_GridOS-Material-"*.kcache "$HOME/.cache/plasma-svgelements-"* 2>/dev/null || true
    command -v gtk-update-icon-cache >/dev/null 2>&1 && {
        gtk-update-icon-cache -f -t "$LOCAL_SHARE/icons/GridOS-Material" 2>/dev/null || true
        gtk-update-icon-cache -f -t "$LOCAL_SHARE/icons/GridOS-Material-Dark" 2>/dev/null || true
    }
    command -v kbuildsycoca6 >/dev/null 2>&1 && kbuildsycoca6 --noincremental >/dev/null 2>&1 || true
fi

# Optional: SDDM Login Screen Theme (system-wide, requires sudo)
if $INSTALL_SDDM; then
    echo "-> Installing SDDM Login Theme to /usr/share/sddm/themes/GridOS-Material-SDDM (requires sudo)..."
    run_cmd sudo bash "$SCRIPT_DIR/presets/install-system-finish.sh" --sddm-only
fi

# Optional: Apply Light or Dark Global Theme immediately
if [[ -n "$APPLY_MODE" ]]; then
    if [[ "$APPLY_MODE" == "light" ]]; then
        LNF_ID="org.gridos.material.light"
        DECO_NAME="__aurorae__svg__GridOS-Material-Light"
        KV_THEME="GridOS-Material-Light"
    else
        LNF_ID="org.gridos.material.dark"
        DECO_NAME="__aurorae__svg__GridOS-Material-Dark"
        KV_THEME="GridOS-Material-Dark"
    fi

    echo "-> Applying Global Theme: $LNF_ID (layout=$APPLY_LAYOUT)..."
    if $APPLY_LAYOUT; then
        run_cmd plasma-apply-lookandfeel --apply "$LNF_ID" --resetLayout
    else
        run_cmd plasma-apply-lookandfeel --apply "$LNF_ID"
    fi

    if command -v kwriteconfig6 >/dev/null 2>&1; then
        run_cmd kwriteconfig6 --notify --file kwinrc --group org.kde.kdecoration2 --key library "$AURORAE_LIB"
        run_cmd kwriteconfig6 --notify --file kwinrc --group org.kde.kdecoration2 --key theme "$DECO_NAME"
        run_cmd kwriteconfig6 --notify --file kwinrc --group org.kde.kdecoration2 --key ButtonsOnLeft ""
        run_cmd kwriteconfig6 --notify --file kwinrc --group org.kde.kdecoration2 --key ButtonsOnRight "IAX"
        run_cmd kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key BorderSize "Tiny"
        run_cmd kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key BorderSizeAuto "false"
        run_cmd kwriteconfig6 --file kwinrc --group TabBox --key LayoutName "gridos_material"
        run_cmd kwriteconfig6 --file kwinrc --group Plugins --key blurEnabled true
    fi

    if ! $DRY_RUN; then
        mkdir -p "$LOCAL_CONFIG/Kvantum"
        printf '[General]\ntheme=%s\n' "$KV_THEME" > "$LOCAL_CONFIG/Kvantum/kvantum.kvconfig"
        printf 'MODE=%s\nACCENT=blue\nAUTO_ACCENT=false\nLAST_WALLPAPER=\n' "$APPLY_MODE" > "$LOCAL_CONFIG/gridos-theme-state"
    fi

    if command -v plasma-apply-cursortheme >/dev/null 2>&1; then
        run_cmd plasma-apply-cursortheme GridOS-Cursors || true
    fi

    if $APPLY_GTK; then
        echo "-> Enabling accent-synced GTK 3/4 + Libadwaita CSS (and Flatpak bridge if available)..."
        run_cmd "$LOCAL_BIN/gridos-theme-switch" --apply-gtk
    fi

    if $LIVE_ACCENT; then
        echo "-> Enabling live wallpaper-to-accent Material You daemon..."
        run_cmd "$LOCAL_BIN/gridos-theme-switch" --enable-live-accent
    fi

    if ! $DRY_RUN && command -v qdbus6 >/dev/null 2>&1; then
        qdbus6 org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true
        qdbus6 org.kde.kded6 /kded unloadModule gtkconfig >/dev/null 2>&1 || true
        qdbus6 org.kde.kded6 /kded loadModule gtkconfig >/dev/null 2>&1 || true
        if [[ -d "$LOCAL_CONFIG/gtk-3.0/assets" && -d "$LOCAL_CONFIG/gtk-4.0" ]]; then
            sleep 0.3
            mkdir -p "$LOCAL_CONFIG/gtk-4.0/assets"
            cp -f "$LOCAL_CONFIG/gtk-3.0/assets/"*.svg "$LOCAL_CONFIG/gtk-4.0/assets/" 2>/dev/null || true
        fi
        # Tuck System Tray duplicates into the ^ drawer on panels that already use GRID OS Quick Settings
        qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript '
var ps = panels();
var toHide = ["org.kde.plasma.volume","org.kde.plasma.networkmanagement","org.kde.plasma.bluetooth","org.kde.plasma.brightness","org.kde.plasma.notifications","org.kde.plasma.clipboard","org.kde.plasma.mediacontroller"];
for (var i = 0; i < ps.length; i++) {
    var ws = ps[i].widgets(), hasQS = false;
    for (var j = 0; j < ws.length; j++) if (ws[j].type === "org.gridos.quicksettings") hasQS = true;
    if (!hasQS) continue;
    for (var j = 0; j < ws.length; j++) {
        if (ws[j].type === "org.kde.plasma.systemtray") {
            ws[j].currentConfigGroup = ["General"];
            var raw = String(ws[j].readConfig("hiddenItems", ""));
            var cur = raw ? raw.split(",").filter(function(x){ return x.length > 0; }) : [];
            for (var k = 0; k < toHide.length; k++) if (cur.indexOf(toHide[k]) === -1) cur.push(toHide[k]);
            ws[j].writeConfig("hiddenItems", cur);
            ws[j].reloadConfig();
        }
    }
}
' >/dev/null 2>&1 || true
    fi

    echo "-> Applied GRID OS Material (${APPLY_MODE^}) successfully!"
else
    if $APPLY_GTK; then
        echo "-> Enabling accent-synced GTK 3/4 + Libadwaita CSS (and Flatpak bridge if available)..."
        run_cmd "$LOCAL_BIN/gridos-theme-switch" --apply-gtk
    fi
    if $LIVE_ACCENT; then
        echo "-> Enabling live wallpaper-to-accent Material You daemon..."
        run_cmd "$LOCAL_BIN/gridos-theme-switch" --enable-live-accent
    fi
fi

# Optional: Apply GRID OS UX preset (shortcuts, Meta launcher, animations, ultrawide tiling, typography)
if $APPLY_UX; then
    echo "-> Applying GRID OS UX Preset..."
    run_cmd bash "$SCRIPT_DIR/presets/apply-gridos-ux.sh"
fi

# Optional: Install GRID OS App Themes (Kate, VS Code/IDE, Thunderbird, qBittorrent, LibreOffice, Okular, Shell/Vim/Nano)
if $APPLY_APPS; then
    echo "-> Installing GRID OS App Themes..."
    run_cmd bash "$SCRIPT_DIR/presets/install-app-themes.sh"
fi

if [[ -z "$APPLY_MODE" ]]; then
    echo ""
    echo "Installation complete! All components are installed in $LOCAL_SHARE & $LOCAL_CONFIG."
    echo "Quick commands:"
    echo "  ./install.sh --apply-dark --gtk --ux      (Full GRID OS Material Dark + UX preset)"
    echo "  ./install.sh --apply-light --gtk --ux     (Full GRID OS Material Light + UX preset)"
    echo "  gridos-theme-switch --toggle              (Instant Light <-> Dark flip)"
    echo "  gridos-theme-switch --accent auto         (Live wallpaper-to-accent Material You sync)"
    echo "  gridos-shelf-toggle layout floating|full|dodge|autohide"
fi
