#!/usr/bin/env bash
# GRID OS Material You Dynamic Light/Dark, Live Auto-Accent, GTK/Flatpak & Day/Night Switcher
# Flips Light <-> Dark and swaps Material You accents cleanly WITHOUT resetting
# your Shelf width, pinned apps, or widgets!
#
# Usage:
#   gridos-theme-switch --toggle
#   gridos-theme-switch --light | --dark
#   gridos-theme-switch --accent auto|blue|sage|lavender|coral|amber
#   gridos-theme-switch --enable-live-accent | --disable-live-accent
#   gridos-theme-switch --apply-gtk | --sync-flatpak | --unset-flatpak
#   gridos-theme-switch --enable-schedule [--day 07:30] [--night 19:30]
#   gridos-theme-switch --disable-schedule
#   gridos-theme-switch --status

set -euo pipefail

LOCAL_SHARE="${XDG_DATA_HOME:-$HOME/.local/share}"
LOCAL_CONFIG="${XDG_CONFIG_HOME:-$HOME/.config}"
STATE_FILE="$LOCAL_CONFIG/gridos-theme-state"
SYSTEMD_USER_DIR="$LOCAL_CONFIG/systemd/user"

MODE="dark"
ACCENT="blue"
AUTO_ACCENT="false"
LAST_WALLPAPER=""

if [[ -f "$STATE_FILE" ]]; then
    # shellcheck source=/dev/null
    source "$STATE_FILE" || true
else
    cur_lnf="$(kreadconfig6 --file kdeglobals --group KDE --key LookAndFeelPackage 2>/dev/null || true)"
    if [[ "$cur_lnf" == *"light"* ]]; then
        MODE="light"
    fi
fi

NEW_MODE="$MODE"
NEW_ACCENT="$ACCENT"
NEW_AUTO_ACCENT="${AUTO_ACCENT:-false}"
ACTION_STATUS=false
ACTION_SCHED=""
ACTION_LIVE_ACCENT=""
ACTION_SYNC_WALLPAPER=false
ACTION_APPLY_GTK=false
ACTION_FLATPAK=""
DAY_TIME="07:30"
NIGHT_TIME="19:30"
MODE_CHANGED=false
THEME_CHANGE_REQUESTED=false

usage() {
    cat << 'EOF'
GRID OS Material You Theme Switcher

Usage:
  gridos-theme-switch [OPTIONS]

Options:
  --toggle                 Flip between GRID OS Material Light and Dark
  --light                  Switch to GRID OS Material Light
  --dark                   Switch to GRID OS Material Dark
  --accent <name>          Material You accent: auto | blue | sage | lavender | coral | amber
                           ('auto' extracts dominant hue from wallpaper & enables live sync!)
  --enable-live-accent     Enable systemd user path watcher for live wallpaper-to-accent sync
  --disable-live-accent    Disable live wallpaper-to-accent watcher
  --sync-from-wallpaper    Internal/manual trigger: re-sync accent if desktop wallpaper changed
  --apply-gtk              Enable & regenerate accent-synced GTK 3/4 + Libadwaita CSS (+ Flatpak)
  --sync-flatpak           Grant Flatpak apps read access to GRID OS GTK 3/4, icons, and cursors
  --unset-flatpak          Remove user Flatpak theme overrides
  --enable-schedule        Enable automatic Day/Night systemd user timers (default 07:30 / 19:30)
  --day <HH:MM>            Light-mode schedule time (used with --enable-schedule)
  --night <HH:MM>          Dark-mode schedule time (used with --enable-schedule)
  --disable-schedule       Disable automatic Day/Night systemd user timers
  --status                 Print current mode, accent, live sync, schedule, and Flatpak status
  -h, --help               Show help
EOF
}

