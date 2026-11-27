#!/usr/bin/env python3
"""
Generate GRID OS Material You App Themes across Light & Dark x all 5 Material You accents:
  - Kate / KWrite (KSyntaxHighlighting .theme JSON files -> extras/kate/)
  - VS Code / Antigravity IDE / VSCodium (10 themes + package.json -> extras/vscode/)
  - Browser Manifest V3 themes (10 Light/Dark x 5-accent themes -> browser/)
  - Telegram Desktop (.tdesktop-theme zip bundles -> extras/telegram/)
  - qBittorrent (Material 3 QSS stylesheets + config.json -> extras/qbittorrent/)
  - Vim & Nano (Dark & Light -> extras/vim/, extras/nano/)
"""

import json
import os
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ACCENTS = {
    "blue": {
        "label": "Grid Blue",
        "slug_cap": "",
        "file_suffix": "",
        "dark": {
            "accent": "#8ab4f8", "accent_hover": "#aecbfa", "accent_dim": "#669df6",
            "container": "#004a77", "on_container": "#c2e7ff", "hdr": "#282a2e",
            "frame_rgb": [40, 42, 46], "accent_rgb": [138, 180, 248],
        },
        "light": {
            "accent": "#1a73e8", "accent_hover": "#1765cc", "accent_dim": "#4285f4",
            "container": "#d3e3fd", "on_container": "#041e49", "hdr": "#edf2fa",
            "frame_rgb": [237, 242, 250], "accent_rgb": [26, 115, 232],
        },
    },
    "sage": {
        "label": "Sage",
        "slug_cap": " (Sage)",
        "file_suffix": "-sage",
        "dark": {
            "accent": "#81c995", "accent_hover": "#a8dab5", "accent_dim": "#5bb974",
            "container": "#14532d", "on_container": "#d1fae5", "hdr": "#252b27",
            "frame_rgb": [37, 43, 39], "accent_rgb": [129, 201, 149],
        },
        "light": {
            "accent": "#1e8e3e", "accent_hover": "#188038", "accent_dim": "#34a853",
            "container": "#ceead6", "on_container": "#072711", "hdr": "#ebf5ee",
            "frame_rgb": [235, 245, 238], "accent_rgb": [30, 142, 62],
        },
    },
    "lavender": {
        "label": "Lavender",
        "slug_cap": " (Lavender)",
        "file_suffix": "-lavender",
        "dark": {
            "accent": "#c58af9", "accent_hover": "#d7aefb", "accent_dim": "#af5cf7",
            "container": "#4a2574", "on_container": "#f0dbff", "hdr": "#2a2730",
            "frame_rgb": [42, 39, 48], "accent_rgb": [197, 138, 249],
        },
        "light": {
            "accent": "#7b4ce2", "accent_hover": "#683acc", "accent_dim": "#9334e6",
            "container": "#e9ddff", "on_container": "#25005a", "hdr": "#f3eefc",
            "frame_rgb": [243, 238, 252], "accent_rgb": [123, 76, 226],
        },
    },
    "coral": {
        "label": "Coral",
        "slug_cap": " (Coral)",
        "file_suffix": "-coral",
        "dark": {
            "accent": "#f28b82", "accent_hover": "#f6aea9", "accent_dim": "#ee675c",
            "container": "#691f1c", "on_container": "#ffdad6", "hdr": "#2e2627",
            "frame_rgb": [46, 38, 39], "accent_rgb": [242, 139, 130],
        },
        "light": {
            "accent": "#d93025", "accent_hover": "#c5221f", "accent_dim": "#ea4335",
            "container": "#fad2cf", "on_container": "#410002", "hdr": "#fcf0ef",
            "frame_rgb": [252, 240, 239], "accent_rgb": [217, 48, 37],
        },
    },
    "amber": {
        "label": "Amber",
        "slug_cap": " (Amber)",
        "file_suffix": "-amber",
        "dark": {
            "accent": "#fdd663", "accent_hover": "#fde293", "accent_dim": "#fcc934",
            "container": "#5f4000", "on_container": "#fff0c2", "hdr": "#2d2a24",
            "frame_rgb": [45, 42, 36], "accent_rgb": [253, 214, 99],
        },
        "light": {
            "accent": "#c26401", "accent_hover": "#b05a00", "accent_dim": "#e37400",
            "container": "#feefc3", "on_container": "#381e00", "hdr": "#fdf6e9",
            "frame_rgb": [253, 246, 233], "accent_rgb": [194, 100, 1],
        },
    },
}

