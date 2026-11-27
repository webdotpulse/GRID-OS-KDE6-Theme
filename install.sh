#!/usr/bin/env bash
# GRID OS Material You Full Theme Suite Installer for KDE Plasma 6
# Installs BOTH Light & Dark variants cleanly into ~/.local/share/ & ~/.config/ (no root needed),
# with optional one-click --apply-light / --apply-dark, --gtk, --ux, and --sddm login theme install.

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
  --gtk             Also enable GRID OS Material You CSS for GTK 3 & GTK 4 apps
  --ux              Also apply GRID OS shortcuts (Meta launcher, Alt+[/], Meta+Tab),
                    smooth KWin animations, 3-column ultrawide tiling, and Roboto/Noto fonts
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

# 3. Aurorae KWin 6 Window Decorations
echo "-> Installing Aurorae Window Decorations..."
copy_dir "$SCRIPT_DIR/aurorae/themes/GridOS-Material-Light" "$LOCAL_SHARE/aurorae/themes/GridOS-Material-Light"
copy_dir "$SCRIPT_DIR/aurorae/themes/GridOS-Material-Dark"  "$LOCAL_SHARE/aurorae/themes/GridOS-Material-Dark"

# 4. GRID OS Material Icon Themes (Light & Dark)
echo "-> Installing GRID OS Material Icon Themes..."
copy_dir "$SCRIPT_DIR/icons/GridOS-Material"      "$LOCAL_SHARE/icons/GridOS-Material"
copy_dir "$SCRIPT_DIR/icons/GridOS-Material-Dark" "$LOCAL_SHARE/icons/GridOS-Material-Dark"

# 5. GRID OS Multi-DPI Cursor Theme (install to both ~/.icons and ~/.local/share/icons)
echo "-> Installing GRID OS Cursor Theme..."
copy_dir "$SCRIPT_DIR/cursors/GridOS-Cursors" "$LOCAL_SHARE/icons/GridOS-Cursors"
copy_dir "$SCRIPT_DIR/cursors/GridOS-Cursors" "$HOME/.icons/GridOS-Cursors"

# 6. Wallpapers (Day/Dynamic + Night)
echo "-> Installing GRID OS Material You Wallpapers..."
copy_dir "$SCRIPT_DIR/wallpapers/GridOS-Material-Day"   "$LOCAL_SHARE/wallpapers/GridOS-Material-Day"
copy_dir "$SCRIPT_DIR/wallpapers/GridOS-Material-Night" "$LOCAL_SHARE/wallpapers/GridOS-Material-Night"

# 7. Native Plasma 6 Plasmoids (GRID OS Launcher, Quick Settings Pill, Tote, Desks)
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

# 8. Dynamic Theme Switcher & Shelf Widget CLI (~/.local/bin/gridos-theme-switch, gridos-shelf-toggle)
echo "-> Installing GRID OS CLI tools (~/.local/bin/gridos-theme-switch, gridos-shelf-toggle)..."
run_cmd mkdir -p "$LOCAL_BIN"
run_cmd cp -f "$SCRIPT_DIR/switch-theme.sh" "$LOCAL_BIN/gridos-theme-switch"
run_cmd chmod +x "$LOCAL_BIN/gridos-theme-switch"
if [[ -f "$SCRIPT_DIR/presets/toggle-shelf-widget.sh" ]]; then
    run_cmd cp -f "$SCRIPT_DIR/presets/toggle-shelf-widget.sh" "$LOCAL_BIN/gridos-shelf-toggle"
    run_cmd chmod +x "$LOCAL_BIN/gridos-shelf-toggle"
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

# 11. Konsole Terminal Terminal Color Schemes & Profile
echo "-> Installing Konsole Terminal Terminal Themes..."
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
    run_cmd sudo mkdir -p /usr/share/sddm/themes /etc/sddm.conf.d
    run_cmd sudo rm -rf /usr/share/sddm/themes/GridOS-Material-SDDM
    run_cmd sudo cp -a "$SCRIPT_DIR/sddm/GridOS-Material-SDDM" /usr/share/sddm/themes/GridOS-Material-SDDM
    run_cmd sudo chown -R root:root /usr/share/sddm/themes/GridOS-Material-SDDM
    run_cmd sudo chmod -R a+rX /usr/share/sddm/themes/GridOS-Material-SDDM
    if ! $DRY_RUN; then
        sudo mkdir -p /var/backups
        for stale in /etc/sddm.conf.d/*.bak*; do
            [[ -e "$stale" ]] && sudo mv -f "$stale" "/var/backups/sddm-$(basename "$stale")"
        done
        if [[ -f /etc/sddm.conf.d/kde_settings.conf ]]; then
            if grep -q '^Current=' /etc/sddm.conf.d/kde_settings.conf; then
                sudo sed -i 's/^Current=.*/Current=GridOS-Material-SDDM/' /etc/sddm.conf.d/kde_settings.conf
            elif grep -q '^\[Theme\]' /etc/sddm.conf.d/kde_settings.conf; then
                sudo sed -i '/^\[Theme\]/a Current=GridOS-Material-SDDM' /etc/sddm.conf.d/kde_settings.conf
            else
                printf '\n[Theme]\nCurrent=GridOS-Material-SDDM\n' | sudo tee -a /etc/sddm.conf.d/kde_settings.conf >/dev/null
            fi
        else
            printf '[Theme]\nCurrent=GridOS-Material-SDDM\n' | sudo tee /etc/sddm.conf.d/kde_settings.conf >/dev/null
        fi
    else
        echo "[dry-run] Set Current=GridOS-Material-SDDM in /etc/sddm.conf.d/kde_settings.conf"
    fi
    echo "   SDDM theme installed and activated (Current=GridOS-Material-SDDM)."