if [[ $# -eq 0 ]]; then
    usage
    exit 0
fi

while [[ $# -gt 0 ]]; do
    case "$1" in
        --toggle)
            if [[ "$NEW_MODE" == "dark" ]]; then NEW_MODE="light"; else NEW_MODE="dark"; fi
            MODE_CHANGED=true
            THEME_CHANGE_REQUESTED=true
            shift ;;
        --light)
            [[ "$NEW_MODE" != "light" ]] && MODE_CHANGED=true
            NEW_MODE="light"
            THEME_CHANGE_REQUESTED=true
            shift ;;
        --dark)
            [[ "$NEW_MODE" != "dark" ]] && MODE_CHANGED=true
            NEW_MODE="dark"
            THEME_CHANGE_REQUESTED=true
            shift ;;
        --accent)
            shift
            [[ $# -gt 0 ]] || { echo "Missing accent name" >&2; exit 1; }
            case "${1,,}" in
                auto)
                    NEW_ACCENT="auto"
                    NEW_AUTO_ACCENT="true"
                    ACTION_LIVE_ACCENT="enable"
                    THEME_CHANGE_REQUESTED=true ;;
                blue|sage|lavender|coral|amber)
                    NEW_ACCENT="${1,,}"
                    NEW_AUTO_ACCENT="false"
                    ACTION_LIVE_ACCENT="disable"
                    THEME_CHANGE_REQUESTED=true ;;
                *) echo "Unsupported accent: $1 (choose: auto, blue, sage, lavender, coral, amber)" >&2; exit 1 ;;
            esac
            shift ;;
        --enable-live-accent)  ACTION_LIVE_ACCENT="enable"; NEW_AUTO_ACCENT="true"; shift ;;
        --disable-live-accent) ACTION_LIVE_ACCENT="disable"; NEW_AUTO_ACCENT="false"; shift ;;
        --sync-from-wallpaper) ACTION_SYNC_WALLPAPER=true; shift ;;
        --apply-gtk)           ACTION_APPLY_GTK=true; THEME_CHANGE_REQUESTED=true; shift ;;
        --sync-flatpak)        ACTION_FLATPAK="enable"; shift ;;
        --unset-flatpak)       ACTION_FLATPAK="disable"; shift ;;
        --enable-schedule)     ACTION_SCHED="enable"; shift ;;
        --disable-schedule)    ACTION_SCHED="disable"; shift ;;
        --day)                 shift; DAY_TIME="$1"; shift ;;
        --night)               shift; NIGHT_TIME="$1"; shift ;;
        --status)              ACTION_STATUS=true; shift ;;
        -h|--help)             usage; exit 0 ;;
        *)                     echo "Unknown option: $1" >&2; usage; exit 1 ;;
    esac
done

get_active_wallpaper_path() {
    python3 - "$NEW_MODE" << 'PYEOF'
import glob, os, re, sys

mode = sys.argv[1]
applets = os.path.expanduser("~/.config/plasma-org.kde.plasma.desktop-appletsrc")
img = ""
if os.path.exists(applets):
    txt = open(applets, encoding="utf-8", errors="ignore").read()
    # Prefer the first active Desktop containment Image= key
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
}

