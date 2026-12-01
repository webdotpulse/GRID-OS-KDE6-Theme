# GRID OS Material You for VS Code / Antigravity IDE / VSCodium

Includes all **10 Material You themes** (Light & Dark × Grid Blue, Sage, Lavender, Coral, Amber).

## Automatic Installation

Run `./presets/install-app-themes.sh` (or `./install.sh --apps`) to install the theme extension, activate the matching `workbench.colorTheme`, and set `"window.titleBarStyle": "native"` so KWin renders the **GRID OS Aurorae** window decoration cleanly.

## Manual Installation

```bash
# VS Code:
mkdir -p ~/.vscode/extensions/gridos-material-theme
cp -a extras/vscode/* ~/.vscode/extensions/gridos-material-theme/

# Antigravity IDE:
mkdir -p ~/.antigravity-ide/extensions/gridos-material-theme
cp -a extras/vscode/* ~/.antigravity-ide/extensions/gridos-material-theme/

# VSCodium:
mkdir -p ~/.vscode-oss/extensions/gridos-material-theme
cp -a extras/vscode/* ~/.vscode-oss/extensions/gridos-material-theme/
```

Add to your IDE `settings.json` to enable KWin's native GRID OS window decoration:

```json
{
  "workbench.colorTheme": "GRID OS Material Dark",
  "window.titleBarStyle": "native"
}
```
