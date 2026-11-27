#!/usr/bin/env bash
# GRID OS Material You Dynamic Light/Dark, Auto-Accent & Day/Night Switcher for KDE Plasma 6
# Flips Light <-> Dark and swaps Material You accents cleanly WITHOUT resetting
# your Shelf width, pinned apps, or widgets!
#
# Usage:
#   gridos-theme-switch --toggle
#   gridos-theme-switch --light | --dark
#   gridos-theme-switch --accent auto|blue|sage|lavender|coral|amber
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
ACTION_STATUS=false
ACTION_SCHED=""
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
  --toggle               Flip between GRID OS Material Light and Dark
  --light                Switch to GRID OS Material Light
  --dark                 Switch to GRID OS Material Dark
  --accent <name>        Material You accent: auto | blue | sage | lavender | coral | amber
                         ('auto' extracts the dominant hue from your active desktop wallpaper!)
  --enable-schedule      Enable automatic Day/Night systemd user timers (default 07:30 / 19:30)
  --day <HH:MM>          Light-mode schedule time (used with --enable-schedule)
  --night <HH:MM>        Dark-mode schedule time (used with --enable-schedule)
  --disable-schedule     Disable automatic Day/Night systemd user timers
  --status               Print current mode, accent, and Day/Night schedule status
  -h, --help             Show help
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
                auto|blue|sage|lavender|coral|amber) NEW_ACCENT="${1,,}"; THEME_CHANGE_REQUESTED=true ;;
                *) echo "Unsupported accent: $1 (choose: auto, blue, sage, lavender, coral, amber)" >&2; exit 1 ;;
            esac
            shift ;;
        --enable-schedule)  ACTION_SCHED="enable"; shift ;;
        --disable-schedule) ACTION_SCHED="disable"; shift ;;
        --day)              shift; DAY_TIME="$1"; shift ;;
        --night)            shift; NIGHT_TIME="$1"; shift ;;
        --status)           ACTION_STATUS=true; shift ;;
        -h|--help)          usage; exit 0 ;;
        *)                  echo "Unknown option: $1" >&2; usage; exit 1 ;;
    esac
done

