# Third-party notices

## Code

`generate.py`, `build_preview.py`, `install.sh`, `uninstall.sh` and every file in
`themes/` were written for this repository. No stylesheet, script or asset from
another theme project is copied or redistributed here.

The variable names in the generated sheets (`--background-color`,
`--header-background-color`, `--dynamix-tablesorter-*`, …) are the public theming
contract of the unRAID WebUI, i.e. names that Unraid's own stylesheets define and
consume. Reading `webGui/styles/themes/azure.css` on a licensed install to learn
that contract, and then writing our own values for it, is interoperability, not
copying — none of its rules, comments or assets are reproduced.

## Colour values

Palettes use the **Tailwind CSS 3 colour scale** (`blue-400 #60a5fa`,
`lime-400 #a3e635`, `red-400 #f87171`, `purple-400 #c084fc`, `orange-400 #fb923c`,
`sky-300 #7dd3fc`, `pink-300 #f9a8d4`, `amber-400 #fbbf24`), Licence: MIT,
https://github.com/tailwindlabs/tailwindcss — Copyright (c) Tailwind Labs, Inc.
Colour values are facts rather than protectable expression; they are credited
because that is where they come from.

## Inspiration

[Wh1t3Rose/Unraid-Themes](https://github.com/Wh1t3Rose/Unraid-Themes) is credited
as the inspiration for putting a glass UI over a wallpaper on an unRAID box. That
repository ships **no licence file** ("all rights reserved"), so nothing from it —
no rule, no selector list, no image — appears here, and no fork of it is published
in this repo. Delivery also differs: they require a companion plugin, these are
native Dynamix theme files.

## Wallpapers

`themes/assets/epic-calm-*.jpg` are drawn from scratch by the numpy + Pillow
generator in the MOS plugin repo (`examples/themes/render_futuristic.py`). No stock
photography or third-party artwork.