detect_wallpaper_accent() {
    local img="${1:-}"
    if [[ -z "$img" ]]; then
        img="$(get_active_wallpaper_path)"
    fi
    python3 - "$img" << 'PYEOF'
import colorsys, os, re, subprocess, sys

img = sys.argv[1] if len(sys.argv) > 1 else ""
if not img or not os.path.isfile(img):
    print("blue")
    raise SystemExit(0)

cmd = None
for bin_name in ("magick", "convert"):
    if subprocess.run(["which", bin_name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0:
        cmd = [bin_name, img, "-resize", "32x32!", "-colorspace", "sRGB", "txt:-"]
        break

if not cmd:
    print("blue")
    raise SystemExit(0)

try:
    out = subprocess.check_output(cmd, text=True, stderr=subprocess.DEVNULL)
except Exception:
    print("blue")
    raise SystemExit(0)

# Score pixels weighted by saturation so muted dark backgrounds don't drown out vibrant accent tones
buckets = {"blue": 0.0, "sage": 0.0, "lavender": 0.0, "coral": 0.0, "amber": 0.0}
for m in re.finditer(r'\((\d+),(\d+),(\d+)', out):
    r, g, b = int(m.group(1)) / 255.0, int(m.group(2)) / 255.0, int(m.group(3)) / 255.0
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    if s < 0.14 or v < 0.12:
        continue
    deg = h * 360.0
    w = (s ** 1.5) * v
    if 175 <= deg < 252:
        buckets["blue"] += w
    elif 78 <= deg < 175:
        buckets["sage"] += w
    elif 252 <= deg < 322:
        buckets["lavender"] += w
    elif deg >= 322 or deg < 22:
        buckets["coral"] += w
    else:
        buckets["amber"] += w

best = max(buckets.items(), key=lambda kv: kv[1])
print(best[0] if best[1] > 0.01 else "blue")
PYEOF
}

install_schedule_units() {
    mkdir -p "$SYSTEMD_USER_DIR"
    local bin_path="$HOME/.local/bin/gridos-theme-switch"

    cat > "$SYSTEMD_USER_DIR/gridos-theme-day.service" << EOF
[Unit]
Description=Switch KDE Plasma to GRID OS Material Light (Day)

[Service]
Type=oneshot
ExecStart=$bin_path --light
EOF

    cat > "$SYSTEMD_USER_DIR/gridos-theme-day.timer" << EOF
[Unit]
Description=Daily GRID OS Material Light Theme Schedule

[Timer]
OnCalendar=*-*-* ${DAY_TIME}:00
Persistent=false

[Install]
WantedBy=timers.target
EOF

    cat > "$SYSTEMD_USER_DIR/gridos-theme-night.service" << EOF
[Unit]
Description=Switch KDE Plasma to GRID OS Material Dark (Night)

[Service]
Type=oneshot
ExecStart=$bin_path --dark
EOF

    cat > "$SYSTEMD_USER_DIR/gridos-theme-night.timer" << EOF
[Unit]
Description=Daily GRID OS Material Dark Theme Schedule

[Timer]
OnCalendar=*-*-* ${NIGHT_TIME}:00
Persistent=false

[Install]
WantedBy=timers.target
EOF
}

install_live_accent_units() {
    mkdir -p "$SYSTEMD_USER_DIR"
    local bin_path="$HOME/.local/bin/gridos-theme-switch"

    cat > "$SYSTEMD_USER_DIR/gridos-wallpaper-watch.service" << EOF
[Unit]
Description=GRID OS Live Wallpaper-to-Accent Material You Sync
StartLimitIntervalSec=5
StartLimitBurst=4

[Service]
Type=oneshot
ExecStartPre=/bin/sleep 0.4
ExecStart=$bin_path --sync-from-wallpaper
EOF

    cat > "$SYSTEMD_USER_DIR/gridos-wallpaper-watch.path" << EOF
[Unit]
Description=Watch KDE Plasma Wallpaper Changes for Live GRID OS Material You Accent Sync

[Path]
PathChanged=%h/.config/plasma-org.kde.plasma.desktop-appletsrc
Unit=gridos-wallpaper-watch.service

[Install]
WantedBy=default.target
EOF
}

save_state() {
    mkdir -p "$LOCAL_CONFIG"
    cat > "$STATE_FILE" << EOF
MODE=${NEW_MODE}
ACCENT=${NEW_ACCENT}
AUTO_ACCENT=${NEW_AUTO_ACCENT}
LAST_WALLPAPER=$(printf '%q' "$LAST_WALLPAPER")
EOF
}

sync_flatpak_bridge() {
    local mode_op="$1"
    if ! command -v flatpak >/dev/null 2>&1; then
        echo "Flatpak not installed; skipping Flatpak bridge."
        return 0
    fi
    if [[ "$mode_op" == "enable" ]]; then
        flatpak override --user \
            --filesystem=xdg-config/gtk-3.0:ro \
            --filesystem=xdg-config/gtk-4.0:ro \
            --filesystem="$LOCAL_SHARE/icons:ro" \
            --filesystem="$HOME/.icons:ro" \
            --env=XCURSOR_THEME=GridOS-Cursors \
            --env=GTK_THEME=Breeze >/dev/null 2>&1 || true
        echo "Enabled Flatpak GRID OS GTK/Icon/Cursor bridge."
    else
        flatpak override --user \
            --nofilesystem=xdg-config/gtk-3.0 \
            --nofilesystem=xdg-config/gtk-4.0 \
            --nofilesystem="$LOCAL_SHARE/icons" \
            --nofilesystem="$HOME/.icons" \
            --unset-env=XCURSOR_THEME \
            --unset-env=GTK_THEME >/dev/null 2>&1 || true
        echo "Disabled Flatpak GRID OS theme overrides."
    fi
}

flatpak_bridge_status() {
    if ! command -v flatpak >/dev/null 2>&1; then
        echo "unavailable"
        return 0
    fi
    if flatpak override --user --show 2>/dev/null | grep -q "xdg-config/gtk-4.0"; then
        echo "enabled"
    else
        echo "disabled"
    fi
}

# Handle systemd Day/Night schedule actions
if [[ "$ACTION_SCHED" == "enable" ]]; then
    install_schedule_units
    systemctl --user daemon-reload >/dev/null 2>&1 || true
    systemctl --user enable --now gridos-theme-day.timer gridos-theme-night.timer >/dev/null 2>&1 || true
    echo "Enabled GRID OS Day/Night schedule: Light at ${DAY_TIME}, Dark at ${NIGHT_TIME}."
elif [[ "$ACTION_SCHED" == "disable" ]]; then
    systemctl --user disable --now gridos-theme-day.timer gridos-theme-night.timer >/dev/null 2>&1 || true
    echo "Disabled GRID OS Day/Night schedule."
fi

# Handle systemd Live Wallpaper-to-Accent watcher actions
if [[ "$ACTION_LIVE_ACCENT" == "enable" ]]; then
    install_live_accent_units
    systemctl --user daemon-reload >/dev/null 2>&1 || true
    systemctl --user enable --now gridos-wallpaper-watch.path >/dev/null 2>&1 || true
    if ! $THEME_CHANGE_REQUESTED; then
        LAST_WALLPAPER="$(get_active_wallpaper_path)"
        NEW_ACCENT="$(detect_wallpaper_accent "$LAST_WALLPAPER")"
        THEME_CHANGE_REQUESTED=true
    fi
elif [[ "$ACTION_LIVE_ACCENT" == "disable" ]]; then
    systemctl --user disable --now gridos-wallpaper-watch.path >/dev/null 2>&1 || true
    if ! $THEME_CHANGE_REQUESTED; then
        save_state
        echo "Disabled live wallpaper-to-accent watcher."
    fi
fi

# Handle Flatpak bridge actions
if [[ -n "$ACTION_FLATPAK" ]]; then
    sync_flatpak_bridge "$ACTION_FLATPAK"
fi

# Handle live wallpaper watcher trigger (zero-loop debounced check)
if $ACTION_SYNC_WALLPAPER; then
    if [[ "${AUTO_ACCENT:-false}" != "true" ]]; then
        exit 0
    fi
    cur_wall="$(get_active_wallpaper_path)"
    if [[ -z "$cur_wall" || "$cur_wall" == "$LAST_WALLPAPER" ]]; then
        exit 0
    fi
    LAST_WALLPAPER="$cur_wall"
    detected="$(detect_wallpaper_accent "$cur_wall")"
    NEW_AUTO_ACCENT="true"
    if [[ "$detected" == "$ACCENT" ]]; then
        NEW_ACCENT="$ACCENT"
        save_state
        exit 0
    fi
    NEW_ACCENT="$detected"
    MODE_CHANGED=false
    THEME_CHANGE_REQUESTED=true
    echo "Wallpaper changed -> auto-synced Material You accent: $NEW_ACCENT"
fi

# Handle --status
if $ACTION_STATUS; then
    sched_state="disabled"
    if systemctl --user is-enabled gridos-theme-day.timer >/dev/null 2>&1; then
        sched_state="enabled"
    fi
    live_state="disabled"
    if systemctl --user is-enabled gridos-wallpaper-watch.path >/dev/null 2>&1 && [[ "${AUTO_ACCENT:-false}" == "true" ]]; then
        live_state="enabled"
    fi
    fp_state="$(flatpak_bridge_status)"
    echo "mode=$MODE accent=$ACCENT auto_accent=${AUTO_ACCENT:-false} schedule=$sched_state live_accent=$live_state flatpak=$fp_state"
    exit 0
fi

if ! $THEME_CHANGE_REQUESTED; then
    exit 0
fi

if [[ "$NEW_ACCENT" == "auto" ]]; then
    LAST_WALLPAPER="$(get_active_wallpaper_path)"
    NEW_ACCENT="$(detect_wallpaper_accent "$LAST_WALLPAPER")"
    echo "Auto-detected Material You accent from wallpaper: $NEW_ACCENT"
elif [[ -z "$LAST_WALLPAPER" ]]; then
    LAST_WALLPAPER="$(get_active_wallpaper_path)"
fi

case "$NEW_ACCENT" in
    blue)
        ACCENT_SUFFIX=""
        L_ACCENT="#1A73E8"; L_HOVER="#1765CC"; L_CONT="#D3E3FD"; L_ON_CONT="#041E49"; L_HDR="#EDF2FA"
        D_ACCENT="#8AB4F8"; D_HOVER="#AECBFA"; D_CONT="#004A77"; D_ON_CONT="#C2E7FF"; D_HDR="#282A2E"
        ;;
    sage)
        ACCENT_SUFFIX="Sage"
        L_ACCENT="#1E8E3E"; L_HOVER="#188038"; L_CONT="#CEEAD6"; L_ON_CONT="#072711"; L_HDR="#EBF5EE"
        D_ACCENT="#81C995"; D_HOVER="#A8DAB5"; D_CONT="#14532D"; D_ON_CONT="#D1FAE5"; D_HDR="#252B27"
        ;;
    lavender)
        ACCENT_SUFFIX="Lavender"
        L_ACCENT="#7B4CE2"; L_HOVER="#683ACC"; L_CONT="#E9DDFF"; L_ON_CONT="#25005A"; L_HDR="#F3EEFC"
        D_ACCENT="#C58AF9"; D_HOVER="#D7AEFB"; D_CONT="#4A2574"; D_ON_CONT="#F0DBFF"; D_HDR="#2A2730"
        ;;
    coral)
        ACCENT_SUFFIX="Coral"
        L_ACCENT="#D93025"; L_HOVER="#C5221F"; L_CONT="#FAD2CF"; L_ON_CONT="#410002"; L_HDR="#FCF0EF"
        D_ACCENT="#F28B82"; D_HOVER="#F6AEA9"; D_CONT="#691F1C"; D_ON_CONT="#FFDAD6"; D_HDR="#2E2627"
        ;;
    amber)
        ACCENT_SUFFIX="Amber"
        L_ACCENT="#C26401"; L_HOVER="#B05A00"; L_CONT="#FEEFC3"; L_ON_CONT="#381E00"; L_HDR="#FDF6E9"
        D_ACCENT="#FDD663"; D_HOVER="#FDE293"; D_CONT="#5F4000"; D_ON_CONT="#FFF0C2"; D_HDR="#2D2A24"
        ;;