fi

# Optional: Apply Light or Dark Global Theme immediately
if [[ -n "$APPLY_MODE" ]]; then
    if [[ "$APPLY_MODE" == "light" ]]; then
        LNF_ID="org.gridos.material.light"
        DECO_NAME="__aurorae__svg__GridOS-Material-Light"
        GTK_CSS="$SCRIPT_DIR/gtk/gridos-material-light.css"
        KV_THEME="GridOS-Material-Light"
    else
        LNF_ID="org.gridos.material.dark"
        DECO_NAME="__aurorae__svg__GridOS-Material-Dark"
        GTK_CSS="$SCRIPT_DIR/gtk/gridos-material-dark.css"
        KV_THEME="GridOS-Material-Dark"
    fi

    echo "-> Applying Global Theme: $LNF_ID (layout=$APPLY_LAYOUT)..."
    if $APPLY_LAYOUT; then
        run_cmd plasma-apply-lookandfeel --apply "$LNF_ID" --resetLayout
    else
        run_cmd plasma-apply-lookandfeel --apply "$LNF_ID"
    fi

    if command -v kwriteconfig6 >/dev/null 2>&1; then
        run_cmd kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library "$AURORAE_LIB"
        run_cmd kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key theme "$DECO_NAME"
        run_cmd kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key ButtonsOnLeft ""
        run_cmd kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key ButtonsOnRight "IAX"
        run_cmd kwriteconfig6 --file kwinrc --group Plugins --key blurEnabled true
    fi

    if ! $DRY_RUN; then
        mkdir -p "$LOCAL_CONFIG/Kvantum"
        printf '[General]\ntheme=%s\n' "$KV_THEME" > "$LOCAL_CONFIG/Kvantum/kvantum.kvconfig"
        printf 'MODE=%s\nACCENT=blue\n' "$APPLY_MODE" > "$LOCAL_CONFIG/gridos-theme-state"
    fi

    if command -v plasma-apply-cursortheme >/dev/null 2>&1; then
        run_cmd plasma-apply-cursortheme GridOS-Cursors || true
    fi

    if $APPLY_GTK; then
        echo "-> Installing optional GTK 3/4 Material polish layer..."
        for ver in gtk-3.0 gtk-4.0; do
            run_cmd mkdir -p "$LOCAL_CONFIG/$ver"
            run_cmd cp -f "$GTK_CSS" "$LOCAL_CONFIG/$ver/gridos-material.css"
            if ! $DRY_RUN; then
                touch "$LOCAL_CONFIG/$ver/gtk.css"
                if ! grep -q "gridos-material.css" "$LOCAL_CONFIG/$ver/gtk.css"; then
                    if [[ -s "$LOCAL_CONFIG/$ver/gtk.css" ]] && [[ "$(tail -c1 "$LOCAL_CONFIG/$ver/gtk.css" | wc -l)" -eq 0 ]]; then
                        printf '\n' >> "$LOCAL_CONFIG/$ver/gtk.css"
                    fi
                    printf "@import 'gridos-material.css';\n" >> "$LOCAL_CONFIG/$ver/gtk.css"
                fi
            fi
        done
    fi

    if ! $DRY_RUN && command -v qdbus6 >/dev/null 2>&1; then
        qdbus6 org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true
    fi

    echo "-> Applied GRID OS Material (${APPLY_MODE^}) successfully!"
fi

# Optional: Apply GRID OS UX preset (shortcuts, Meta launcher, animations, ultrawide tiling, typography)
if $APPLY_UX; then
    echo "-> Applying GRID OS UX Preset..."
    run_cmd bash "$SCRIPT_DIR/presets/apply-gridos-ux.sh"
fi

if [[ -z "$APPLY_MODE" ]]; then
    echo ""
    echo "Installation complete! All components are installed in $LOCAL_SHARE & $LOCAL_CONFIG."
    echo "Quick commands:"
    echo "  ./install.sh --apply-dark --gtk --ux    (Full GRID OS Material Dark + UX preset)"
    echo "  ./install.sh --apply-light --gtk --ux   (Full GRID OS Material Light + UX preset)"
    echo "  gridos-theme-switch --toggle          (Instant Light <-> Dark flip)"
    echo "  gridos-theme-switch --accent sage     (Material You accents: blue|sage|lavender|coral|amber)"
fi
