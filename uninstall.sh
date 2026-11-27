#!/usr/bin/env bash
# Clean uninstaller for GRID OS Material You KDE Plasma 6 Theme Suite

set -euo pipefail

LOCAL_SHARE="${XDG_DATA_HOME:-$HOME/.local/share}"
LOCAL_CONFIG="${XDG_CONFIG_HOME:-$HOME/.config}"
LOCAL_BIN="$HOME/.local/bin"
REMOVE_SDDM=false
RESTORE_BREEZE=false

while [[ $# -gt 0 ]]; do
    case "$1" in
        --sddm)           REMOVE_SDDM=true; shift ;;
        --restore-breeze) RESTORE_BREEZE=true; shift ;;
        *)                echo "Usage: ./uninstall.sh [--restore-breeze] [--sddm]"; exit 1 ;;
    esac
done

echo "Removing GRID OS Material You KDE Plasma 6 Theme Suite..."

if $RESTORE_BREEZE && command -v plasma-apply-lookandfeel >/dev/null 2>&1; then
    plasma-apply-lookandfeel --apply org.kde.breeze.desktop || true
fi

rm -rf \
    "$LOCAL_SHARE"/color-schemes/GridOSMaterial*.colors \
    "$LOCAL_SHARE/plasma/desktoptheme/GridOS-Material-Light" \
    "$LOCAL_SHARE/plasma/desktoptheme/GridOS-Material-Dark" \
    "$LOCAL_SHARE/aurorae/themes/GridOS-Material-Light" \
    "$LOCAL_SHARE/aurorae/themes/GridOS-Material-Dark" \
    "$LOCAL_SHARE/icons/GridOS-Material" \
    "$LOCAL_SHARE/icons/GridOS-Material-Dark" \
    "$LOCAL_SHARE/icons/GridOS-Cursors" \
    "$HOME/.icons/GridOS-Cursors" \
    "$LOCAL_SHARE/wallpapers/GridOS-Material-Day" \
    "$LOCAL_SHARE/wallpapers/GridOS-Material-Night" \
    "$LOCAL_SHARE/plasma/plasmoids/org.gridos.launcher" \
    "$LOCAL_SHARE/plasma/plasmoids/org.gridos.quicksettings" \
    "$LOCAL_SHARE/plasma/plasmoids/org.gridos.tote" \
    "$LOCAL_SHARE/plasma/plasmoids/org.gridos.desks" \
    "$LOCAL_SHARE/plasma/plasmoids/org.gridos.personalize" \
    "$LOCAL_SHARE/applications/gridos-personalize.desktop" \
    "$LOCAL_SHARE/sounds/GridOS-Material" \
    "$LOCAL_SHARE/plasma/look-and-feel/org.gridos.material.light" \
    "$LOCAL_SHARE/plasma/look-and-feel/org.gridos.material.dark" \
    "$LOCAL_SHARE/konsole/GridOS-Terminal-Dark.colorscheme" \
    "$LOCAL_SHARE/konsole/GridOS-Terminal-Light.colorscheme" \
    "$LOCAL_SHARE/konsole/GridOS-Terminal.profile" \
    "$LOCAL_CONFIG"/Kvantum/GridOS-Material-* \
    "$LOCAL_CONFIG/gridos-theme-state" \
    "$LOCAL_BIN/gridos-theme-switch" \
    "$LOCAL_BIN/gridos-shelf-toggle"

for ver in gtk-3.0 gtk-4.0; do
    if [[ -f "$LOCAL_CONFIG/$ver/gtk.css" ]]; then
        sed -i '/gridos-material\.css/d' "$LOCAL_CONFIG/$ver/gtk.css"
    fi
    rm -f "$LOCAL_CONFIG/$ver/gridos-material.css"
done

if $REMOVE_SDDM; then
    sudo rm -rf /usr/share/sddm/themes/GridOS-Material-SDDM
fi

systemctl --user disable --now gridos-theme-day.timer gridos-theme-night.timer 2>/dev/null || true
rm -f "$LOCAL_CONFIG/systemd/user/gridos-theme-"{day,night}.{service,timer}

command -v kbuildsycoca6 >/dev/null 2>&1 && kbuildsycoca6 --noincremental >/dev/null 2>&1 || true
echo "Uninstall complete."