esac

if [[ "$NEW_MODE" == "light" ]]; then
    COLOR_SCHEME="GridOSMaterialLight${ACCENT_SUFFIX}"
    PLASMA_THEME="GridOS-Material-Light"
    AURORAE_THEME="__aurorae__svg__GridOS-Material-Light"
    ICON_THEME="GridOS-Material"
    LNF_ID="org.gridos.material.light"
    KONSOLE_SCHEME="GridOS-Terminal-Light"
    KVANTUM_THEME="GridOS-Material-Light${ACCENT_SUFFIX}"
    WALLPAPER_IMG="$LOCAL_SHARE/wallpapers/GridOS-Material-Day/contents/images/3840x2160.png"
    G_BG="#F1F3F4"; G_SURFACE="#FFFFFF"; G_CARD="#FFFFFF"; G_SIDEBAR="#F8F9FA"
    G_FG="#202124"; G_MUTED="#5F6368"; G_BORDER="rgba(60, 64, 67, 0.14)"; G_SHADE="rgba(32, 33, 36, 0.12)"
    G_ACCENT="$L_ACCENT"; G_ACCENT_FG="#FFFFFF"; G_HOVER="$L_HOVER"; G_CONT="$L_CONT"; G_ON_CONT="$L_ON_CONT"; G_HDR="$L_HDR"
