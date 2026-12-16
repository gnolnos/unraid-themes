# unraid-glass-themes

Glass themes for the unRAID 7.x WebUI: a deep sci-fi wallpaper under frosted
panels, with the accent colour doing the work. Eight colours, each in a dark and
a light sheet (16 themes), all generated from one palette table.

These are **native Dynamix themes**: drop the CSS in and the theme appears in
*Settings → Display Settings → Theme*. No plugin and no JavaScript. Authenticated
pages are themed; the login page keeps Unraid's own design (it does not load a
theme sheet at all — see below).

![sheet](docs/sheet.jpg)

## Colours

| Theme | Dark accent | Feels like |
|---|---|---|
| Blue | `#60a5fa` | cool cockpit, the default pick |
| Green | `#a3e635` | terminal / homelab green |
| Red | `#f87171` | alert-red, warm page tint |
| Purple | `#c084fc` | neon violet, the loudest one |
| Orange | `#fb923c` | amber instrument panel |
| Space | `#7dd3fc` | graphite + cyan, coldest and calmest |
| Pink | `#f9a8d4` | magenta glow, playful |
| Yellow | `#fbbf24` | bumblebee amber |

Every colour ships twice: `native/black-<colour>.css` (dark, top navigation) and
`native/white-<colour>.css` (light, top navigation) — those are the ones the
dropdown lists, and the prefix is what Unraid reads. `themes/<colour>-<mode>.css`
holds the same CSS without the prefix, for pasting into a CSS-injection plugin.
The light sheets keep the wallpaper under a white scrim, so the art is still
visible while text stays readable.

## Install

```bash
scp -r unraid-glass-themes root@tower:/tmp/ && ssh root@tower '/tmp/unraid-glass-themes/install.sh'
```

`install.sh` copies the sheets and wallpapers into the running webGUI **and** into
`/boot/config/plugins/unraid-glass-themes`, then appends a marked restore block to
`/boot/config/go` so the themes come back after a reboot. It is idempotent — run it
again after a WebUI update or after `git pull`.

Then pick a theme in *Settings → Display Settings → Theme*. Switch back to
`black` / `azure` / `white` to undo.

Uninstall: `./uninstall.sh --yes` (it backs up `/boot/config/go` first).

## What Unraid 7.3 actually allows

Read from the shipped PHP, then verified against a live box:

- `ThemeHelper::__construct()` does `strtok($theme, '-')` and then only knows
  `black`, `white`, `gray`, `azure`. Those four decide the layout class and the
  dark/light flag. A file named `blue-dark` classifies as `blue`: no layout class,
  no dark flag. **That is why the files are prefixed** — `black-<colour>` gets the
  top-nav dark layout, `white-<colour>` the top-nav light one. Swap in `gray-`
  (sidebar dark) or `azure-` (sidebar light) if you prefer the sidebar layout.
- `web-components-extractor.php` sets `--theme-dark-mode` with
  `in_array($theme, ['gray','black'], true)` — an exact match on the whole theme
  name. A custom name can never match, so every generated sheet bakes its own
  values into `.unapi` instead of relying on a `.dark` class that never arrives.
- The dashboard components are Tailwind-based and define 44 `--ui-*` tokens on
  `.unapi`. Inheriting a value from `:root` is not enough — their own rule shadows
  it, so each sheet also sets `--ui-color-primary-*` / `--ui-color-neutral-*` and
  the `--ui-bg/-border/-text` set on `html .unapi, html .unapi.dark, html .unapi.light`.
  Measured on a live 7.3.5 box: `--ui-color-primary-500` resolves to the theme's
  accent instead of Unraid's stock orange, `--ui-bg` to the theme's translucent
  panel colour.
- The login page does **not** include `webGui/styles/themes/<theme>.css` (checked:
  zero references in the anonymous HTML), and everything under `/webGui/styles/themes/`
  is behind the session gate, so the login screen cannot be themed this way.

## Why this is only custom properties

Unraid 7.3 renders the dashboard with web components that use shadow DOM. A
stylesheet cannot reach inside those: no selector gets in. Custom properties *do*
inherit across the shadow boundary, which is why each theme is basically 82
variables plus a handful of rules for the parts that are still light DOM
(`#header`, `#menu`, `#displaybox`, `table.tablesorter`, buttons, inputs, dialogs,
scrollbars, login box).

The variable names come from `webGui/styles/default-base.css` and
`default-dynamix.css` — the same contract the shipped `azure.css` uses; that file
was read as the reference, not copied.

## Editing

```bash
python3 generate.py                 # all 8 colours x 2 modes -> themes/
python3 generate.py --only blue red # a subset
python3 build_preview.py            # preview.html: flip through all 16
```

Change a palette in `PALETTES` in `generate.py` (accent / strong / deep / page /
page_light) and re-run. Wallpapers come from `themes/assets/epic-calm-<colour>.jpg`
— replace the file, keep the name, and the theme picks it up (they are drawn from
scratch by the same numpy + Pillow generator used for the MOS plugin, so there is
no stock photography in here).

`generate.py` prints the measured text contrast for each sheet; anything under
4.5:1 gets a `LOW` flag so a new palette cannot quietly ship unreadable.

## Layout

```
generate.py            palette table -> themes/*.css + native/*.css
build_preview.py       preview.html (mock WebUI, all 16 themes)
native/<layout>-<c>.css dropdown-installable (prefix matters)
themes/<c>-<mode>.css   same CSS, paste-ready for injection
themes/assets/*.jpg     the 8 wallpapers
install.sh             flash copy + /boot/config/go restore line
uninstall.sh           undo, with a backup of go
```

## Licence

MIT — see `LICENSE`. Third-party notes (Tailwind colour scale, inspiration
credit) in `THIRD_PARTY.md`.
