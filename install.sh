#!/bin/bash
# Install the glass themes on an Unraid box.
#
#   ./install.sh            copy themes to flash + make them survive reboots
#   ./install.sh --dry-run  show what would happen
#
# Unraid serves /webGui/styles/themes/*.css from the RAM root, so a theme file
# dropped there disappears on reboot. This script keeps the master copy on the
# flash drive (/boot/config/plugins/unraid-glass-themes) and appends one line to
# /boot/config/go that copies it back at boot.
set -eu

SRC="$(cd "$(dirname "$0")" && pwd)"
DEST_BOOT="/boot/config/plugins/unraid-glass-themes"
DEST_RUN="/usr/local/emhttp/webGui/styles/themes"
GO="/boot/config/go"
MARK="# unraid-glass-themes"
DRY=0
[ "${1:-}" = "--dry-run" ] && DRY=1

run() { if [ "$DRY" = 1 ]; then echo "would: $*"; else "$@"; fi; }

[ "$(id -u)" = 0 ] || { echo "run as root" >&2; exit 1; }
[ -d "$DEST_RUN" ] || { echo "not an Unraid box: $DEST_RUN missing" >&2; exit 1; }
[ -d "$SRC/native" ] || { echo "native/ missing - run generate.py first" >&2; exit 1; }

echo "== copying themes to flash ($DEST_BOOT)"
run mkdir -p "$DEST_BOOT/assets"
run cp -f "$SRC"/native/*.css "$DEST_BOOT/"
run cp -f "$SRC"/themes/assets/*.jpg "$DEST_BOOT/assets/"

echo "== installing into the running webGUI ($DEST_RUN)"
run cp -f "$SRC"/native/*.css "$DEST_RUN/"
run mkdir -p "$DEST_RUN/assets"
run cp -f "$SRC"/themes/assets/*.jpg "$DEST_RUN/assets/"

if grep -qF "$MARK" "$GO" 2>/dev/null; then
    echo "== $GO already has the restore line"
else
    echo "== adding the restore line to $GO (backing it up first)"
    if [ "$DRY" = 1 ]; then
        echo "would append: $MARK + cp -f $DEST_BOOT/*.css $DEST_RUN/"
    else
        cp -f "$GO" "$GO.bak-glass-$(date +%Y%m%d-%H%M%S)"
        {
            echo "$MARK"
            echo "mkdir -p $DEST_RUN/assets"
            echo "cp -f $DEST_BOOT/*.css $DEST_RUN/ 2>/dev/null"
            echo "cp -f $DEST_BOOT/assets/*.jpg $DEST_RUN/assets/ 2>/dev/null"
        } >> "$GO"
    fi
fi

cat <<'EOF'

Done. In the WebUI go to Settings -> Display Settings -> Theme and pick one:

    Black Blue     White Blue
    Black Green    White Green
    Black Red      White Red
    Black Purple   White Purple
    Black Orange   White Orange
    Black Space    White Space
    Black Pink     White Pink
    Black Yellow   White Yellow

"Black" = top navigation, dark. "White" = top navigation, light. The prefix is
what makes Unraid pick the layout and the dark/light flag - it only knows black,
white, gray and azure. Swap the prefix to gray (sidebar, dark) or azure (sidebar,
light) if you prefer the sidebar layout.

The wallpaper lives in webGui/styles/themes/assets/ - swap in your own image by
keeping the filename.
EOF