else
    COLOR_SCHEME="GridOSMaterialDark${ACCENT_SUFFIX}"
    PLASMA_THEME="GridOS-Material-Dark"
    AURORAE_THEME="__aurorae__svg__GridOS-Material-Dark"
    ICON_THEME="GridOS-Material-Dark"
    LNF_ID="org.gridos.material.dark"
    KONSOLE_SCHEME="GridOS-Terminal-Dark"
    KVANTUM_THEME="GridOS-Material-Dark${ACCENT_SUFFIX}"
    WALLPAPER_IMG="$LOCAL_SHARE/wallpapers/GridOS-Material-Night/contents/images/3840x2160.png"
    G_BG="#202124"; G_SURFACE="#292A2D"; G_CARD="#282A2E"; G_SIDEBAR="#1D1E21"
    G_FG="#E8EAED"; G_MUTED="#9AA0A6"; G_BORDER="rgba(232, 234, 237, 0.14)"; G_SHADE="rgba(0, 0, 0, 0.36)"
    G_ACCENT="$D_ACCENT"; G_ACCENT_FG="#202124"; G_HOVER="$D_HOVER"; G_CONT="$D_CONT"; G_ON_CONT="$D_ON_CONT"; G_HDR="$D_HDR"
fi

AURORAE_LIB="org.kde.kwin.aurorae.v2"
if ! find /usr/lib* -name "org.kde.kwin.aurorae.v2.so" 2>/dev/null | grep -q .; then
    AURORAE_LIB="org.kde.kwin.aurorae"
fi

# Update KWin window decoration BEFORE plasma-apply-colorscheme with --notify
# so kded6's gtkconfig exports matching Dark/Light Aurorae SVGs to GTK CSD apps.
if command -v kwriteconfig6 >/dev/null 2>&1; then
    kwriteconfig6 --notify --file kwinrc --group org.kde.kdecoration2 --key library "$AURORAE_LIB"
    kwriteconfig6 --notify --file kwinrc --group org.kde.kdecoration2 --key theme "$AURORAE_THEME"
    kwriteconfig6 --notify --file kwinrc --group org.kde.kdecoration2 --key ButtonsOnLeft ""
    kwriteconfig6 --notify --file kwinrc --group org.kde.kdecoration2 --key ButtonsOnRight "IAX"
    kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key BorderSize "Tiny"
    kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key BorderSizeAuto "false"
