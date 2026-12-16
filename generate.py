#!/usr/bin/env python3
"""
Generate Unraid (Dynamix) glass themes from a palette table.

Every theme is a single CSS file that only sets CSS custom properties on
`:root` plus one rule for the wallpaper, because that is how the Dynamix theme
system works in Unraid 7.x:

  * `webGui/styles/themes/<name>.css` is picked up by ThemeHelper
    (getThemesFromFileSystem) and shows up in Settings -> Display -> Theme, and
    the same file is used for the login screen (include/Boot.php).
  * the tokens below are the ones `default-base.css` / `default-dynamix.css`
    actually consume (taken from the shipped `azure.css` as the reference
    contract).
  * Unraid 7.3 renders the dashboard with web components that use shadow DOM,
    so a theme cannot restyle their internals with selectors - but custom
    properties inherit through the shadow boundary, which is exactly why this
    generator only emits variables. Glass on the light-DOM containers
    (#header, #menu, #displaybox, tables, buttons) is the only selector work.

Run:  python3 generate.py            # writes themes/<colour>-{dark,light}.css
      python3 generate.py --only blue red
"""

import argparse
import pathlib
import sys

# accent  = bright tint (dark mode), deep = readable on light glass,
# strong  = mid step, page = dark page tint, page_light = light page tint
PALETTES = {
    "blue": dict(accent="#60a5fa", strong="#3b82f6", deep="#1d4ed8", page="#070f1c", page_light="#f4f8fe"),
    "green": dict(accent="#a3e635", strong="#65a30d", deep="#3f6212", page="#0a1009", page_light="#f5faf2"),
    "red": dict(accent="#f87171", strong="#ef4444", deep="#b91c1c", page="#1a0909", page_light="#fdf6f6"),
    "purple": dict(accent="#c084fc", strong="#a855f7", deep="#6d28d9", page="#12091f", page_light="#f8f5fe"),
    "orange": dict(accent="#fb923c", strong="#f97316", deep="#c2410c", page="#180c05", page_light="#fef7f2"),
    "space": dict(accent="#7dd3fc", strong="#64748b", deep="#334155", page="#0b0d11", page_light="#f4f5f7"),
    "pink": dict(accent="#f9a8d4", strong="#ec4899", deep="#be185d", page="#1a0710", page_light="#fdf3f8"),
    "yellow": dict(accent="#fbbf24", strong="#f59e0b", deep="#8a5306", page="#17120a", page_light="#fefaf0"),
}

NAMES = {
    "blue": "Blue", "green": "Green", "red": "Red", "purple": "Purple",
    "orange": "Orange", "space": "Space", "pink": "Pink", "yellow": "Yellow",
}

WALLPAPER = "/webGui/styles/themes/assets/epic-calm-{colour}.jpg"


# --------------------------------------------------------------------------- #
# colour helpers
# --------------------------------------------------------------------------- #
def rgb(value):
    v = value.lstrip("#")
    return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))


def relative_luminance(value):
    out = []
    for c in rgb(value):
        c /= 255
        out.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
    r, g, b = out
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = relative_luminance(a), relative_luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def tint(value, amount, base):
    """Mix value towards base by amount (0..1)."""
    a, b = rgb(value), rgb(base)
    return "#%02x%02x%02x" % tuple(round(a[i] + (b[i] - a[i]) * amount) for i in range(3))


def alpha(value, a):
    r, g, b = rgb(value)
    return "rgba(%d, %d, %d, %s)" % (r, g, b, a)