BASES = {
    "dark": {
        "bg": "#202124", "bg_alt": "#1b1c1f", "surface": "#292a2d", "surface_hi": "#35363a",
        "fg": "#e8eaed", "muted": "#9aa0a6", "subtle": "#80868b", "border": "#3c4043",
        "border_soft": "#303134", "accent_fg": "#202124",
        "kw": "#c58af9", "fn": "#8ab4f8", "str": "#81c995", "num": "#fdd663",
        "type": "#78d9ec", "tag": "#f28b82", "err": "#f28b82", "warn": "#fdd663", "ok": "#81c995",
        "selection_alpha": "99",
    },
    "light": {
        "bg": "#ffffff", "bg_alt": "#f1f3f4", "surface": "#f8f9fa", "surface_hi": "#e8eaed",
        "fg": "#202124", "muted": "#5f6368", "subtle": "#80868b", "border": "#dadce0",
        "border_soft": "#e8eaed", "accent_fg": "#ffffff",
        "kw": "#7b4ce2", "fn": "#1a73e8", "str": "#1e8e3e", "num": "#c26401",
        "type": "#007b83", "tag": "#d93025", "err": "#d93025", "warn": "#c26401", "ok": "#1e8e3e",
        "selection_alpha": "cc",
    },
}


def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2)
        f.write("\n")