fi

if command -v plasma-apply-colorscheme >/dev/null 2>&1; then
    plasma-apply-colorscheme "$COLOR_SCHEME" >/dev/null 2>&1 || true
fi

if command -v plasma-apply-desktoptheme >/dev/null 2>&1; then
    plasma-apply-desktoptheme "$PLASMA_THEME" >/dev/null 2>&1 || true
fi

if command -v kwriteconfig6 >/dev/null 2>&1; then
    kwriteconfig6 --notify --file kdeglobals --group KDE --key LookAndFeelPackage "$LNF_ID"
    kwriteconfig6 --notify --file kdeglobals --group Icons --key Theme "$ICON_THEME"
    kwriteconfig6 --file ksplashrc --group KSplash --key Engine "KSplashQML"
    kwriteconfig6 --file ksplashrc --group KSplash --key Theme "$LNF_ID"
    if [[ -f "$LOCAL_CONFIG/kdedefaults/ksplashrc" ]]; then
        kwriteconfig6 --file "$LOCAL_CONFIG/kdedefaults/ksplashrc" --group KSplash --key Engine "KSplashQML"
        kwriteconfig6 --file "$LOCAL_CONFIG/kdedefaults/ksplashrc" --group KSplash --key Theme "$LNF_ID"
    fi
fi

CHANGEICONS="$(find /usr/lib* -name 'plasma-changeicons' 2>/dev/null | head -n 1 || true)"
if [[ -n "$CHANGEICONS" && -x "$CHANGEICONS" ]]; then
    "$CHANGEICONS" "$ICON_THEME" >/dev/null 2>&1 || true
fi

if [[ -f "$LOCAL_SHARE/konsole/GridOS-Terminal.profile" ]]; then
    sed -i "s/^ColorScheme=.*/ColorScheme=$KONSOLE_SCHEME/" "$LOCAL_SHARE/konsole/GridOS-Terminal.profile" || true
fi

# Sync optional app themes (Kate/KWrite, LibreOffice, Okular, qBittorrent, Vim, Nano) when installed
if [[ -d "$LOCAL_SHARE/org.kde.syntax-highlighting/themes" ]] && command -v kwriteconfig6 >/dev/null 2>&1; then
    KATE_SFX=""
    [[ -n "$ACCENT_SUFFIX" ]] && KATE_SFX=" (${ACCENT_SUFFIX})"
    KATE_NAME="GRID OS Material ${NEW_MODE^}${KATE_SFX}"
    if [[ -f "$LOCAL_SHARE/org.kde.syntax-highlighting/themes/gridos-material-${NEW_MODE}$([[ "$NEW_ACCENT" != "blue" ]] && echo "-${NEW_ACCENT}").theme" ]]; then
        kwriteconfig6 --file katerc --group "KTextEditor Renderer" --key "Auto Color Theme Selection" false
        kwriteconfig6 --file katerc --group "KTextEditor Renderer" --key "Color Theme" "$KATE_NAME"
        kwriteconfig6 --file kwriterc --group "KTextEditor Renderer" --key "Auto Color Theme Selection" false
        kwriteconfig6 --file kwriterc --group "KTextEditor Renderer" --key "Color Theme" "$KATE_NAME"
    fi
fi

if [[ -x "$HOME/.local/bin/gridos-libreoffice-sync" ]]; then
    python3 "$HOME/.local/bin/gridos-libreoffice-sync" "--$NEW_MODE" >/dev/null 2>&1 || true
fi

if [[ -f "$LOCAL_CONFIG/gridos/okular-sync-enabled" && -x "$HOME/.local/bin/gridos-okular-sync" ]]; then
    bash "$HOME/.local/bin/gridos-okular-sync" "--$NEW_MODE" >/dev/null 2>&1 || true
fi

if [[ -f "$LOCAL_CONFIG/gridos/vim-mode.vim" ]]; then
    printf '" Managed by gridos-theme-switch\nset termguicolors\ncolorscheme gridos-%s\n' "$NEW_MODE" > "$LOCAL_CONFIG/gridos/vim-mode.vim"
fi

if [[ -f "$LOCAL_CONFIG/nano/gridos-${NEW_MODE}.nanorc" ]]; then
    ln -sfn "$LOCAL_CONFIG/nano/gridos-${NEW_MODE}.nanorc" "$LOCAL_CONFIG/nano/gridos-active.nanorc"
