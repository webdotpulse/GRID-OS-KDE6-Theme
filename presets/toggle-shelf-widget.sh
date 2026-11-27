#!/usr/bin/env bash
# Toggle GRID OS Shelf widget options live via PlasmaShell D-Bus scripting.
# Usage:
#   gridos-shelf-toggle status
#   gridos-shelf-toggle desks on|off|toggle
#   gridos-shelf-toggle tote-dot on|off|toggle
set -euo pipefail

APPLET_RC="$HOME/.config/plasma-org.kde.plasma.desktop-appletsrc"

read_widget_key() {
    local plugin="$1" key="$2" def="$3"
    local js="
var ps = panels();
var res = '${def}';
for (var i = 0; i < ps.length; ++i) {
    var ws = ps[i].widgets();
    for (var j = 0; j < ws.length; ++j) {
        if (ws[j].type === '${plugin}') {
            ws[j].currentConfigGroup = ['General'];
            var v = ws[j].readConfig('${key}', '${def}');
            res = String(v).toLowerCase();
        }
    }
}
print(res);
"
    local out
    out="$(qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript "$js" 2>/dev/null | tr -d '\r\n' || true)"
    if [[ "$out" == "true" || "$out" == "false" ]]; then
        echo "$out"
    else
        echo "$def"
    fi
}

write_widget_bool() {
    local plugin="$1" key="$2" val="$3"
    local js="
var ps = panels();
for (var i = 0; i < ps.length; ++i) {
    var ws = ps[i].widgets();
    for (var j = 0; j < ws.length; ++j) {
        if (ws[j].type === '${plugin}') {
            ws[j].currentConfigGroup = ['General'];
            ws[j].writeConfig('${key}', ${val});
            ws[j].reloadConfig();
        }
    }
}
"
    qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript "$js" >/dev/null 2>&1 || true
}

CMD="${1:-status}"
ARG="${2:-toggle}"

case "$CMD" in
    status)
        echo "desks=$(read_widget_key org.gridos.desks enabled true)"
        echo "tote_dot=$(read_widget_key org.gridos.tote showIndicatorDot false)"
        ;;
    desks)
        cur="$(read_widget_key org.gridos.desks enabled true)"
        if [[ "$ARG" == "on" || "$ARG" == "true" ]]; then next="true"
        elif [[ "$ARG" == "off" || "$ARG" == "false" ]]; then next="false"
        else [[ "$cur" == "true" ]] && next="false" || next="true"
        fi
        write_widget_bool "org.gridos.desks" "enabled" "$next"
        echo "desks=$next"
        ;;
    tote-dot)
        cur="$(read_widget_key org.gridos.tote showIndicatorDot false)"
        if [[ "$ARG" == "on" || "$ARG" == "true" ]]; then next="true"
        elif [[ "$ARG" == "off" || "$ARG" == "false" ]]; then next="false"
        else [[ "$cur" == "true" ]] && next="false" || next="true"
        fi
        write_widget_bool "org.gridos.tote" "showIndicatorDot" "$next"
        echo "tote_dot=$next"
        ;;
    *)
        echo "Usage: $0 {status | desks [on|off|toggle] | tote-dot [on|off|toggle]}" >&2
        exit 2
        ;;
esac