def write_text(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def build_kate_themes():
    out_dir = os.path.join(ROOT, "extras", "kate")
    os.makedirs(out_dir, exist_ok=True)
    count = 0
    for mode in ("dark", "light"):
        b = BASES[mode]
        for slug, acc in ACCENTS.items():
            a = acc[mode]
            title = f"GRID OS Material {mode.capitalize()}{acc['slug_cap']}"
            fname = f"gridos-material-{mode}{acc['file_suffix']}.theme"
            theme = {
                "metadata": {
                    "copyright": ["SPDX-FileCopyrightText: GRID OS KDE 6 Theme"],
                    "license": "SPDX-License-Identifier: GPL-3.0-or-later",
                    "name": title,
                    "revision": 1,
                },
                "editor-colors": {
                    "BackgroundColor": b["bg"],
                    "BracketMatching": a["container"],
                    "CodeFolding": a["container"],
                    "CurrentLine": b["surface"],
                    "CurrentLineNumber": a["accent"],
                    "IconBorder": b["bg_alt"],
                    "IndentationLine": b["border_soft"],
                    "LineNumbers": b["subtle"],
                    "MarkBookmark": a["accent"],
                    "MarkBreakpointActive": b["err"],
                    "MarkBreakpointDisabled": b["muted"],
                    "MarkBreakpointReached": b["warn"],
                    "MarkError": b["err"],
                    "MarkExecution": b["ok"],
                    "MarkWarning": b["warn"],
                    "ModifiedLines": b["warn"],
                    "ReplaceHighlight": b["ok"],
                    "SavedLines": b["ok"],
                    "SearchHighlight": a["container"],
                    "Separator": b["border_soft"],
                    "SpellChecking": b["err"],
                    "TabMarker": b["border"],
                    "TemplateBackground": b["surface"],
                    "TemplateFocusedPlaceholder": a["container"],
                    "TemplatePlaceholder": b["surface_hi"],
                    "TemplateReadOnlyPlaceholder": b["surface_hi"],
                    "TextSelection": a["container"],
                    "WordWrapMarker": b["border"],
                },
                "text-styles": {
                    "Alert": {"background-color": b["surface_hi"], "bold": True, "text-color": b["err"]},
                    "Annotation": {"text-color": b["muted"]},
                    "Attribute": {"text-color": a["accent"]},
                    "BaseN": {"text-color": b["num"]},
                    "BuiltIn": {"text-color": b["type"]},
                    "Char": {"text-color": b["str"]},
                    "Comment": {"italic": True, "text-color": b["subtle"]},
                    "CommentVar": {"italic": True, "text-color": b["type"]},
                    "Constant": {"text-color": b["num"]},
                    "ControlFlow": {"bold": True, "text-color": b["kw"]},
                    "DataType": {"text-color": b["type"]},
                    "DecVal": {"text-color": b["num"]},
                    "Documentation": {"italic": True, "text-color": b["muted"]},
                    "Error": {"text-color": b["err"], "underline": True},
                    "Extension": {"bold": True, "text-color": a["accent"]},
                    "Float": {"text-color": b["num"]},
                    "Function": {"text-color": a["accent"]},
                    "Import": {"text-color": b["kw"]},
                    "Information": {"text-color": a["accent"]},
                    "Keyword": {"bold": True, "text-color": b["kw"]},
                    "Normal": {"selected-text-color": a["on_container"], "text-color": b["fg"]},
                    "Operator": {"text-color": b["fg"]},
                    "Others": {"text-color": b["tag"]},
                    "Preprocessor": {"text-color": b["tag"]},
                    "RegionMarker": {"background-color": b["surface"], "text-color": a["accent"]},
                    "SpecialChar": {"text-color": b["tag"]},
                    "SpecialString": {"text-color": b["str"]},
                    "String": {"text-color": b["str"]},
                    "Variable": {"text-color": b["fg"]},
                    "VerbatimString": {"text-color": b["str"]},
                    "Warning": {"text-color": b["warn"]},
                },
            }
            write_json(os.path.join(out_dir, fname), theme)
            count += 1
    write_text(
        os.path.join(out_dir, "README.md"),
        "# GRID OS Material You Themes for Kate & KWrite\n\n"
        "Includes all 10 Light/Dark × 5-accent `KSyntaxHighlighting` `.theme` files.\n\n"
        "## Installation\n\n"
        "```bash\n"
        "mkdir -p ~/.local/share/org.kde.syntax-highlighting/themes\n"
        "cp extras/kate/*.theme ~/.local/share/org.kde.syntax-highlighting/themes/\n"
        "```\n\n"
        "`gridos-theme-switch` automatically updates Kate's active color theme when you flip Light/Dark or accents.\n",
    )
    print(f"Built {count} Kate/KWrite themes in extras/kate/")


def build_vscode_themes():
    out_dir = os.path.join(ROOT, "extras", "vscode")
    os.makedirs(out_dir, exist_ok=True)
    contributes = []
    for mode in ("dark", "light"):
        b = BASES[mode]
        ui_theme = "vs-dark" if mode == "dark" else "vs"
        for slug, acc in ACCENTS.items():
            a = acc[mode]
            label = f"GRID OS Material {mode.capitalize()}{acc['slug_cap']}"
            fname = f"gridos-material-{mode}{acc['file_suffix']}.json"
            contributes.append({"label": label, "uiTheme": ui_theme, "path": f"./{fname}"})
            sel_bg = a["container"] + (b["selection_alpha"] if mode == "dark" else "")
            sel_inact = a["container"] + ("55" if mode == "dark" else "88")
            theme = {
                "name": label,
                "type": mode,
                "colors": {
                    "focusBorder": a["accent"],
                    "foreground": b["fg"],
                    "descriptionForeground": b["muted"],
                    "errorForeground": b["err"],
                    "editor.background": b["bg"],
                    "editor.foreground": b["fg"],
                    "editor.lineHighlightBackground": b["surface"],
                    "editor.selectionBackground": sel_bg,
                    "editor.inactiveSelectionBackground": sel_inact,
                    "editorCursor.foreground": a["accent"],
                    "editorLineNumber.foreground": b["subtle"],
                    "editorLineNumber.activeForeground": a["accent"],
                    "editorIndentGuide.background1": b["border_soft"],
                    "editorIndentGuide.activeBackground1": b["border"],
                    "sideBar.background": b["bg_alt"],
                    "sideBar.foreground": b["fg"],
                    "sideBar.border": b["border_soft"],
                    "sideBarTitle.foreground": b["muted"],
                    "activityBar.background": b["bg_alt"],
                    "activityBar.foreground": a["accent"],
                    "activityBar.inactiveForeground": b["muted"],
                    "activityBarBadge.background": a["accent"],
                    "activityBarBadge.foreground": b["accent_fg"],
                    "titleBar.activeBackground": a["hdr"],
                    "titleBar.activeForeground": b["fg"],
                    "titleBar.inactiveBackground": b["bg_alt"],
                    "titleBar.inactiveForeground": b["muted"],
                    "titleBar.border": b["border_soft"],
                    "editorGroupHeader.tabsBackground": b["bg_alt"],
                    "tab.activeBackground": b["bg"],
                    "tab.activeForeground": b["fg"],
                    "tab.activeBorderTop": a["accent"],
                    "tab.inactiveBackground": b["bg_alt"],
                    "tab.inactiveForeground": b["muted"],
                    "tab.border": b["border_soft"],
                    "panel.background": b["bg_alt"],
                    "panel.border": b["border_soft"],
                    "statusBar.background": a["hdr"],
                    "statusBar.foreground": b["fg"],
                    "statusBar.noFolderBackground": a["hdr"],
                    "statusBar.debuggingBackground": a["container"],
                    "button.background": a["accent"],
                    "button.foreground": b["accent_fg"],
                    "button.hoverBackground": a["accent_hover"],
                    "input.background": b["surface"],
                    "input.foreground": b["fg"],
                    "input.border": b["border"],
                    "list.activeSelectionBackground": a["container"],
                    "list.activeSelectionForeground": a["on_container"],
                    "list.hoverBackground": b["surface"],
                    "menu.background": b["surface"],
                    "menu.foreground": b["fg"],
                    "menu.selectionBackground": a["container"],
                    "menu.selectionForeground": a["on_container"],
                    "menu.border": b["border"],
                    "terminal.background": b["bg"],
                    "terminal.foreground": b["fg"],
                    "terminal.ansiBlue": "#8ab4f8" if mode == "dark" else "#1a73e8",
                    "terminal.ansiGreen": "#81c995" if mode == "dark" else "#1e8e3e",
                    "terminal.ansiRed": "#f28b82" if mode == "dark" else "#d93025",
                    "terminal.ansiYellow": "#fdd663" if mode == "dark" else "#c26401",
                    "terminal.ansiMagenta": "#c58af9" if mode == "dark" else "#7b4ce2",
                    "terminal.ansiCyan": "#78d9ec" if mode == "dark" else "#007b83",
                },
                "tokenColors": [
                    {"scope": ["comment", "punctuation.definition.comment"], "settings": {"foreground": b["subtle"], "fontStyle": "italic"}},
                    {"scope": ["keyword", "storage.type", "storage.modifier"], "settings": {"foreground": b["kw"]}},
                    {"scope": ["entity.name.function", "support.function"], "settings": {"foreground": a["accent"]}},
                    {"scope": ["string", "punctuation.definition.string"], "settings": {"foreground": b["str"]}},
                    {"scope": ["constant.numeric", "constant.language"], "settings": {"foreground": b["num"]}},
                    {"scope": ["entity.name.type", "entity.name.class", "support.type"], "settings": {"foreground": b["type"]}},
                    {"scope": ["variable", "variable.parameter"], "settings": {"foreground": b["fg"]}},
                    {"scope": ["entity.name.tag", "support.class.component"], "settings": {"foreground": b["tag"]}},
                ],
            }
            write_json(os.path.join(out_dir, fname), theme)

    pkg = {
        "name": "gridos-material-theme",
        "displayName": "GRID OS Material You Theme",
        "description": "Material 3 Light & Dark color themes across all 5 GRID OS accents for VS Code, Antigravity IDE & VSCodium",
        "version": "1.1.0",
        "publisher": "gridos-theme",
        "license": "GPL-3.0-or-later",
        "engines": {"vscode": "^1.85.0"},
        "categories": ["Themes"],
        "contributes": {"themes": contributes},
    }
    write_json(os.path.join(out_dir, "package.json"), pkg)
    write_text(
        os.path.join(out_dir, "README.md"),
        "# GRID OS Material You for VS Code / Antigravity IDE / VSCodium\n\n"
        "Includes all **10 Material You themes** (Light & Dark × Grid Blue, Sage, Lavender, Coral, Amber).\n\n"
        "## Installation\n\n"
        "```bash\n"
        "# VS Code:\n"
        "mkdir -p ~/.vscode/extensions/gridos-material-theme\n"
        "cp -a extras/vscode/* ~/.vscode/extensions/gridos-material-theme/\n\n"
        "# Antigravity IDE:\n"
        "mkdir -p ~/.antigravity-ide/extensions/gridos-material-theme\n"
        "cp -a extras/vscode/* ~/.antigravity-ide/extensions/gridos-material-theme/\n"
        "```\n",
    )
    print(f"Built {len(contributes)} VS Code / Antigravity IDE themes in extras/vscode/")


def build_browser_themes():
    base_dir = os.path.join(ROOT, "browser")
    count = 0
    for mode in ("dark", "light"):
        for slug, acc in ACCENTS.items():
            a = acc[mode]
            dname = f"gridos-browser-{mode}{acc['file_suffix']}"
            title = f"GRID OS Material {mode.capitalize()}{acc['slug_cap']} (KDE Frame Match)"
            if mode == "dark":
                colors = {
                    "frame": a["frame_rgb"],
                    "frame_inactive": [32, 33, 36],
                    "frame_incognito": [26, 28, 30],
                    "frame_incognito_inactive": [24, 25, 28],
                    "toolbar": [32, 33, 36],
                    "tab_text": [232, 234, 237],
                    "tab_background_text": [189, 193, 198],
                    "tab_background_text_inactive": [154, 160, 166],
                    "bookmark_text": [232, 234, 237],
                    "ntp_background": [32, 33, 36],
                    "ntp_text": [232, 234, 237],
                    "ntp_link": a["accent_rgb"],
                    "omnibox_background": [41, 42, 45],
                    "omnibox_text": [232, 234, 237],
                    "button_background": [45, 48, 54],
                    "toolbar_button_icon": [232, 234, 237],
                }
            else:
                colors = {
                    "frame": a["frame_rgb"],
                    "frame_inactive": [241, 243, 244],
                    "frame_incognito": [40, 42, 46],
                    "frame_incognito_inactive": [32, 33, 36],
                    "toolbar": [255, 255, 255],
                    "tab_text": [32, 33, 36],
                    "tab_background_text": [95, 99, 104],
                    "tab_background_text_inactive": [128, 134, 139],
                    "bookmark_text": [60, 64, 67],
                    "ntp_background": [248, 249, 250],
                    "ntp_text": [32, 33, 36],
                    "ntp_link": a["accent_rgb"],
                    "omnibox_background": [241, 243, 244],
                    "omnibox_text": [32, 33, 36],
                    "button_background": [241, 243, 244],
                    "toolbar_button_icon": [60, 64, 67],
                }
            manifest = {
                "manifest_version": 3,
                "version": "1.1.0",
                "name": title,
                "description": f"Pixel-matched Material You {mode.capitalize()} ({acc['label']}) browser theme matching GRID OS KDE 6.",
                "theme": {
                    "colors": colors,
                    "properties": {
                        "ntp_background_alignment": "center",
                        "ntp_background_repeat": "no-repeat",
                    },
                },
            }
            write_json(os.path.join(base_dir, dname, "manifest.json"), manifest)
            count += 1
    print(f"Built {count} Browser Manifest V3 themes in browser/")


def build_telegram_themes():
    out_dir = os.path.join(ROOT, "extras", "telegram")
    os.makedirs(out_dir, exist_ok=True)
    count = 0
    for mode in ("dark", "light"):
        b = BASES[mode]
        for slug, acc in ACCENTS.items():
            a = acc[mode]
            msg_in = "#292a2d" if mode == "dark" else "#ffffff"
            msg_out = a["container"]
            msg_out_fg = a["on_container"]
            chat_bg = "#1b1c1f" if mode == "dark" else "#f1f3f4"
            ripple = "#ffffff18" if mode == "dark" else "#00000012"
            lines = [
                f"// GRID OS Material {mode.capitalize()}{acc['slug_cap']} for Telegram Desktop",
                f"windowBg: {b['bg']};",
                f"windowFg: {b['fg']};",
                f"windowBgOver: {b['surface']};",
                f"windowBgRipple: {b['surface_hi']};",
                f"windowFgOver: {b['fg']};",
                f"windowSubTextFg: {b['muted']};",
                f"windowSubTextFgOver: {b['fg']};",
                f"windowBoldFg: {b['fg']};",
                f"windowBoldFgOver: {b['fg']};",
                f"windowBgActive: {a['accent']};",
                f"windowFgActive: {b['accent_fg']};",
                f"windowActiveTextFg: {a['accent']};",
                f"windowShadowFg: #00000040;",
                f"windowShadowFgFallback: {b['border_soft']};",
                f"shadowFg: #00000030;",
                f"slideFadeOutBg: #00000044;",
                f"imageBg: {b['bg_alt']};",
                f"imageBgTransparent: #ffffff;",
                f"activeButtonBg: {a['accent']};",
                f"activeButtonBgOver: {a['accent_hover']};",
                f"activeButtonBgRipple: {a['container']};",
                f"activeButtonFg: {b['accent_fg']};",
                f"activeButtonFgOver: {b['accent_fg']};",
                f"activeButtonSecondaryFg: {b['accent_fg']};",
                f"activeButtonSecondaryFgOver: {b['accent_fg']};",
                f"activeLineFg: {a['accent']};",
                f"activeLineFgError: {b['err']};",
                f"lightButtonBg: {b['bg']};",
                f"lightButtonBgOver: {b['surface']};",
                f"lightButtonBgRipple: {b['surface_hi']};",
                f"lightButtonFg: {a['accent']};",
                f"lightButtonFgOver: {a['accent_hover']};",
                f"attentionButtonFg: {b['err']};",
                f"attentionButtonFgOver: {b['err']};",
                f"attentionButtonBgOver: {b['err']}20;",
                f"attentionButtonBgRipple: {b['err']}35;",
                f"menuBg: {b['surface']};",
                f"menuBgOver: {a['container']};",
                f"menuBgRipple: {b['surface_hi']};",
                f"menuIconFg: {b['muted']};",
                f"menuIconFgOver: {a['on_container']};",
                f"menuSubmenuArrowFg: {b['muted']};",
                f"menuFgDisabled: {b['subtle']};",
                f"menuSeparatorFg: {b['border_soft']};",
                f"scrollBarBg: {b['muted']}55;",
                f"scrollBarBgOver: {b['muted']}88;",
                f"scrollBg: #00000000;",
                f"scrollBgOver: #00000010;",
                f"inputBorderFg: {b['border']};",
                f"filterInputBorderFg: {a['accent']};",
                f"filterInputActiveBg: {b['surface']};",
                f"filterInputInactiveBg: {b['surface']};",
                f"checkboxFg: {b['muted']};",
                f"sliderBgInactive: {b['border']};",
                f"sliderBgActive: {a['accent']};",
                f"tooltipBg: {b['surface_hi']};",
                f"tooltipFg: {b['fg']};",
                f"tooltipBorderFg: {b['border']};",
                f"titleBg: {a['hdr']};",
                f"titleBgActive: {a['hdr']};",
                f"titleButtonBg: {a['hdr']};",
                f"titleButtonFg: {b['muted']};",
                f"titleButtonBgOver: {b['surface_hi']};",
                f"titleButtonFgOver: {b['fg']};",
                f"titleButtonCloseBg: {a['hdr']};",
                f"titleButtonCloseFg: {b['muted']};",
                f"titleButtonCloseBgOver: {b['err']}33;",
                f"titleButtonCloseFgOver: {b['err']};",
                f"titleFg: {b['muted']};",
                f"titleFgActive: {b['fg']};",
                f"dialogsBg: {b['bg']};",
                f"dialogsNameFg: {b['fg']};",
                f"dialogsChatIconFg: {b['muted']};",
                f"dialogsDateFg: {b['muted']};",
                f"dialogsTextFg: {b['muted']};",
                f"dialogsTextFgService: {a['accent']};",
                f"dialogsDraftFg: {b['err']};",
                f"dialogsVerifiedIconBg: {a['accent']};",
                f"dialogsVerifiedIconFg: {b['accent_fg']};",
                f"dialogsSendingIconFg: {b['muted']};",
                f"dialogsSentIconFg: {a['accent']};",
                f"dialogsUnreadBg: {a['accent']};",
                f"dialogsUnreadBgMuted: {b['border']};",
                f"dialogsUnreadFg: {b['accent_fg']};",
                f"dialogsBgOver: {b['surface']};",
                f"dialogsBgActive: {a['container']};",
                f"dialogsNameFgActive: {a['on_container']};",
                f"dialogsChatIconFgActive: {a['on_container']};",
                f"dialogsDateFgActive: {a['on_container']};",
                f"dialogsTextFgActive: {a['on_container']};",
                f"dialogsTextFgServiceActive: {a['on_container']};",
                f"dialogsUnreadBgActive: {a['accent']};",
                f"dialogsUnreadFgActive: {b['accent_fg']};",
                f"dialogsRippleBg: {ripple};",
                f"dialogsRippleBgActive: {ripple};",
                f"dialogsForwardBg: {a['container']};",
                f"dialogsForwardFg: {a['on_container']};",
                f"searchedBarBg: {b['surface']};",
                f"searchedBarFg: {b['muted']};",
                f"topBarBg: {a['hdr']};",
                f"emojiPanBg: {b['surface']};",
                f"emojiPanCategories: {b['bg']};",
                f"emojiPanHeaderFg: {b['muted']};",
                f"emojiPanHeaderBg: {b['surface']}ee;",
                f"historyComposeAreaBg: {b['surface']};",
                f"historyComposeAreaFg: {b['fg']};",
                f"historyComposeAreaFgService: {b['muted']};",
                f"historyComposeIconFg: {b['muted']};",
                f"historyComposeIconFgOver: {a['accent']};",
                f"historySendIconFg: {a['accent']};",
                f"historySendIconFgOver: {a['accent_hover']};",
                f"historyPinnedBg: {a['hdr']};",
                f"historyReplyBg: {b['surface']};",
                f"historyReplyIconFg: {a['accent']};",
                f"historyReplyCancelFg: {b['muted']};",
                f"historyReplyCancelFgOver: {b['fg']};",
                f"historyComposeButtonBg: {b['surface']};",
                f"historyComposeButtonBgOver: {b['surface_hi']};",
                f"historyComposeButtonBgRipple: {a['container']};",
                f"msgInBg: {msg_in};",
                f"msgInBgSelected: {a['container']}88;",
                f"msgOutBg: {msg_out};",
                f"msgOutBgSelected: {a['accent']}55;",
                f"msgSelectOverlay: {a['accent']}33;",
                f"msgStickerOverlay: {a['accent']}44;",
                f"msgInServiceFg: {a['accent']};",
                f"msgInServiceFgSelected: {a['on_container']};",
                f"msgOutServiceFg: {msg_out_fg};",
                f"msgOutServiceFgSelected: {msg_out_fg};",
                f"msgInShadow: #00000022;",
                f"msgInShadowSelected: #00000022;",
                f"msgOutShadow: #00000022;",
                f"msgOutShadowSelected: #00000022;",
                f"msgInDateFg: {b['muted']};",
                f"msgInDateFgSelected: {b['fg']};",
                f"msgOutDateFg: {msg_out_fg}bb;",
                f"msgOutDateFgSelected: {msg_out_fg};",
                f"msgServiceFg: {b['fg']};",
                f"msgServiceBg: {b['surface']}cc;",
                f"msgServiceBgSelected: {a['container']};",
                f"msgInReplyBarColor: {a['accent']};",
                f"msgInReplyBarSelColor: {a['accent']};",
                f"msgOutReplyBarColor: {msg_out_fg};",
                f"msgOutReplyBarSelColor: {msg_out_fg};",
                f"historyTextInFg: {b['fg']};",
                f"historyTextInFgSelected: {b['fg']};",
                f"historyTextOutFg: {msg_out_fg};",
                f"historyTextOutFgSelected: {msg_out_fg};",
                f"historyLinkInFg: {a['accent']};",
                f"historyLinkInFgSelected: {a['accent']};",
                f"historyLinkOutFg: {a['accent'] if mode == 'dark' else a['on_container']};",
                f"historyLinkOutFgSelected: {a['accent'] if mode == 'dark' else a['on_container']};",
                f"historyOutIconFg: {a['accent']};",
                f"historyOutIconFgSelected: {msg_out_fg};",
                f"historySendingOutIconFg: {msg_out_fg}99;",
                f"historySendingInIconFg: {b['muted']};",
                f"historyToDownBg: {b['surface']};",
                f"historyToDownBgOver: {b['surface_hi']};",
                f"historyToDownBgRipple: {a['container']};",
                f"historyToDownFg: {b['fg']};",
                f"historyToDownFgOver: {a['accent']};",
                f"historyToDownShadow: #00000044;",
                f"historyToDownBadgeBg: {a['accent']};",
                f"historyToDownBadgeFg: {b['accent_fg']};",
                f"sideBarBg: {b['bg_alt']};",
                f"sideBarBgActive: {a['container']};",
                f"sideBarBgRipple: {ripple};",
                f"sideBarTextFg: {b['muted']};",
                f"sideBarTextFgActive: {a['on_container']};",
                f"sideBarIconFg: {b['muted']};",
                f"sideBarIconFgActive: {a['accent']};",
                f"sideBarBadgeBg: {a['accent']};",
                f"sideBarBadgeBgMuted: {b['border']};",
                f"sideBarBadgeFg: {b['accent_fg']};",
                f"wallpaper: {chat_bg};",
                "",
            ]
            zpath = os.path.join(out_dir, f"gridos-material-{mode}{acc['file_suffix']}.tdesktop-theme")
            with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                zf.writestr("colors.tdesktop-theme", "\n".join(lines))
            count += 1
    write_text(
        os.path.join(out_dir, "README.md"),
        "# GRID OS Material You for Telegram Desktop\n\n"
        "Includes 10 `.tdesktop-theme` files (Light & Dark × Grid Blue, Sage, Lavender, Coral, Amber).\n\n"
        "## Installation\n\n"
        "Drag and drop any `.tdesktop-theme` file directly into your Telegram Desktop window (or **Settings → Chat Settings → Create/Import Theme**), then click **Apply**.\n",
    )
    print(f"Built {count} Telegram Desktop themes in extras/telegram/")


def build_vim_and_nano():
    # Vim Dark & Light
    vim_dir = os.path.join(ROOT, "extras", "vim")
    for mode in ("dark", "light"):
        b = BASES[mode]
        a = ACCENTS["blue"][mode]
        bg_opt = "dark" if mode == "dark" else "light"
        vim_txt = f'''" GRID OS Material You ({mode.capitalize()}) Colorscheme for Vim / Neovim
set background={bg_opt}
hi clear
if exists("syntax_on")
  syntax reset
endif
let g:colors_name = "gridos-{mode}"

if has("termguicolors")
  set termguicolors
endif

hi Normal       guifg={b["fg"]}      guibg={b["bg"]}      ctermfg=254 ctermbg=235
hi CursorLine   guibg={b["surface"]}                      ctermbg=236 cterm=NONE
hi CursorLineNr guifg={a["accent"]}  guibg={b["surface"]} gui=bold ctermfg=111
hi LineNr       guifg={b["subtle"]}  guibg={b["bg_alt"]}  ctermfg=244
hi SignColumn   guifg={b["subtle"]}  guibg={b["bg_alt"]}
hi Visual       guifg={a["on_container"]} guibg={a["container"]}
hi Search       guifg={b["accent_fg"]} guibg={a["accent"]}
hi IncSearch    guifg={b["accent_fg"]} guibg={a["accent_hover"]} gui=bold
hi StatusLine   guifg={b["fg"]}      guibg={a["hdr"]}     gui=bold
hi StatusLineNC guifg={b["muted"]}   guibg={b["bg_alt"]}
hi VertSplit    guifg={b["border_soft"]} guibg={b["bg"]}
hi Pmenu        guifg={b["fg"]}      guibg={b["surface"]}
hi PmenuSel     guifg={a["on_container"]} guibg={a["container"]} gui=bold
hi PmenuSbar    guibg={b["bg_alt"]}
hi PmenuThumb   guibg={b["border"]}
hi MatchParen   guifg={a["on_container"]} guibg={a["container"]} gui=bold

hi Comment      guifg={b["subtle"]}  gui=italic           ctermfg=245
hi Constant     guifg={b["num"]}                          ctermfg=221
hi String       guifg={b["str"]}                          ctermfg=114
hi Character    guifg={b["str"]}                          ctermfg=114
hi Number       guifg={b["num"]}                          ctermfg=221
hi Boolean      guifg={b["num"]}     gui=bold             ctermfg=221
hi Identifier   guifg={b["fg"]}                           ctermfg=254
hi Function     guifg={a["accent"]}                       ctermfg=111
hi Statement    guifg={b["kw"]}      gui=bold             ctermfg=177
hi Keyword      guifg={b["kw"]}      gui=bold             ctermfg=177
hi PreProc      guifg={b["tag"]}                          ctermfg=210
hi Type         guifg={b["type"]}                         ctermfg=117
hi Special      guifg={b["tag"]}                          ctermfg=210
hi Error        guifg={b["err"]}     guibg={b["surface"]} gui=bold
hi Todo         guifg={b["accent_fg"]} guibg={b["warn"]}  gui=bold
hi DiffAdd      guifg={b["ok"]}      guibg={b["surface"]}
hi DiffChange   guifg={b["warn"]}    guibg={b["surface"]}
hi DiffDelete   guifg={b["err"]}     guibg={b["surface"]}
'''
        write_text(os.path.join(vim_dir, f"gridos-{mode}.vim"), vim_txt)
    write_text(
        os.path.join(vim_dir, "README.md"),
        "# GRID OS Material You for Vim / Neovim\n\n"
        "```bash\n"
        "mkdir -p ~/.vim/colors\n"
        "cp extras/vim/gridos-*.vim ~/.vim/colors/\n"
        "echo 'set termguicolors | colorscheme gridos-dark' >> ~/.vimrc\n"
        "```\n",
    )

    # Nano Dark & Light
    nano_dir = os.path.join(ROOT, "extras", "nano")
    write_text(
        os.path.join(nano_dir, "gridos-dark.nanorc"),
        "# GRID OS Material You Dark for GNU Nano\n"
        "set linenumbers\n"
        "set mouse\n"
        "set softwrap\n"
        "set titlecolor bold,#e8eaed,#282a2e\n"
        "set promptcolor #c2e7ff,#004a77\n"
        "set statuscolor bold,#202124,#8ab4f8\n"
        "set errorcolor bold,#202124,#f28b82\n"
        "set spotlightcolor #202124,#fdd663\n"
        "set selectedcolor #c2e7ff,#004a77\n"
        "set stripecolor ,#292a2d\n"
        "set scrollercolor #8ab4f8,#292a2d\n"
        "set numbercolor #80868b,#1b1c1f\n"
        "set keycolor bold,#8ab4f8,#202124\n"
        "set functioncolor #9aa0a6,#202124\n",
    )
    write_text(
        os.path.join(nano_dir, "gridos-light.nanorc"),
        "# GRID OS Material You Light for GNU Nano\n"
        "set linenumbers\n"
        "set mouse\n"
        "set softwrap\n"
        "set titlecolor bold,#202124,#edf2fa\n"
        "set promptcolor #041e49,#d3e3fd\n"
        "set statuscolor bold,#ffffff,#1a73e8\n"
        "set errorcolor bold,#ffffff,#d93025\n"
        "set spotlightcolor #202124,#feefc3\n"
        "set selectedcolor #041e49,#d3e3fd\n"
        "set stripecolor ,#f8f9fa\n"
        "set scrollercolor #1a73e8,#f1f3f4\n"
        "set numbercolor #80868b,#f1f3f4\n"
        "set keycolor bold,#1a73e8,#f1f3f4\n"
        "set functioncolor #5f6368,#f1f3f4\n",
    )
    write_text(
        os.path.join(nano_dir, "README.md"),
        "# GRID OS Material You for GNU Nano\n\n"
        "```bash\n"
        "mkdir -p ~/.config/nano\n"
        "cp extras/nano/gridos-*.nanorc ~/.config/nano/\n"
        "echo 'include \"~/.config/nano/gridos-dark.nanorc\"' >> ~/.nanorc\n"
        "```\n",
    )
    print("Built Vim & Nano themes in extras/vim/ and extras/nano/")


def main():
    build_kate_themes()
    build_vscode_themes()
    build_browser_themes()
    build_telegram_themes()
    build_vim_and_nano()


if __name__ == "__main__":
    main()