# --------------------------------------------------------------------------- #
# theme assembly
# --------------------------------------------------------------------------- #
def build(colour, mode):
    p = PALETTES[colour]
    dark = mode == "dark"
    accent = p["accent"] if dark else p["deep"]
    page = p["page"] if dark else p["page_light"]

    if dark:
        text = "#e8eef7"
        alt_text = tint(page, 0.55, "#dbe6f5")
        disabled = tint(page, 0.55, "#aab8ca")
        header_fg = "#f2f7ff"
        surface_a = 0.56          # glass alpha over the wallpaper
        strong_surface_a = 0.72
        border = alpha(accent, 0.30)
        alt_border = alpha(accent, 0.18)
        table_stripe = alpha("#ffffff", 0.035)
        hover = alpha(accent, 0.12)
        shadow = "0 10px 30px rgba(0, 0, 0, 0.45)"
        scrim = "rgba(3, 5, 9, 0.45)"
        scrim2 = "rgba(3, 5, 9, 0.3)"
        link = p["accent"]
    else:
        text = "#16202e"
        alt_text = tint(page, 0.45, "#5b6b80")
        disabled = "#6b7787"          # still ~4.6:1 on white glass
        header_fg = "#ffffff"
        surface_a = 0.80
        strong_surface_a = 0.92
        border = alpha(p["deep"], 0.45)
        alt_border = alpha(p["deep"], 0.20)
        table_stripe = alpha(p["deep"], 0.045)
        hover = alpha(p["deep"], 0.08)
        shadow = "0 10px 26px rgba(15, 23, 42, 0.12)"
        scrim = "rgba(255, 255, 255, 0.45)"   # keep the art visible; panels carry the contrast
        scrim2 = "rgba(255, 255, 255, 0.55)"
        link = p["deep"]

    glass = alpha(page if dark else "#ffffff", surface_a)
    glass_strong = alpha(page if dark else "#ffffff", strong_surface_a)
    header_bg = alpha(parent_header(dark, p), 0.92 if dark else 0.94)

    vars_ = {
        # --- text ------------------------------------------------------------
        "--text-color": text,
        "--alt-text-color": alt_text,
        "--disabled-text-color": disabled,
        "--inverse-text-color": "#ffffff" if dark else page,
        "--link-text-color": link,
        "--blockquote-text-color": alt_text,
        # --- background / surfaces ------------------------------------------
        "--background-color": page,
        "--alt-background-color": glass_strong,
        "--opac-background-color": scrim2,
        "--mild-background-color": glass,
        "--usage-bar-background-color": alpha(accent, 0.85),
        "--usage-disk-background-color": alpha(accent, 0.18),
        "--inverse-background-color": tint(page, 0.92, "#ffffff") if dark else page,
        "--radio-background-color": glass_strong,
        "--disabled-input-background-color": alpha(alt_text, 0.12),
        "--table-background-color": "transparent",
        "--table-header-background-color": glass_strong,
        "--hover-table-row-background-color": hover,
        "--dashboard-background-color": glass,
        "--dashboard-title-action-color": alpha(accent, 0.55),
        "--dashboard-icon-color": alpha(accent, 0.30),
        # --- borders ---------------------------------------------------------
        "--border-color": border,
        "--alt-border-color": alt_border,
        "--disabled-border-color": alpha(alt_text, 0.30),
        "--input-border-color": border,
        "--disabled-input-border-color": alpha(alt_text, 0.28),
        "--textarea-border-color": border,
        "--inverse-border-color": alpha(text, 0.25),
        "--table-border-color": border,
        "--table-alt-border-color": table_stripe,
        "--dashboard-border-color": border,
        "--focus-input-border-color": accent,
        # --- header / title --------------------------------------------------
        "--header-text-color": header_fg,
        "--header-text-primary": header_fg,
        "--header-background-color": header_bg,
        "--title-header-background-color": glass_strong,
        # --- footer / misc ---------------------------------------------------
        "--footer-background-color": alpha(page if dark else "#ffffff", 0.92),
        "--footer-text": alt_text,
        "--hr-color": border,
        "--small-shadow": shadow,
        "--scrollbar-color": alpha(accent, 0.55),
        "--scrollbar-hover-color": accent,
        "--bg-opacity-10": alpha(accent, 0.12),
        "--bg-opacity-30": alpha(accent, 0.30),
        "--checkbox-color": accent,
        "--checkbox-hover-color": tint(accent, 0.3, "#ffffff"),
        "--brand-orange": p["strong"],
        "--brand-red": "#e22828",
        # --- buttons / inputs ------------------------------------------------
        "--button-border": border,
        "--button-text-color": link,
        "--button-background": glass,
        "--button-background-size": "cover",
        "--hover-button-border": accent,
        "--hover-button-text-color": text,
        "--hover-button-background": glass_strong,
        "--input-bg-color": glass,
        "--focus-input-bg-color": glass_strong,
        "--focus-input-background-color": glass_strong,
        "--shade-bg-color": glass_strong,
        # --- dynamix widgets -------------------------------------------------
        "--dynamix-ui-dropdownchecklist-color": text,
        "--dynamix-ui-dropdownchecklist-color-alt1": alt_text,
        "--dynamix-ui-dropdownchecklist-color-alt2": disabled,
        "--dynamix-ui-dropdownchecklist-dropcontainer-border-color": border,
        "--dynamix-ui-state-active-border-color": accent,
        "--dynamix-sweet-alert-text-color": text,
        "--dynamix-sweet-alert-icon-bg-color": glass_strong,
        "--dynamix-tablesorter-thead-row-border-color": border,
        "--dynamix-tablesorter-thead-th-text-color": alt_text,
        "--dynamix-tablesorter-thead-th-bg-color": glass_strong,
        "--dynamix-tablesorter-tbody-row-bg-color": "transparent",
        "--dynamix-tablesorter-tbody-row-alt-bg-color": table_stripe,
        "--dynamix-tablesorter-tbody-row-border-color": alt_border,
        "--dynamix-select-bg-color": glass_strong,
        "--dynamix-select-box-shadow": shadow,
        "--dynamix-select-disabled-bg-color": alpha(alt_text, 0.14),
        "--dynamix-box-text-color": text,
    }

    return render(colour, mode, dark, p, vars_, scrim, scrim2, accent)


def parent_header(dark, p):
    """Header surface: deep accent in light, deep page tint in dark."""
    return tint(p["page"], 0.55, p["deep"]) if dark else p["deep"]