detect_wallpaper_accent() {
    python3 - "$NEW_MODE" << 'PYEOF'
import colorsys, glob, os, re, subprocess, sys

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

if not img:
    print("blue")
    raise SystemExit(0)

# Extract average vibrant color via ImageMagick (convert/magick) to 32x32 RGB txt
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

if [[ "$ACTION_SCHED" == "enable" ]]; then
    install_schedule_units
    systemctl --user daemon-reload
    systemctl --user enable --now gridos-theme-day.timer gridos-theme-night.timer
    echo "Enabled GRID OS Day/Night schedule: Light at ${DAY_TIME}, Dark at ${NIGHT_TIME}."
elif [[ "$ACTION_SCHED" == "disable" ]]; then
    systemctl --user disable --now gridos-theme-day.timer gridos-theme-night.timer 2>/dev/null || true
    echo "Disabled GRID OS Day/Night schedule."
fi

if $ACTION_STATUS; then
    sched_state="disabled"
    if systemctl --user is-enabled gridos-theme-day.timer >/dev/null 2>&1; then
        sched_state="enabled"
    fi
    echo "mode=$MODE accent=$ACCENT schedule=$sched_state"
    exit 0
fi

if ! $THEME_CHANGE_REQUESTED; then
    exit 0
fi

if [[ "$NEW_ACCENT" == "auto" ]]; then
    NEW_ACCENT="$(detect_wallpaper_accent)"
    echo "Auto-detected Material You accent from wallpaper: $NEW_ACCENT"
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
    G_BG="#F1F3F4"; G_SURFACE="#FFFFFF"; G_FG="#202124"; G_MUTED="#5F6368"; G_BORDER="rgba(60, 64, 67, 0.14)"
    G_ACCENT="$L_ACCENT"; G_HOVER="$L_HOVER"; G_CONT="$L_CONT"; G_ON_CONT="$L_ON_CONT"; G_HDR="$L_HDR"
else
    COLOR_SCHEME="GridOSMaterialDark${ACCENT_SUFFIX}"
    PLASMA_THEME="GridOS-Material-Dark"
    AURORAE_THEME="__aurorae__svg__GridOS-Material-Dark"
    ICON_THEME="GridOS-Material-Dark"
    LNF_ID="org.gridos.material.dark"
    KONSOLE_SCHEME="GridOS-Terminal-Dark"
    KVANTUM_THEME="GridOS-Material-Dark${ACCENT_SUFFIX}"
    WALLPAPER_IMG="$LOCAL_SHARE/wallpapers/GridOS-Material-Night/contents/images/3840x2160.png"
    G_BG="#202124"; G_SURFACE="#292A2D"; G_FG="#E8EAED"; G_MUTED="#9AA0A6"; G_BORDER="rgba(232, 234, 237, 0.14)"
    G_ACCENT="$D_ACCENT"; G_HOVER="$D_HOVER"; G_CONT="$D_CONT"; G_ON_CONT="$D_ON_CONT"; G_HDR="$D_HDR"
fi

AURORAE_LIB="org.kde.kwin.aurorae.v2"
if ! find /usr/lib* -name "org.kde.kwin.aurorae.v2.so" 2>/dev/null | grep -q .; then
    AURORAE_LIB="org.kde.kwin.aurorae"
fi

if command -v plasma-apply-colorscheme >/dev/null 2>&1; then
    plasma-apply-colorscheme "$COLOR_SCHEME" >/dev/null 2>&1 || true
fi

if command -v plasma-apply-desktoptheme >/dev/null 2>&1; then
    plasma-apply-desktoptheme "$PLASMA_THEME" >/dev/null 2>&1 || true
fi

if command -v kwriteconfig6 >/dev/null 2>&1; then
    kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library "$AURORAE_LIB"
    kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key theme "$AURORAE_THEME"
    kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key ButtonsOnLeft ""
    kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key ButtonsOnRight "IAX"
    kwriteconfig6 --file kdeglobals --group KDE --key LookAndFeelPackage "$LNF_ID"
    kwriteconfig6 --file kdeglobals --group Icons --key Theme "$ICON_THEME"
    kwriteconfig6 --file ksplashrc --group KSplash --key Engine "KSplashQML"
    kwriteconfig6 --file ksplashrc --group KSplash --key Theme "$LNF_ID"
fi

CHANGEICONS="$(find /usr/lib* -name 'plasma-changeicons' 2>/dev/null | head -n 1 || true)"
if [[ -n "$CHANGEICONS" && -x "$CHANGEICONS" ]]; then
    "$CHANGEICONS" "$ICON_THEME" >/dev/null 2>&1 || true
fi

if [[ -f "$LOCAL_SHARE/konsole/GridOS-Terminal.profile" ]]; then
    sed -i "s/^ColorScheme=.*/ColorScheme=$KONSOLE_SCHEME/" "$LOCAL_SHARE/konsole/GridOS-Terminal.profile" || true
fi

if [[ -d "$LOCAL_CONFIG/Kvantum/$KVANTUM_THEME" ]]; then
    mkdir -p "$LOCAL_CONFIG/Kvantum"
    cat > "$LOCAL_CONFIG/Kvantum/kvantum.kvconfig" << EOF
[General]
theme=$KVANTUM_THEME
EOF
fi

for ver in gtk-3.0 gtk-4.0; do
    if [[ -f "$LOCAL_CONFIG/$ver/gridos-material.css" ]] || grep -q "gridos-material.css" "$LOCAL_CONFIG/$ver/gtk.css" 2>/dev/null; then
        mkdir -p "$LOCAL_CONFIG/$ver"
        cat > "$LOCAL_CONFIG/$ver/gridos-material.css" << EOF
/* GRID OS Material You (${NEW_MODE^} / ${NEW_ACCENT^}) — Generated by gridos-theme-switch */
@define-color accent_bg_color ${G_ACCENT};
@define-color accent_color ${G_ACCENT};
@define-color window_bg_color ${G_BG};
@define-color window_fg_color ${G_FG};
@define-color view_bg_color ${G_SURFACE};
@define-color view_fg_color ${G_FG};
@define-color headerbar_bg_color ${G_HDR};
@define-color headerbar_fg_color ${G_FG};

headerbar { background-color: ${G_HDR}; color: ${G_FG}; border-bottom: 1px solid ${G_BORDER}; box-shadow: none; }
button { border-radius: 999px; padding: 5px 14px; transition: background-color 140ms ease, border-color 140ms ease; }
button.suggested-action { background-color: ${G_ACCENT}; color: $( [[ "$NEW_MODE" == "dark" ]] && echo "#202124" || echo "#FFFFFF" ); border-color: ${G_ACCENT}; }
button.suggested-action:hover { background-color: ${G_HOVER}; }
entry, spinbutton, combobox button { border-radius: 12px; border-color: ${G_BORDER}; }
entry:focus, entry:focus-within { border-color: ${G_ACCENT}; box-shadow: 0 0 0 2px alpha(${G_ACCENT}, 0.28); }
switch { border-radius: 999px; min-width: 42px; min-height: 22px; }
switch:checked { background-color: ${G_ACCENT}; }
switch slider { border-radius: 999px; }
popover.background, popover > contents, menu, .csd .menu { border-radius: 16px; background-color: ${G_SURFACE}; border: 1px solid ${G_BORDER}; }
row:selected, modelbutton:hover, menuitem:hover { background-color: ${G_CONT}; color: ${G_ON_CONT}; border-radius: 10px; }
scrollbar slider { border-radius: 999px; min-width: 6px; min-height: 6px; }
EOF
    fi
done

if $MODE_CHANGED && [[ -f "$WALLPAPER_IMG" ]]; then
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
fi

mkdir -p "$LOCAL_CONFIG"
cat > "$STATE_FILE" << EOF
MODE=${NEW_MODE}
ACCENT=${NEW_ACCENT}
EOF

echo "Switched GRID OS theme -> mode=${NEW_MODE}, accent=${NEW_ACCENT} (${COLOR_SCHEME})"
