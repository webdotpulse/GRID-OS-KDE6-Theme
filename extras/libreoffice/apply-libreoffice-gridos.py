#!/usr/bin/env python3
"""
Register and switch GRID OS Material You Dark & Light Application Color Schemes in LibreOffice.
Safely updates ~/.config/libreoffice/4/user/registrymodifications.xcu (preserving a one-time backup).

Usage:
  apply-libreoffice-gridos.py --dark
  apply-libreoffice-gridos.py --light
"""

import glob
import os
import shutil
import sys
import xml.etree.ElementTree as ET

OOR = "http://openoffice.org/2001/registry"
ET.register_namespace("oor", OOR)

# RGB integers: (R << 16) | (G << 8) | B
def rgb(hex_str: str) -> str:
    h = hex_str.lstrip("#")
    return str(int(h, 16))


SCHEMES = {
    "GRID OS Material Dark": {
        "DocColor":            rgb("#202124"),
        "DocBoundaries":       rgb("#3c4043"),
        "AppBackground":       rgb("#1b1c1f"),
        "ObjectBoundaries":    rgb("#3c4043"),
        "TableBoundaries":     rgb("#3c4043"),
        "FontColor":           rgb("#e8eaed"),
        "Links":               rgb("#8ab4f8"),
        "LinksVisited":        rgb("#c58af9"),
        "Spell":               rgb("#f28b82"),
        "Grammar":             rgb("#8ab4f8"),
        "SmartTags":           rgb("#81c995"),
        "ShadowColor":         rgb("#111214"),
        "WriterTextGrid":      rgb("#3c4043"),
        "WriterFieldShadings": rgb("#292a2d"),
        "WriterHeaderFooterMark": rgb("#8ab4f8"),
        "CalcGrid":            rgb("#303134"),
        "CalcPageBreak":       rgb("#8ab4f8"),
        "CalcText":            rgb("#e8eaed"),
        "CalcValue":           rgb("#8ab4f8"),
        "CalcFormula":         rgb("#81c995"),
        "CalcNotesBackground": rgb("#2d2a24"),
        "DrawGrid":            rgb("#3c4043"),
    },
    "GRID OS Material Light": {
        "DocColor":            rgb("#ffffff"),
        "DocBoundaries":       rgb("#dadce0"),
        "AppBackground":       rgb("#f1f3f4"),
        "ObjectBoundaries":    rgb("#dadce0"),
        "TableBoundaries":     rgb("#dadce0"),
        "FontColor":           rgb("#202124"),
        "Links":               rgb("#1a73e8"),
        "LinksVisited":        rgb("#7b4ce2"),
        "Spell":               rgb("#d93025"),
        "Grammar":             rgb("#1a73e8"),
        "SmartTags":           rgb("#1e8e3e"),
        "ShadowColor":         rgb("#bdc1c6"),
        "WriterTextGrid":      rgb("#dadce0"),
        "WriterFieldShadings": rgb("#edf2fa"),
        "WriterHeaderFooterMark": rgb("#1a73e8"),
        "CalcGrid":            rgb("#dadce0"),
        "CalcPageBreak":       rgb("#1a73e8"),
        "CalcText":            rgb("#202124"),
        "CalcValue":           rgb("#1a73e8"),
        "CalcFormula":         rgb("#1e8e3e"),
        "CalcNotesBackground": rgb("#feefc3"),
        "DrawGrid":            rgb("#dadce0"),
    },
}


def find_xcu():
    cands = sorted(glob.glob(os.path.expanduser("~/.config/libreoffice/*/user/registrymodifications.xcu")))
    if cands:
        return cands[-1]
    default = os.path.expanduser("~/.config/libreoffice/4/user/registrymodifications.xcu")
    os.makedirs(os.path.dirname(default), exist_ok=True)
    with open(default, "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<oor:items xmlns:oor="http://openoffice.org/2001/registry"/>\n')
    return default


def set_item(root, oor_path: str, prop_name: str, value: str):
    path_attr = f"{{{OOR}}}path"
    name_attr = f"{{{OOR}}}name"
    op_attr = f"{{{OOR}}}op"
    for item in root.findall("item"):
        if item.get(path_attr) == oor_path:
            for prop in item.findall("prop"):
                if prop.get(name_attr) == prop_name:
                    val = prop.find("value")
                    if val is None:
                        val = ET.SubElement(prop, "value")
                    val.text = value
                    return
    item = ET.SubElement(root, "item", {path_attr: oor_path})
    prop = ET.SubElement(item, "prop", {name_attr: prop_name, op_attr: "fuse"})
    val = ET.SubElement(prop, "value")
    val.text = value


def main():
    mode = "dark"
    if len(sys.argv) > 1 and sys.argv[1] in ("--light", "light"):
        mode = "light"
    elif len(sys.argv) > 1 and sys.argv[1] in ("--dark", "dark"):
        mode = "dark"

    xcu = find_xcu()
    bak = xcu + ".bak-gridos"
    if os.path.isfile(xcu) and not os.path.isfile(bak):
        shutil.copy2(xcu, bak)

    tree = ET.parse(xcu)
    root = tree.getroot()

    for scheme_name, entries in SCHEMES.items():
        base = f"/org.openoffice.Office.UI/ColorScheme/ColorSchemes/org.openoffice.Office.UI:ColorScheme['{scheme_name}']"
        for key, color_val in entries.items():
            set_item(root, f"{base}/{key}", "Color", color_val)

    active = "GRID OS Material Light" if mode == "light" else "GRID OS Material Dark"
    set_item(root, "/org.openoffice.Office.UI/ColorScheme", "CurrentColorScheme", active)
    # Match Breeze icon theme variant inside LibreOffice
    set_item(root, "/org.openoffice.Office.Common/Misc", "SymbolStyle", "breeze" if mode == "light" else "breeze_dark")

    ET.indent(tree, space="  ")
    tree.write(xcu, encoding="UTF-8", xml_declaration=True)
    print(f"Applied LibreOffice theme -> {active} ({xcu})")


if __name__ == "__main__":
    main()
