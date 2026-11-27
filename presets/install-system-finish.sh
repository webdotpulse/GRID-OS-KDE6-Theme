#!/usr/bin/env bash
# System-wide finish for GRID OS Material You KDE Plasma 6 Theme Suite
# Multi-distro auto-detection: Debian/Ubuntu (apt), Arch/CachyOS/EndeavourOS (pacman),
# Fedora/Nobara (dnf), and openSUSE (zypper).
#
# Intended to be invoked via `pkexec` (native KDE PolicyKit dialog) or `sudo`:
#   --all                Packages + SDDM + Plymouth + GRUB2 theme (default)
#   --full-boot          SDDM + Plymouth + GRUB2 theme (skip distro packages)
#   --sddm-and-plymouth  SDDM + Plymouth boot splash
#   --sddm-only          SDDM theme + /etc/sddm.conf.d/ cleanup only
#   --grub-only          GRUB2 bootloader theme only

set -euo pipefail
export PATH="/usr/sbin:/sbin:/usr/bin:/bin"

MODE="all"
case "${1:-}" in
    --sddm-only)         MODE="sddm" ;;
    --sddm-and-plymouth) MODE="sddm-plymouth" ;;
    --grub-only)         MODE="grub" ;;
    --full-boot)         MODE="full-boot" ;;
    ""|--all)            MODE="all" ;;
    *)
        echo "Usage: $0 [--all | --full-boot | --sddm-and-plymouth | --sddm-only | --grub-only]" >&2
        exit 2
        ;;
esac

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SDDM_SRC="$SCRIPT_DIR/sddm/GridOS-Material-SDDM"
SDDM_DST="/usr/share/sddm/themes/GridOS-Material-SDDM"
SDDM_CONF="/etc/sddm.conf.d/kde_settings.conf"
PLYMOUTH_SRC="$SCRIPT_DIR/plymouth/gridos-material"
PLYMOUTH_DST="/usr/share/plymouth/themes/gridos-material"
GRUB_SRC="$SCRIPT_DIR/grub/gridos-material"
GRUB_DEFAULT_FILE="/etc/default/grub"
BACKUP_DIR="/var/backups"

if [[ "$(id -u)" -ne 0 ]]; then
    echo "This script must be run as root (via pkexec or sudo)." >&2
    exit 1
fi

mkdir -p "$BACKUP_DIR"

install_distro_packages() {
    if command -v apt-get >/dev/null 2>&1; then
        echo "-> [1/5] Detected Debian/Ubuntu (apt) — installing Kvantum Qt6 & Roboto..."
        export DEBIAN_FRONTEND=noninteractive
        apt-get update -qq
        apt-get install -y qt-style-kvantum qt6-style-kvantum fonts-roboto
    elif command -v pacman >/dev/null 2>&1; then
        echo "-> [1/5] Detected Arch-based distro (pacman) — installing Kvantum & Roboto..."
        pacman -Sy --needed --noconfirm kvantum ttf-roboto || pacman -Sy --needed --noconfirm kvantum
    elif command -v dnf >/dev/null 2>&1; then
        echo "-> [1/5] Detected Fedora/RHEL-based distro (dnf) — installing Kvantum & Roboto..."
        dnf install -y kvantum 'font(roboto)' || dnf install -y kvantum
    elif command -v zypper >/dev/null 2>&1; then
        echo "-> [1/5] Detected openSUSE (zypper) — installing Kvantum & Roboto..."
        zypper --non-interactive install --no-recommends kvantum-qt6 kvantum-manager roboto-fonts || zypper --non-interactive install kvantum-qt6
    else
        echo "-> [1/5] Unknown package manager; please install Kvantum Qt6 and Roboto font manually."
    fi
    command -v fc-cache >/dev/null 2>&1 && fc-cache -f >/dev/null 2>&1 || true
}

rebuild_grub_config() {
    if command -v update-grub >/dev/null 2>&1; then
        update-grub
    elif command -v grub-mkconfig >/dev/null 2>&1 && [[ -d /boot/grub ]]; then
        grub-mkconfig -o /boot/grub/grub.cfg
    elif command -v grub2-mkconfig >/dev/null 2>&1 && [[ -d /boot/grub2 ]]; then
        grub2-mkconfig -o /boot/grub2/grub.cfg
    fi
}

if [[ "$MODE" == "all" ]]; then
    install_distro_packages
else
    echo "-> [1/5] Skipping distro packages (mode: $MODE)."
fi