fi

if [[ -f "$LOCAL_CONFIG/qBittorrent/qBittorrent.conf" && -d "$LOCAL_CONFIG/qBittorrent/themes/gridos-material-${NEW_MODE}" ]]; then
    sed -i "s|General\\\\CustomUIThemePath=.*gridos-material-.*|General\\\\CustomUIThemePath=$LOCAL_CONFIG/qBittorrent/themes/gridos-material-${NEW_MODE}|" \
        "$LOCAL_CONFIG/qBittorrent/qBittorrent.conf" 2>/dev/null || true
fi

# Sync VS Code, Antigravity IDE & VSCodium theme automatically if currently using a GRID OS theme
IDE_SFX=""
[[ -n "$ACCENT_SUFFIX" ]] && IDE_SFX=" (${ACCENT_SUFFIX})"
IDE_THEME="GRID OS Material ${NEW_MODE^}${IDE_SFX}"
for ide_cfg in "$LOCAL_CONFIG/Code/User/settings.json" "$LOCAL_CONFIG/Antigravity IDE/User/settings.json" "$LOCAL_CONFIG/VSCodium/User/settings.json"; do
    if [[ -f "$ide_cfg" ]] && grep -q '"workbench.colorTheme": *"GRID OS Material ' "$ide_cfg" 2>/dev/null; then
        sed -i -E "s|(\"workbench\.colorTheme\"[[:space:]]*:[[:space:]]*\")GRID OS Material [^\"]*(\")|\1${IDE_THEME}\2|" "$ide_cfg" || true
    fi
done

if [[ -d "$LOCAL_CONFIG/Kvantum/$KVANTUM_THEME" ]]; then
    mkdir -p "$LOCAL_CONFIG/Kvantum"
    cat > "$LOCAL_CONFIG/Kvantum/kvantum.kvconfig" << EOF
[General]
theme=$KVANTUM_THEME
EOF
fi

# Accent-synced GTK 3 / GTK 4 / Libadwaita CSS generation
GTK_CSS_ACTIVE=false
for ver in gtk-3.0 gtk-4.0; do
    if $ACTION_APPLY_GTK || [[ -f "$LOCAL_CONFIG/$ver/gridos-material.css" ]] || grep -q "gridos-material.css" "$LOCAL_CONFIG/$ver/gtk.css" 2>/dev/null; then
        GTK_CSS_ACTIVE=true
        mkdir -p "$LOCAL_CONFIG/$ver"
        cat > "$LOCAL_CONFIG/$ver/gridos-material.css" << EOF
/* GRID OS Material You (${NEW_MODE^} / ${NEW_ACCENT^}) — Generated by gridos-theme-switch */
@define-color accent_bg_color ${G_ACCENT};
@define-color accent_fg_color ${G_ACCENT_FG};
@define-color accent_color ${G_ACCENT};
@define-color window_bg_color ${G_BG};
@define-color window_fg_color ${G_FG};
@define-color view_bg_color ${G_SURFACE};
@define-color view_fg_color ${G_FG};
@define-color card_bg_color ${G_CARD};
@define-color card_fg_color ${G_FG};
@define-color dialog_bg_color ${G_SURFACE};
@define-color dialog_fg_color ${G_FG};
@define-color popover_bg_color ${G_SURFACE};
@define-color popover_fg_color ${G_FG};
@define-color headerbar_bg_color ${G_HDR};
@define-color headerbar_fg_color ${G_FG};
@define-color headerbar_backdrop_color ${G_BG};
@define-color sidebar_bg_color ${G_SIDEBAR};
@define-color sidebar_fg_color ${G_FG};
@define-color shade_color ${G_SHADE};