def render(colour, mode, dark, p, vars_, scrim, scrim2, accent):
    name = f"{NAMES[colour]} {'Dark' if dark else 'Light'}"
    lines = [
        "/* =====================================================================",
        f"   Unraid glass theme: {name}",
        "",
        "   Generated by generate.py - edit PALETTES there, not this file.",
        f"   Palette: Tailwind CSS 3 colour scale (MIT), accent {p['accent']}.",
        "   No stylesheet from another theme project is copied; tokens follow the",
        "   contract of the shipped azure.css (see THIRD_PARTY.md).",
        "   ===================================================================== */",
        "",
        ":root {",
        f"    --theme-dark-mode: {1 if dark else 0};",
        "",
        "    /* ---- Unraid glass theme tokens ---- */",
        f"    --ut-accent: {accent};",
        f"    --ut-surface: {vars_['--mild-background-color']};",
        f"    --ut-surface-strong: {vars_['--alt-background-color']};",
        f"    --ut-wallpaper: url('{WALLPAPER.format(colour=colour)}');",
        f"    --ut-scrim: {scrim};",
        "",
        "    /* ---- text ---- */",
    ]
    for key, value in vars_.items():
        lines.append(f"    {key}: {value};")

    lines += [
        "}",
        "",
        "/* Wallpaper: a scrim over the generated scene keeps text contrast intact",
        "   and stops the image from competing with tables in the middle of the",
        "   screen. Fixed so long pages do not slide the horizon around. */",
        "body {",
        "    background-image:",
        "        linear-gradient(var(--ut-scrim), var(--ut-scrim)),",
        "        var(--ut-wallpaper);",
        "    background-size: cover, cover;",
        "    background-position: center, center;",
        "    background-attachment: fixed;",
        "    background-repeat: no-repeat;",
        "}",
        "",
        "/* Glass on the containers that still live in the light DOM. Unraid 7.3",
        "   renders the dashboard with shadow-DOM web components, so only variables",
        "   reach inside those - which is why the whole palette above is tokens. */",
        "#header, #menu, #displaybox, #footer,",
        "table.tablesorter thead tr th,",
        "div.ui-dialog, .sweet-alert {",
        "    backdrop-filter: blur(14px) saturate(140%);",
        "    -webkit-backdrop-filter: blur(14px) saturate(140%);",
        "}",
        "",
        "#displaybox {",
        "    border: 1px solid var(--border-color);",
        "    border-radius: 10px;",
        "    box-shadow: var(--small-shadow);",
        "}",
        "",
        "#header {",
        "    border-bottom: 1px solid var(--border-color);",
        "}",
        "",
        "#menu .nav-item:hover, #menu .nav-item.active {",
        "    background-color: var(--hover-table-row-background-color);",
        "    border-radius: 6px;",
        "}",
        "",
        "input[type=text], input[type=password], input[type=number],",
        "input[type=email], select, textarea {",
        "    background-color: var(--input-bg-color);",
        "    border: 1px solid var(--input-border-color);",
        "    border-radius: 6px;",
        "}",
        "",
        "input[type=text]:focus, input[type=password]:focus, textarea:focus {",
        "    background-color: var(--focus-input-bg-color);",
        "    border-color: var(--focus-input-border-color);",
        "}",
        "",
        "button, input[type=button], input[type=submit], .button {",
        "    background-color: var(--button-background);",
        "    border: 1px solid var(--button-border);",
        "    color: var(--button-text-color);",
        "    border-radius: 6px;",
        "}",
        "",
        "button:hover, input[type=button]:hover, input[type=submit]:hover, .button:hover {",
        "    background-color: var(--hover-button-background);",
        "    border-color: var(--hover-button-border);",
        "    color: var(--hover-button-text-color);",
        "}",
        "",
        "a, a:link, a:visited { color: var(--link-text-color); }",
        "",
        "::-webkit-scrollbar { width: 10px; height: 10px; }",
        "::-webkit-scrollbar-thumb {",
        "    background: var(--scrollbar-color);",
        "    border-radius: 6px;",
        "}",
        "::-webkit-scrollbar-thumb:hover { background: var(--scrollbar-hover-color); }",
        "::-webkit-scrollbar-track { background: transparent; }",
        "",
        "/* The login screen is its own layout: no menu, one card. */",
        "body.login #displaybox, #displaybox.login {",
        "    background-color: var(--ut-surface-strong);",
        "    border-radius: 14px;",
        "    padding: 24px 28px;",
        "}",
        "",
    ]
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", default=None)
    here = pathlib.Path(__file__).resolve().parent
    outdir = here / "themes"
    outdir.mkdir(exist_ok=True)
    names = ap.parse_args(argv).only or list(PALETTES)
    for colour in names:
        for mode in ("dark", "light"):
            css = build(colour, mode)
            path = outdir / f"{colour}-{mode}.css"
            path.write_text(css, encoding="utf-8", newline="\n")
            p = PALETTES[colour]
            fg = "#e8eef7" if mode == "dark" else "#16202e"
            bg = p["page"] if mode == "dark" else p["page_light"]
            ratio = contrast(fg, bg)
            flag = "OK" if ratio >= 4.5 else "LOW"
            print(f"{path.name:20} {len(css):6} bytes   text contrast {ratio:5.2f}:1 {flag}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
