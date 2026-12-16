# unraid-glass-themes

Glass themes for the unRAID 7.x WebUI: a deep sci-fi wallpaper under frosted
panels, with the accent colour doing the work. Eight colours, each in a dark and
a light sheet (16 themes), all generated from one palette table.

These are **native Dynamix themes** — drop the CSS in and the theme appears in
*Settings → Display Settings → Theme*, login screen included. No plugin and no
JavaScript.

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

Every colour ships as `<colour>-dark.css` and `<colour>-light.css`. The light
sheets keep the same wallpaper under a 74 % white scrim, so the art is still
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
generate.py            palette table -> themes/*.css
build_preview.py       preview.html (mock WebUI, all 16 themes)
themes/<c>-<mode>.css   82 tokens + glass rules + wallpaper
themes/assets/*.jpg     the 8 wallpapers
install.sh             flash copy + /boot/config/go restore line
uninstall.sh           undo, with a backup of go
```

## Licence

MIT — see `LICENSE`. Third-party notes (Tailwind colour scale, inspiration
credit) in `THIRD_PARTY.md`.