window, dialog, .background { background-color: ${G_BG}; color: ${G_FG}; }
headerbar, .titlebar { background-color: ${G_HDR}; color: ${G_FG}; border-bottom: 1px solid ${G_BORDER}; box-shadow: none; }
headerbar:backdrop, .titlebar:backdrop { background-color: ${G_BG}; }
headerbar button.titlebutton, .titlebar button.titlebutton { padding: 0; min-width: 28px; min-height: 28px; border-radius: 999px; background-position: center; background-repeat: no-repeat; background-size: 28px 28px; }
button:not(.titlebutton) { border-radius: 999px; padding: 5px 14px; transition: background-color 140ms ease, border-color 140ms ease; }
button.suggested-action { background-color: ${G_ACCENT}; color: ${G_ACCENT_FG}; border-color: ${G_ACCENT}; }
button.suggested-action:hover { background-color: ${G_HOVER}; }
entry, spinbutton, combobox button { border-radius: 12px; border-color: ${G_BORDER}; }
entry:focus, entry:focus-within, spinbutton:focus-within { border-color: ${G_ACCENT}; box-shadow: 0 0 0 2px alpha(${G_ACCENT}, 0.28); }
switch { border-radius: 999px; min-width: 42px; min-height: 22px; }
switch:checked { background-color: ${G_ACCENT}; }
switch slider { border-radius: 999px; }
checkbutton check:checked, radiobutton radio:checked { background-color: ${G_ACCENT}; border-color: ${G_ACCENT}; color: ${G_ACCENT_FG}; }
scale highlight, progressbar progress { background-color: ${G_ACCENT}; border-radius: 999px; }
popover.background, popover > contents { border-radius: 12px; background-color: ${G_SURFACE}; border: 1px solid ${G_BORDER}; }
menu, .context-menu, .csd .menu, popover.menu > contents { border-radius: 8px; background-color: ${G_SURFACE}; border: 1px solid ${G_BORDER}; padding: 3px; }
menu menuitem, .context-menu menuitem, popover.menu modelbutton { min-height: 20px; padding: 2px 8px; border-radius: 5px; }
menu separator, .context-menu separator, popover.menu separator { margin: 2px 4px; }
menubar > menuitem { min-height: 20px; padding: 2px 7px; border-radius: 5px; }
row:selected, treeview.view:selected { background-color: ${G_CONT}; color: ${G_ON_CONT}; border-radius: 10px; }
modelbutton:hover, menuitem:hover { background-color: ${G_CONT}; color: ${G_ON_CONT}; border-radius: 5px; }
notebook > header tab:checked { border-bottom: 2px solid ${G_ACCENT}; color: ${G_ACCENT}; }
scrollbar slider { border-radius: 999px; min-width: 6px; min-height: 6px; }
EOF
        touch "$LOCAL_CONFIG/$ver/gtk.css"
        if ! grep -q "gridos-material.css" "$LOCAL_CONFIG/$ver/gtk.css"; then
            if [[ -s "$LOCAL_CONFIG/$ver/gtk.css" ]] && [[ "$(tail -c1 "$LOCAL_CONFIG/$ver/gtk.css" | wc -l)" -eq 0 ]]; then
                printf '\n' >> "$LOCAL_CONFIG/$ver/gtk.css"
            fi
            printf "@import 'gridos-material.css';\n" >> "$LOCAL_CONFIG/$ver/gtk.css"
        fi
    fi
done

if $ACTION_APPLY_GTK && command -v flatpak >/dev/null 2>&1; then
    sync_flatpak_bridge "enable"
fi

if $MODE_CHANGED && [[ -f "$WALLPAPER_IMG" ]]; then
    LAST_WALLPAPER="$WALLPAPER_IMG"
    if command -v plasma-apply-wallpaperimage >/dev/null 2>&1; then
        plasma-apply-wallpaperimage "$WALLPAPER_IMG" >/dev/null 2>&1 || true
    fi
    if command -v kwriteconfig6 >/dev/null 2>&1; then
        kwriteconfig6 --file kscreenlockerrc --group Greeter --key WallpaperPlugin "org.kde.image"
        kwriteconfig6 --file kscreenlockerrc --group Greeter --group Wallpaper --group org.kde.image --group General --key Image "file://$WALLPAPER_IMG"
    fi
fi

if command -v qdbus6 >/dev/null 2>&1; then
    qdbus6 org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true
    # Reload kded6 gtkconfig so GTK 3/4 CSD window-button SVGs always match the active Dark/Light Aurorae theme
    if $GTK_CSS_ACTIVE || $MODE_CHANGED; then
        qdbus6 org.kde.kded6 /kded unloadModule gtkconfig >/dev/null 2>&1 || true
        qdbus6 org.kde.kded6 /kded loadModule gtkconfig >/dev/null 2>&1 || true
        if [[ -d "$LOCAL_CONFIG/gtk-3.0/assets" && -d "$LOCAL_CONFIG/gtk-4.0" ]]; then
            sleep 0.3
            mkdir -p "$LOCAL_CONFIG/gtk-4.0/assets"
            cp -f "$LOCAL_CONFIG/gtk-3.0/assets/"*.svg "$LOCAL_CONFIG/gtk-4.0/assets/" 2>/dev/null || true
        fi
    fi
fi

save_state

echo "Switched GRID OS theme -> mode=${NEW_MODE}, accent=${NEW_ACCENT}, auto=${NEW_AUTO_ACCENT} (${COLOR_SCHEME})"
