#!/usr/bin/env bash
# Configure Chromium-based browsers (Google Chrome, Chromium, Brave, Vivaldi, Edge)
# to use KDE Plasma / GRID OS window decorations and live desktop theming.
#
# Usage:
#   ./presets/apply-chromium-gridos.sh [--frame native|csd] [--theme qt|gtk|classic] [--dry-run] [--force]
#
# Notes:
#   - Close the browser before running this script; Chromium overwrites its Preferences
#     JSON file on exit if modified while running.
#   - Alternatively, toggle both options live inside chrome://settings/appearance:
#       1. Theme -> "Use QT" (live KDE colors) or "Use GTK" (GTK3 CSS + Aurorae CSD buttons)
#       2. Right-click empty tab-strip space -> "Use system title bar and borders"

set -euo pipefail

LOCAL_CONFIG="${XDG_CONFIG_HOME:-$HOME/.config}"
BACKUP_DIR="$LOCAL_CONFIG/gridos-chromium-backup-$(date +%Y%m%d-%H%M%S)"
FRAME_MODE="native"
THEME_MODE="qt"
DRY_RUN=false
FORCE=false

usage() {
    cat << 'EOF'
GRID OS Chromium / Google Chrome Integration Helper

Usage:
  ./presets/apply-chromium-gridos.sh [OPTIONS]

Options:
  --frame native|csd        Window frame mode (default: native)
                              native -> Use system title bar and borders (KWin Aurorae)
                              csd    -> Compact browser client-side tab strip
  --theme qt|gtk|classic    Desktop theme bridge (default: qt)
                              qt      -> Follow KDE Plasma GridOSMaterial colors & accents live
                              gtk     -> Follow GTK3 gridos-material.css + exported Aurorae buttons
                              classic -> Keep Chromium built-in theme
  --dry-run                 Show what would be updated without modifying files
  --force                   Apply even if a browser process appears to be running
  -h, --help                Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --frame)
            shift
            [[ $# -gt 0 ]] || { echo "Missing value for --frame" >&2; exit 1; }
            case "${1,,}" in
                native|csd) FRAME_MODE="${1,,}" ;;
                *) echo "Unsupported --frame value: $1 (choose native or csd)" >&2; exit 1 ;;
            esac
            shift ;;
        --theme)
            shift
            [[ $# -gt 0 ]] || { echo "Missing value for --theme" >&2; exit 1; }
            case "${1,,}" in
                qt|gtk|classic) THEME_MODE="${1,,}" ;;
                *) echo "Unsupported --theme value: $1 (choose qt, gtk, or classic)" >&2; exit 1 ;;
            esac
            shift ;;
        --dry-run) DRY_RUN=true; shift ;;
        --force)   FORCE=true; shift ;;
        -h|--help) usage; exit 0 ;;
        *)         echo "Unknown option: $1" >&2; usage; exit 1 ;;
    esac
done

BROWSERS=(
    "Google Chrome|google-chrome|chrome"
    "Chromium|chromium|chromium"
    "Brave|BraveSoftware/Brave-Browser|brave"
    "Vivaldi|vivaldi|vivaldi-bin"
    "Microsoft Edge|microsoft-edge|msedge"
)

FOUND_ANY=false
UPDATED_ANY=false
SKIPPED_RUNNING=false

for entry in "${BROWSERS[@]}"; do
    IFS='|' read -r label rel_dir proc_name <<< "$entry"
    base_dir="$LOCAL_CONFIG/$rel_dir"
    [[ -d "$base_dir" ]] || continue

    mapfile -t pref_files < <(find "$base_dir" -maxdepth 2 \( -path "$base_dir/Default/Preferences" -o -path "$base_dir/Profile */Preferences" \) 2>/dev/null | sort)
    [[ ${#pref_files[@]} -gt 0 ]] || continue
    FOUND_ANY=true

    is_running=false
    if [[ -L "$base_dir/SingletonLock" ]] || pgrep -x "$proc_name" >/dev/null 2>&1; then
        is_running=true
    fi

    if $is_running && ! $FORCE && ! $DRY_RUN; then
        SKIPPED_RUNNING=true
        echo "!! Skipping $label: browser is currently running (Preferences would be overwritten on exit)."
        echo "   Close $label and re-run this script, OR apply live in chrome://settings/appearance:"
        echo "     - Theme -> Use ${THEME_MODE^^}"
        if [[ "$FRAME_MODE" == "native" ]]; then
            echo "     - Right-click tab bar -> enable 'Use system title bar and borders'"
        fi
        continue
    fi

    for pref in "${pref_files[@]}"; do
        prof_name="$(basename "$(dirname "$pref")")"
        if $DRY_RUN; then
            echo "[dry-run] Would update $label ($prof_name): frame=$FRAME_MODE, theme=$THEME_MODE ($pref)"
            continue
        fi

        mkdir -p "$BACKUP_DIR"
        safe_name="${rel_dir//\//_}_${prof_name// /_}_Preferences"
        cp -a "$pref" "$BACKUP_DIR/$safe_name"

        python3 - "$pref" "$FRAME_MODE" "$THEME_MODE" << 'PYEOF'
import json, sys

pref_path, frame_mode, theme_mode = sys.argv[1], sys.argv[2], sys.argv[3]
with open(pref_path, encoding="utf-8") as f:
    data = json.load(f)

browser = data.setdefault("browser", {})
browser["custom_chrome_frame"] = (frame_mode == "csd")

ext_theme = data.setdefault("extensions", {}).setdefault("theme", {})
theme_map = {"classic": 0, "gtk": 1, "qt": 2}
ext_theme["system_theme"] = theme_map[theme_mode]

if theme_mode in ("qt", "gtk"):
    # Match Chromium's own ThemeService::UseSystemTheme() format so the desktop theme activates
    ext_theme["id"] = ""
    b_theme = browser.get("theme")
    if isinstance(b_theme, dict):
        for k in ("user_color2", "color_variant2", "is_grayscale"):
            b_theme.pop(k, None)

with open(pref_path, "w", encoding="utf-8") as f:
    json.dump(data, f, separators=(",", ":"))
PYEOF
        UPDATED_ANY=true
        echo "-> Updated $label ($prof_name): frame=$FRAME_MODE, theme=$THEME_MODE"
    done
done

if ! $FOUND_ANY; then
    echo "No Chromium-based browser profiles found under $LOCAL_CONFIG."
    exit 0
fi

if $UPDATED_ANY; then
    echo "Backups saved to: $BACKUP_DIR"
    echo "Relaunch your browser to see GRID OS KWin window decorations & theme."
elif $SKIPPED_RUNNING; then
    exit 0
fi
