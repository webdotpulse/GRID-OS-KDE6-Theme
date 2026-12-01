#!/usr/bin/env bash
# Install & activate GRID OS Material You application themes across installed apps:
#   - Kate / KWrite (10 Light/Dark x 5-accent KSyntaxHighlighting themes)
#   - VS Code & Antigravity IDE (10 Material You themes)
#   - Thunderbird (auto Light/Dark userChrome.css + userContent.css)
#   - qBittorrent v5+ (Light & Dark folder themes)
#   - LibreOffice (Dark & Light Application Color Schemes)
#   - Okular (Dark Reading Mode matching #202124 / #e8eaed)
#   - Telegram Desktop (10 .tdesktop-theme bundles staged in ~/.local/share/gridos/telegram-themes/)
#   - Bash Prompt (PS1) + LS_COLORS, Vim (Dark/Light), Nano (Dark/Light)
#
# Creates a timestamped backup of any touched user config files before editing.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LOCAL_SHARE="${XDG_DATA_HOME:-$HOME/.local/share}"
LOCAL_CONFIG="${XDG_CONFIG_HOME:-$HOME/.config}"
LOCAL_BIN="$HOME/.local/bin"
STATE_FILE="$LOCAL_CONFIG/gridos-theme-state"
BACKUP_DIR="$LOCAL_CONFIG/gridos-apps-backup-$(date +%Y%m%d-%H%M%S)"

MODE="dark"
ACCENT="blue"
if [[ -f "$STATE_FILE" ]]; then
    # shellcheck source=/dev/null
    source "$STATE_FILE" || true
fi

mkdir -p "$BACKUP_DIR" "$LOCAL_CONFIG/gridos" "$LOCAL_BIN"
for cfg in "$HOME/.bashrc" "$HOME/.vimrc" "$HOME/.nanorc" "$LOCAL_CONFIG/katerc" "$LOCAL_CONFIG/okularpartrc" "$LOCAL_CONFIG/qBittorrent/qBittorrent.conf" "$LOCAL_CONFIG/Code/User/settings.json" "$LOCAL_CONFIG/Antigravity IDE/User/settings.json" "$LOCAL_CONFIG/VSCodium/User/settings.json"; do
    [[ -f "$cfg" ]] && cp -a "$cfg" "$BACKUP_DIR/$(basename "$(dirname "$cfg")")-$(basename "$cfg")"
done

echo "================================================================"
echo "  Installing GRID OS Material You App Themes (mode=$MODE, accent=$ACCENT)"
echo "  Backups saved to: $BACKUP_DIR"
echo "================================================================"

