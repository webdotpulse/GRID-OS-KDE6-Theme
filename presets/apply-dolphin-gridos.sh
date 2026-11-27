#!/usr/bin/env bash
# GRID OS Files Layout Preset for KDE Dolphin
# Configures a clean, minimal GRID OS Files experience:
#   - Hidden classic menubar (modern hamburger menu + sleek toolbar)
#   - Clean breadcrumb pill path bar, compact 22px Places sidebar icons
#   - Smooth high-DPI image/document previews & open external folders in new tabs
#   - Backs up existing dolphinrc before applying!

set -euo pipefail

LOCAL_CONFIG="${XDG_CONFIG_HOME:-$HOME/.config}"
BACKUP_DIR="$LOCAL_CONFIG/gridos-dolphin-backup-$(date +%Y%m%d-%H%M%S)"

mkdir -p "$BACKUP_DIR"
[[ -f "$LOCAL_CONFIG/dolphinrc" ]] && cp -a "$LOCAL_CONFIG/dolphinrc" "$BACKUP_DIR/"
echo "-> Backed up existing dolphinrc to $BACKUP_DIR"

kwriteconfig6 --file dolphinrc --group MainWindow --key MenuBar Disabled
kwriteconfig6 --file dolphinrc --group General --key ShowFullPath false
kwriteconfig6 --file dolphinrc --group General --key ShowFullPathInTitlebar false
kwriteconfig6 --file dolphinrc --group General --key OpenExternallyCalledFolderInNewTab true
kwriteconfig6 --file dolphinrc --group General --key RememberOpenedTabs true
kwriteconfig6 --file dolphinrc --group General --key UseTabForSplittingView false
kwriteconfig6 --file dolphinrc --group IconsMode --key IconSize 48
kwriteconfig6 --file dolphinrc --group IconsMode --key PreviewSize 64
kwriteconfig6 --file dolphinrc --group DetailsMode --key IconSize 22
kwriteconfig6 --file dolphinrc --group DetailsMode --key PreviewSize 22
kwriteconfig6 --file dolphinrc --group DetailsMode --key ExpandableFolders true
kwriteconfig6 --file dolphinrc --group PlacesPanel --key IconSize 22
kwriteconfig6 --file dolphinrc --group Search --key Location Everywhere

echo "-> Applied GRID OS Files preset to Dolphin cleanly!"
