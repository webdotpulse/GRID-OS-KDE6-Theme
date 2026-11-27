#!/usr/bin/env python3
"""
Generate GRID OS Material You Accent Color Scheme variants for KDE Plasma 6.
Produces Light & Dark .colors files for all 5 Material You accents:
  - Blue (default GridOSMaterialLight / GridOSMaterialDark)
  - Sage (GridOSMaterialLightSage / GridOSMaterialDarkSage)
  - Lavender (GridOSMaterialLightLavender / GridOSMaterialDarkLavender)
  - Coral (GridOSMaterialLightCoral / GridOSMaterialDarkCoral)
  - Amber (GridOSMaterialLightAmber / GridOSMaterialDarkAmber)
"""

import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COLORS_DIR = os.path.join(ROOT, "color-schemes")

# (slug, Display Name, light_accent_rgb, light_hover_rgb, light_container_rgb, light_header_rgb,
#                      dark_accent_rgb,  dark_sel_bg_rgb, dark_container_rgb, dark_btn_alt_rgb)
ACCENTS = [
    (
        "Sage",
        "Sage",
        "30,142,62",     # #1E8E3E
        "24,128,56",     # #188038
        "206,234,214",   # #CEEAD6
        "235,245,238",   # subtle sage header tint
        "129,201,149",   # #81C995
        "30,142,62",     # #1E8E3E
        "20,83,45",      # #14532D
        "38,61,48",      # dark button alt
    ),
    (
        "Lavender",
        "Lavender",
        "123,76,226",    # #7B4CE2
        "104,58,204",    # #683ACC
        "233,221,255",   # #E9DDFF
        "243,238,252",   # subtle lavender header tint
        "197,138,249",   # #C58AF9
        "123,76,226",    # #7B4CE2
        "74,37,116",     # #4A2574
        "58,46,74",      # dark button alt
    ),
    (
        "Coral",
        "Coral",
        "217,48,37",     # #D93025
        "197,34,31",     # #C5221F
        "250,210,207",   # #FAD2CF
        "252,240,239",   # subtle coral header tint
        "242,139,130",   # #F28B82
        "197,34,31",     # #C5221F
        "105,31,28",     # #691F1C
        "72,44,44",      # dark button alt
    ),
    (
        "Amber",
        "Amber",
        "194,100,1",     # #C26401
        "176,90,0",      # #B05A00
        "254,239,195",   # #FEEFC3
        "253,246,233",   # subtle amber header tint
        "253,214,99",    # #FDD663
        "176,96,0",      # #B06000
        "95,64,0",       # #5F4000
        "69,58,36",      # dark button alt
    ),
]


def patch_scheme(text: str, replacements: list[tuple[str, str]], scheme_id: str, display_name: str) -> str:
    out = text
    for old, new in replacements:
        out = out.replace(old, new)
    out = re.sub(r"^ColorScheme=.*$", f"ColorScheme={scheme_id}", out, flags=re.MULTILINE)
    out = re.sub(r"^Name=.*$", f"Name={display_name}", out, flags=re.MULTILINE)
    return out


def main():
    light_base = open(os.path.join(COLORS_DIR, "GridOSMaterialLight.colors"), encoding="utf-8").read()
    dark_base = open(os.path.join(COLORS_DIR, "GridOSMaterialDark.colors"), encoding="utf-8").read()

    for (
        slug, label,
        l_acc, l_hov, l_cont, l_hdr,
        d_acc, d_sel, d_cont, d_btn_alt,
    ) in ACCENTS:
        # Light variant
        l_id = f"GridOSMaterialLight{slug}"
        l_name = f"GRID OS Material Light ({label})"
        l_text = patch_scheme(
            light_base,
            [
                ("26,115,232", l_acc),
                ("23,101,204", l_hov),
                ("211,227,253", l_cont),
                ("237,242,250", l_hdr),
                ("138,180,248", d_acc),  # complementary block
            ],
            l_id,
            l_name,
        )
        with open(os.path.join(COLORS_DIR, f"{l_id}.colors"), "w", encoding="utf-8") as f:
            f.write(l_text)

        # Dark variant
        d_id = f"GridOSMaterialDark{slug}"
        d_name = f"GRID OS Material Dark ({label})"
        d_text = patch_scheme(
            dark_base,
            [
                ("138,180,248", d_acc),
                ("26,115,232", d_sel),
                ("0,74,119", d_cont),
                ("48,59,78", d_btn_alt),
            ],
            d_id,
            d_name,
        )
        with open(os.path.join(COLORS_DIR, f"{d_id}.colors"), "w", encoding="utf-8") as f:
            f.write(d_text)

    print(f"Generated {len(ACCENTS) * 2} Material You accent color schemes in {COLORS_DIR}")


if __name__ == "__main__":
    main()