# 2 & 3: SDDM Login Screen
if [[ "$MODE" != "grub" ]]; then
    echo "-> [2/5] Installing GRID OS Material SDDM login theme to $SDDM_DST..."
    mkdir -p /usr/share/sddm/themes /etc/sddm.conf.d
    rm -rf "$SDDM_DST"
    cp -a "$SDDM_SRC" "$SDDM_DST"
    chown -R root:root "$SDDM_DST"
    chmod -R a+rX "$SDDM_DST"

    echo "-> [3/5] Activating GridOS-Material-SDDM in $SDDM_CONF..."
    # Relocate any stale backup files OUT of /etc/sddm.conf.d/ so SDDM cannot load them alphabetically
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
else
    echo "-> [2-3/5] Skipping SDDM (mode: $MODE)."
fi

GRUB_NEEDS_UPDATE=false

# 4: Plymouth Boot Splash
PLYMOUTH_BIN="$(command -v plymouth-set-default-theme || true)"
if [[ "$MODE" != "sddm" && "$MODE" != "grub" && -d "$PLYMOUTH_SRC" && -n "$PLYMOUTH_BIN" ]]; then
    echo "-> [4/5] Installing GRID OS Material Plymouth boot splash..."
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
            GRUB_NEEDS_UPDATE=true
        fi
    fi

    if ! "$PLYMOUTH_BIN" -R gridos-material; then
        "$PLYMOUTH_BIN" gridos-material || true
        if command -v mkinitcpio >/dev/null 2>&1; then
            mkinitcpio -P
        elif command -v dracut >/dev/null 2>&1; then
            dracut --regenerate-all --force
        elif command -v update-initramfs >/dev/null 2>&1; then
            update-initramfs -u -k all
        fi
    fi
else
    echo "-> [4/5] Skipping Plymouth boot splash (mode: $MODE)."
fi

# 5: GRUB2 Material You Bootloader Theme
if [[ ("$MODE" == "all" || "$MODE" == "full-boot" || "$MODE" == "grub") && -d "$GRUB_SRC" && -f "$GRUB_DEFAULT_FILE" ]]; then
    GRUB_BOOT_DIR="/boot/grub"
    [[ -d /boot/grub2 && ! -d /boot/grub ]] && GRUB_BOOT_DIR="/boot/grub2"
    GRUB_DST="$GRUB_BOOT_DIR/themes/gridos-material"

    echo "-> [5/5] Installing GRID OS Material GRUB2 bootloader theme to $GRUB_DST..."
    mkdir -p "$GRUB_BOOT_DIR/themes"
    rm -rf "$GRUB_DST"
    cp -a "$GRUB_SRC" "$GRUB_DST"
    chown -R root:root "$GRUB_DST"
    chmod -R a+rX "$GRUB_DST"

    if [[ ! -f "$BACKUP_DIR/grub.bak-gridos" ]]; then
        cp -a "$GRUB_DEFAULT_FILE" "$BACKUP_DIR/grub.bak-gridos"
    fi

    if grep -Eq '^#?GRUB_THEME=' "$GRUB_DEFAULT_FILE"; then
        sed -i -E "s|^#?GRUB_THEME=.*|GRUB_THEME=\"$GRUB_DST/theme.txt\"|" "$GRUB_DEFAULT_FILE"
    else
        printf '\nGRUB_THEME="%s/theme.txt"\n' "$GRUB_DST" >> "$GRUB_DEFAULT_FILE"
    fi

    # Ensure gfxterm is enabled so GRUB renders the graphical theme
    if grep -Eq '^GRUB_TERMINAL=' "$GRUB_DEFAULT_FILE"; then
        sed -i -E 's|^GRUB_TERMINAL=.*|#GRUB_TERMINAL=console|' "$GRUB_DEFAULT_FILE"
    fi
    GRUB_NEEDS_UPDATE=true
else
    echo "-> [5/5] Skipping GRUB2 theme (mode: $MODE)."
fi

if $GRUB_NEEDS_UPDATE; then
    echo "-> Regenerating GRUB configuration..."
    rebuild_grub_config
fi

echo "=== Active /etc/sddm.conf.d/ ==="
ls -la /etc/sddm.conf.d/ 2>/dev/null || true
echo "=== Active Plymouth theme ==="
[[ -n "$PLYMOUTH_BIN" ]] && "$PLYMOUTH_BIN" 2>/dev/null || true
echo "=== Active GRUB_THEME ==="
grep -E '^GRUB_THEME=' "$GRUB_DEFAULT_FILE" 2>/dev/null || echo "(default)"
echo "SYSTEM_FINISH_ROOT_OK"