# 1. Kate & KWrite (10 KSyntaxHighlighting themes)
if [[ -d "$SCRIPT_DIR/extras/kate" ]]; then
    echo "-> [1/8] Installing Kate & KWrite syntax themes (10 variants)..."
    mkdir -p "$LOCAL_SHARE/org.kde.syntax-highlighting/themes"
    cp -f "$SCRIPT_DIR"/extras/kate/*.theme "$LOCAL_SHARE/org.kde.syntax-highlighting/themes/"
    case "$ACCENT" in
        sage)     K_SFX=" (Sage)" ;;
        lavender) K_SFX=" (Lavender)" ;;
        coral)    K_SFX=" (Coral)" ;;
        amber)    K_SFX=" (Amber)" ;;
        *)        K_SFX="" ;;
    esac
    KATE_THEME="GRID OS Material ${MODE^}${K_SFX}"
    if command -v kwriteconfig6 >/dev/null 2>&1; then
        kwriteconfig6 --file katerc --group "KTextEditor Renderer" --key "Auto Color Theme Selection" false
        kwriteconfig6 --file katerc --group "KTextEditor Renderer" --key "Color Theme" "$KATE_THEME"
        kwriteconfig6 --file kwriterc --group "KTextEditor Renderer" --key "Auto Color Theme Selection" false
        kwriteconfig6 --file kwriterc --group "KTextEditor Renderer" --key "Color Theme" "$KATE_THEME"
    fi
fi

# 2. VS Code, Antigravity IDE & VSCodium (10 Material You themes + active colorTheme + native KWin titlebar)
if [[ -d "$SCRIPT_DIR/extras/vscode" ]]; then
    case "$ACCENT" in
        sage)     IDE_SFX=" (Sage)" ;;
        lavender) IDE_SFX=" (Lavender)" ;;
        coral)    IDE_SFX=" (Coral)" ;;
        amber)    IDE_SFX=" (Amber)" ;;
        *)        IDE_SFX="" ;;
    esac
    IDE_THEME="GRID OS Material ${MODE^}${IDE_SFX}"
    for ide_ext in "$HOME/.vscode/extensions" "$HOME/.antigravity-ide/extensions" "$HOME/.vscode-oss/extensions"; do
        if [[ -d "$(dirname "$ide_ext")" ]]; then
            echo "-> [2/8] Installing IDE theme extension into $ide_ext/gridos-material-theme..."
            mkdir -p "$ide_ext/gridos-material-theme"
            cp -a "$SCRIPT_DIR/extras/vscode/." "$ide_ext/gridos-material-theme/"
        fi
    done
    for ide_cfg in "$LOCAL_CONFIG/Code/User/settings.json" "$LOCAL_CONFIG/Antigravity IDE/User/settings.json" "$LOCAL_CONFIG/VSCodium/User/settings.json"; do
        if [[ -f "$ide_cfg" ]]; then
            python3 - "$ide_cfg" "$IDE_THEME" << 'PYEOF'
import re, sys

path, theme = sys.argv[1], sys.argv[2]
txt = open(path, encoding="utf-8").read()

def upsert_json_str(content: str, key: str, value: str) -> str:
    pat = re.compile(rf'("{re.escape(key)}"\s*:\s*")[^"]*(")')
    if pat.search(content):
        return pat.sub(rf'\g<1>{value}\g<2>', content, count=1)
    # Handle empty {} cleanly vs populated object
    if re.fullmatch(r'\s*\{\s*\}\s*', content):
        return f'{{\n    "{key}": "{value}"\n}}\n'
    return re.sub(r'^\s*\{', f'{{\n    "{key}": "{value}",', content, count=1)

new_txt = upsert_json_str(txt, "workbench.colorTheme", theme)
new_txt = upsert_json_str(new_txt, "window.titleBarStyle", "native")
with open(path, "w", encoding="utf-8") as f:
    f.write(new_txt)
PYEOF
            echo "   Activated '$IDE_THEME' + native KWin titlebar in $ide_cfg"
        fi
    done
fi

# 3. Telegram Desktop (.tdesktop-theme bundles staged for 1-click import)
if [[ -d "$SCRIPT_DIR/extras/telegram" ]]; then
    echo "-> [3/8] Staging 10 Telegram Desktop themes in $LOCAL_SHARE/gridos/telegram-themes/..."
    mkdir -p "$LOCAL_SHARE/gridos/telegram-themes"
    cp -f "$SCRIPT_DIR"/extras/telegram/*.tdesktop-theme "$LOCAL_SHARE/gridos/telegram-themes/"
fi

# 4. Thunderbird (auto Light/Dark userChrome.css & userContent.css)
if [[ -d "$HOME/.thunderbird" && -d "$SCRIPT_DIR/extras/thunderbird" ]]; then
    echo "-> [4/8] Installing Thunderbird Material You userChrome.css + userContent.css..."
    for prof in "$HOME"/.thunderbird/*.default*; do
        if [[ -d "$prof" ]]; then
            mkdir -p "$prof/chrome"
            cp -f "$SCRIPT_DIR/extras/thunderbird/userChrome.css" "$prof/chrome/"
            cp -f "$SCRIPT_DIR/extras/thunderbird/userContent.css" "$prof/chrome/"
            touch "$prof/user.js"
            if ! grep -q "toolkit.legacyUserProfileCustomizations.stylesheets" "$prof/user.js"; then
                printf '\n// Enabled by GRID OS KDE 6 Theme\nuser_pref("toolkit.legacyUserProfileCustomizations.stylesheets", true);\n' >> "$prof/user.js"
            fi
            echo "   Installed into Thunderbird profile: $(basename "$prof")"
        fi
    done
fi

# 5. qBittorrent v5+ folder themes
if [[ -d "$LOCAL_CONFIG/qBittorrent" && -d "$SCRIPT_DIR/extras/qbittorrent" ]]; then
    echo "-> [5/8] Installing qBittorrent Light & Dark Material You themes..."
    mkdir -p "$LOCAL_CONFIG/qBittorrent/themes"
    rm -rf "$LOCAL_CONFIG/qBittorrent/themes/gridos-material-dark" "$LOCAL_CONFIG/qBittorrent/themes/gridos-material-light"
    cp -a "$SCRIPT_DIR/extras/qbittorrent/gridos-material-dark"  "$LOCAL_CONFIG/qBittorrent/themes/"
    cp -a "$SCRIPT_DIR/extras/qbittorrent/gridos-material-light" "$LOCAL_CONFIG/qBittorrent/themes/"
    if [[ -f "$LOCAL_CONFIG/qBittorrent/qBittorrent.conf" ]]; then
        QBT_THEME_PATH="$LOCAL_CONFIG/qBittorrent/themes/gridos-material-${MODE}"
        python3 - "$LOCAL_CONFIG/qBittorrent/qBittorrent.conf" "$QBT_THEME_PATH" << 'PYEOF'
import sys

cfg_path, theme_path = sys.argv[1], sys.argv[2]
lines = open(cfg_path, encoding="utf-8").read().splitlines(keepends=True)
in_pref = False
has_use = False
has_path = False
out = []
for ln in lines:
    s = ln.strip()
    if s.startswith("["):
        if in_pref:
            if not has_use:
                out.append("General\\UseCustomUITheme=true\n")
            if not has_path:
                out.append(f"General\\CustomUIThemePath={theme_path}\n")
        in_pref = (s == "[Preferences]")
        out.append(ln)
        continue
    if in_pref and s.startswith("General\\UseCustomUITheme="):
        out.append("General\\UseCustomUITheme=true\n")
        has_use = True
        continue
    if in_pref and s.startswith("General\\CustomUIThemePath="):
        out.append(f"General\\CustomUIThemePath={theme_path}\n")
        has_path = True
        continue
    out.append(ln)

if in_pref:
    if not has_use:
        out.append("General\\UseCustomUITheme=true\n")
    if not has_path:
        out.append(f"General\\CustomUIThemePath={theme_path}\n")
elif not any(l.strip() == "[Preferences]" for l in out):
    out.append(f"\n[Preferences]\nGeneral\\UseCustomUITheme=true\nGeneral\\CustomUIThemePath={theme_path}\n")

with open(cfg_path, "w", encoding="utf-8") as f:
    f.writelines(out)
PYEOF
    fi
fi

# 6. LibreOffice Application Color Schemes + Helper CLI
if [[ -d "$LOCAL_CONFIG/libreoffice" && -f "$SCRIPT_DIR/extras/libreoffice/apply-libreoffice-gridos.py" ]]; then
    echo "-> [6/8] Installing LibreOffice GRID OS Dark & Light color schemes..."
    cp -f "$SCRIPT_DIR/extras/libreoffice/apply-libreoffice-gridos.py" "$LOCAL_BIN/gridos-libreoffice-sync"
    chmod +x "$LOCAL_BIN/gridos-libreoffice-sync"
    python3 "$LOCAL_BIN/gridos-libreoffice-sync" "--$MODE"
fi

# 7. Okular Dark Reading Mode + Helper CLI
if [[ -f "$SCRIPT_DIR/extras/okular/apply-okular-gridos.sh" ]]; then
    echo "-> [7/8] Installing Okular GRID OS reading mode helper..."
    cp -f "$SCRIPT_DIR/extras/okular/apply-okular-gridos.sh" "$LOCAL_BIN/gridos-okular-sync"
    chmod +x "$LOCAL_BIN/gridos-okular-sync"
    touch "$LOCAL_CONFIG/gridos/okular-sync-enabled"
    bash "$LOCAL_BIN/gridos-okular-sync" "--$MODE"
fi

# 8. Bash Prompt (PS1) + LS_COLORS, Vim & Nano
echo "-> [8/8] Installing Bash Prompt, LS_COLORS, Vim & Nano themes..."
cp -f "$SCRIPT_DIR/extras/shell/gridos-bash.sh" "$LOCAL_CONFIG/gridos/gridos-bash.sh"
touch "$HOME/.bashrc"
if ! grep -q "gridos/gridos-bash.sh" "$HOME/.bashrc"; then
    cat >> "$HOME/.bashrc" << 'EOF'

# GRID OS Material You Bash Prompt & LS_COLORS
[ -f "$HOME/.config/gridos/gridos-bash.sh" ] && source "$HOME/.config/gridos/gridos-bash.sh"
EOF
fi

mkdir -p "$HOME/.vim/colors"
cp -f "$SCRIPT_DIR"/extras/vim/gridos-*.vim "$HOME/.vim/colors/"
printf '" Managed by gridos-theme-switch\nset termguicolors\ncolorscheme gridos-%s\n' "$MODE" > "$LOCAL_CONFIG/gridos/vim-mode.vim"
touch "$HOME/.vimrc"
if ! grep -q "gridos/vim-mode.vim" "$HOME/.vimrc"; then
    cat >> "$HOME/.vimrc" << 'EOF'

" GRID OS Material You Colorscheme
if filereadable(expand("~/.config/gridos/vim-mode.vim"))
  source ~/.config/gridos/vim-mode.vim
endif
EOF
fi

mkdir -p "$LOCAL_CONFIG/nano"
cp -f "$SCRIPT_DIR"/extras/nano/gridos-*.nanorc "$LOCAL_CONFIG/nano/"
ln -sfn "$LOCAL_CONFIG/nano/gridos-${MODE}.nanorc" "$LOCAL_CONFIG/nano/gridos-active.nanorc"
touch "$HOME/.nanorc"
if ! grep -q "gridos-active.nanorc" "$HOME/.nanorc"; then
    printf '\n# GRID OS Material You Nano Theme\ninclude "%s/nano/gridos-active.nanorc"\n' "$LOCAL_CONFIG" >> "$HOME/.nanorc"
fi

if [[ -d "$SCRIPT_DIR/extras/fastfetch" ]]; then
    mkdir -p "$LOCAL_CONFIG/fastfetch"
    cp -f "$SCRIPT_DIR/extras/fastfetch/config.jsonc" "$LOCAL_CONFIG/fastfetch/"
    cp -f "$SCRIPT_DIR/extras/fastfetch/gridos-logo.txt" "$LOCAL_CONFIG/fastfetch/"
fi

echo "================================================================"
echo "  All GRID OS App Themes installed cleanly!"
echo "================================================================"
