#!/usr/bin/env bash
# Sync current desktop wallpaper, Light/Dark mode, and Material You accent to SDDM (GridOS-Material-SDDM).
# Can be invoked directly by an unprivileged user (uses pkexec) or as root (sudo).

set -euo pipefail

LOCAL_CONFIG="${XDG_CONFIG_HOME:-$HOME/.config}"
LOCAL_SHARE="${XDG_DATA_HOME:-$HOME/.local/share}"
STATE_FILE="$LOCAL_CONFIG/gridos-theme-state"
SDDM_DIR="/usr/share/sddm/themes/GridOS-Material-SDDM"

MODE="dark"
ACCENT="blue"
if [[ -f "$STATE_FILE" ]]; then
    # shellcheck source=/dev/null
    source "$STATE_FILE" || true
fi

WALLPAPER="$(python3 - "$MODE" << 'PYEOF'
import glob, os, re, sys

mode = sys.argv[1]
applets = os.path.expanduser("~/.config/plasma-org.kde.plasma.desktop-appletsrc")
img = ""
if os.path.exists(applets):
    txt = open(applets, encoding="utf-8", errors="ignore").read()
    m = re.search(r'^\s*Image=(.+)$', txt, flags=re.MULTILINE)
    if m:
        cand = m.group(1).strip()
        if cand.startswith("file://"):
            cand = cand[7:]
        if os.path.isdir(cand):
            sub = "contents/images_dark/*" if mode == "dark" else "contents/images/*"
            files = sorted(glob.glob(os.path.join(cand, sub))) or sorted(glob.glob(os.path.join(cand, "contents/images/*")))
            if files:
                img = files[-1]
        elif os.path.isfile(cand):
            img = cand

if not img or not os.path.isfile(img):
    fallback = os.path.expanduser(
        "~/.local/share/wallpapers/GridOS-Material-Night/contents/images/3840x2160.png"
        if mode == "dark"
        else "~/.local/share/wallpapers/GridOS-Material-Day/contents/images/3840x2160.png"
    )
    if os.path.isfile(fallback):
        img = fallback
print(img)
PYEOF
)"

if [[ -z "$WALLPAPER" || ! -f "$WALLPAPER" ]]; then
    echo "Could not resolve an active desktop wallpaper image." >&2
    exit 1
fi

case "$ACCENT" in
    sage)     ACC_HEX="#81c995" ;;
    lavender) ACC_HEX="#c58af9" ;;
    coral)    ACC_HEX="#f28b82" ;;
    amber)    ACC_HEX="#fdd663" ;;
    *)        ACC_HEX="#8ab4f8" ;;
esac

if [[ "$MODE" == "light" ]]; then
    SURF_HEX="#f1f3f4"
else
    SURF_HEX="#202124"
fi
# Keep frosted glass text crisp & legible over any blurred desktop wallpaper
TXT_HEX="#e8eaed"

EXT="${WALLPAPER##*.}"
EXT="${EXT,,}"
[[ "$EXT" == "png" || "$EXT" == "jpg" || "$EXT" == "jpeg" || "$EXT" == "webp" ]] || EXT="png"
BG_NAME="background.${EXT}"

TMP_HELPER="$(mktemp /tmp/gridos-sync-sddm.XXXXXX.sh)"
trap 'rm -f "$TMP_HELPER"' EXIT

cat > "$TMP_HELPER" << EOF
#!/usr/bin/env bash
set -euo pipefail
SDDM_DIR="$SDDM_DIR"
if [[ ! -d "\$SDDM_DIR" ]]; then
    echo "SDDM theme directory not found: \$SDDM_DIR" >&2
    exit 1
fi
rm -f "\$SDDM_DIR"/background.{png,jpg,jpeg,webp}
cp -f $(printf '%q' "$WALLPAPER") "\$SDDM_DIR/$BG_NAME"
chmod 644 "\$SDDM_DIR/$BG_NAME"
cat > "\$SDDM_DIR/theme.conf" << 'CONF'
[General]
background=$BG_NAME
type=image
displayFont=Roboto
accentColor=$ACC_HEX
surfaceColor=$SURF_HEX
textColor=$TXT_HEX
clockFormat=HH:mm
dateFormat=ddd, MMM d
CONF
chmod 644 "\$SDDM_DIR/theme.conf"
chown -R root:root "\$SDDM_DIR/$BG_NAME" "\$SDDM_DIR/theme.conf"
echo "Synced SDDM login screen -> mode=$MODE accent=$ACCENT bg=$BG_NAME"
EOF
chmod 755 "$TMP_HELPER"

if [[ "$(id -u)" -eq 0 ]]; then
    bash "$TMP_HELPER"
elif command -v pkexec >/dev/null 2>&1; then
    pkexec bash "$TMP_HELPER"
elif command -v sudo >/dev/null 2>&1; then
    sudo bash "$TMP_HELPER"
else
    echo "Neither pkexec nor sudo is available to update $SDDM_DIR." >&2
    exit 1
fi
