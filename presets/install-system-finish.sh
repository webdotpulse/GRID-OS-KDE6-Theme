#!/usr/bin/env bash
# System-wide finish for GRID OS Material You KDE Plasma 6 Theme Suite
# Intended to be invoked via `pkexec` (native KDE PolicyKit dialog) or `sudo`:
#   Default:            apt packages + SDDM theme + Plymouth boot splash
#   --sddm-only:        only SDDM theme + /etc/sddm.conf.d/ cleanup
#   --sddm-and-plymouth: SDDM theme + GRID OS Plymouth boot splash + GRUB quiet splash

set -euo pipefail
export PATH="/usr/sbin:/sbin:/usr/bin:/bin"

MODE="all"
case "${1:-}" in
    --sddm-only) MODE="sddm" ;;
    --sddm-and-plymouth) MODE="sddm-plymouth" ;;
    ""|--all) MODE="all" ;;
    *)
        echo "Usage: $0 [--all | --sddm-only | --sddm-and-plymouth]" >&2
        exit 2
        ;;
esac

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SDDM_SRC="$SCRIPT_DIR/sddm/GridOS-Material-SDDM"
SDDM_DST="/usr/share/sddm/themes/GridOS-Material-SDDM"
SDDM_CONF="/etc/sddm.conf.d/kde_settings.conf"
PLYMOUTH_SRC="$SCRIPT_DIR/plymouth/gridos-material"
PLYMOUTH_DST="/usr/share/plymouth/themes/gridos-material"
GRUB_DEFAULT_FILE="/etc/default/grub"
BACKUP_DIR="/var/backups"

if [[ "$(id -u)" -ne 0 ]]; then
    echo "This script must be run as root (via pkexec or sudo)." >&2
    exit 1
fi

mkdir -p "$BACKUP_DIR"

if [[ "$MODE" == "all" ]]; then
    echo "-> [1/4] Installing Kvantum Qt6 engine & Roboto fonts via apt..."
    export DEBIAN_FRONTEND=noninteractive
    apt-get update -qq
    apt-get install -y qt-style-kvantum qt6-style-kvantum fonts-roboto
    fc-cache -f >/dev/null 2>&1 || true
else
    echo "-> [1/4] Skipping apt packages (mode: $MODE)."
fi

echo "-> [2/4] Installing GRID OS Material SDDM login theme to $SDDM_DST..."
mkdir -p /usr/share/sddm/themes /etc/sddm.conf.d
rm -rf "$SDDM_DST"
cp -a "$SDDM_SRC" "$SDDM_DST"
chown -R root:root "$SDDM_DST"
chmod -R a+rX "$SDDM_DST"

echo "-> [3/4] Activating GridOS-Material-SDDM in $SDDM_CONF..."
# Relocate any stale backup files OUT of /etc/sddm.conf.d/ so SDDM cannot load them alphabetically!
shopt -s nullglob
for stale in /etc/sddm.conf.d/*.bak*; do
    mv -f "$stale" "$BACKUP_DIR/sddm-$(basename "$stale")"
    echo "   Moved stale override out of /etc/sddm.conf.d/: $(basename "$stale") -> $BACKUP_DIR/"
done
shopt -u nullglob

if [[ -f "$SDDM_CONF" ]]; then
    if [[ ! -f "$BACKUP_DIR/sddm-kde_settings.conf.bak-gridos" ]]; then
        cp -a "$SDDM_CONF" "$BACKUP_DIR/sddm-kde_settings.conf.bak-gridos"
    fi
    if grep -q '^Current=' "$SDDM_CONF"; then
        sed -i 's/^Current=.*/Current=GridOS-Material-SDDM/' "$SDDM_CONF"
    elif grep -q '^\[Theme\]' "$SDDM_CONF"; then
        sed -i '/^\[Theme\]/a Current=GridOS-Material-SDDM' "$SDDM_CONF"
    else
        printf '\n[Theme]\nCurrent=GridOS-Material-SDDM\n' >> "$SDDM_CONF"
    fi
else
    printf '[Theme]\nCurrent=GridOS-Material-SDDM\n' > "$SDDM_CONF"
fi

if [[ "$MODE" != "sddm" && -d "$PLYMOUTH_SRC" && -x /usr/sbin/plymouth-set-default-theme ]]; then
    echo "-> [4/4] Installing GRID OS Material Plymouth boot splash & enabling GRUB splash..."
    mkdir -p /usr/share/plymouth/themes
    rm -rf "$PLYMOUTH_DST"
    cp -a "$PLYMOUTH_SRC" "$PLYMOUTH_DST"
    chown -R root:root "$PLYMOUTH_DST"
    chmod -R a+rX "$PLYMOUTH_DST"

    if [[ -f "$GRUB_DEFAULT_FILE" ]]; then
        if [[ ! -f "$BACKUP_DIR/grub.bak-gridos" ]]; then
            cp -a "$GRUB_DEFAULT_FILE" "$BACKUP_DIR/grub.bak-gridos"
        fi
        if ! grep -Eq '^GRUB_CMDLINE_LINUX_DEFAULT=.*\bsplash\b' "$GRUB_DEFAULT_FILE"; then
            sed -i -E 's/^(GRUB_CMDLINE_LINUX_DEFAULT=")([^"]*)"/\1\2 splash"/' "$GRUB_DEFAULT_FILE"
            sed -i -E 's/^(GRUB_CMDLINE_LINUX_DEFAULT=") /\1/' "$GRUB_DEFAULT_FILE"
        fi
    fi

    # Set Plymouth theme and rebuild initramfs + GRUB config
    /usr/sbin/plymouth-set-default-theme -R gridos-material
    if [[ -x /usr/sbin/update-grub ]]; then
        /usr/sbin/update-grub
    fi
else
    echo "-> [4/4] Skipping Plymouth boot splash (mode: $MODE)."
fi

echo "=== Active /etc/sddm.conf.d/ ==="
ls -la /etc/sddm.conf.d/
echo "=== Active Plymouth theme ==="
/usr/sbin/plymouth-set-default-theme 2>/dev/null || true
echo "SYSTEM_FINISH_ROOT_OK"
