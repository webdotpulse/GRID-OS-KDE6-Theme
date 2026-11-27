#!/usr/bin/env bash
# Toggle GRID OS Material You Reading Mode in KDE Okular (~/.config/okularpartrc)
# Usage:
#   apply-okular-gridos.sh --dark   # Recolor pages to soft charcoal #202124 + crisp #e8eaed text
#   apply-okular-gridos.sh --light  # Standard light paper (disable recoloring)
#   apply-okular-gridos.sh --off    # Disable page recoloring

set -euo pipefail

MODE="${1:---dark}"
case "$MODE" in
    --dark|dark)
        kwriteconfig6 --file okularpartrc --group Document --key ChangeColors true
        kwriteconfig6 --file okularpartrc --group Document --key RenderMode Recolor
        kwriteconfig6 --file okularpartrc --group Document --key RecolorBackground "32,33,36"
        kwriteconfig6 --file okularpartrc --group Document --key RecolorForeground "232,234,237"
        echo "Applied Okular GRID OS Dark Reading Mode (#202124 / #e8eaed)."
        ;;
    --light|light|--off|off)
        kwriteconfig6 --file okularpartrc --group Document --key ChangeColors false
        echo "Disabled Okular dark page recoloring (standard Light paper)."
        ;;
    *)
        echo "Usage: $0 [--dark | --light | --off]" >&2
        exit 2
        ;;
esac
