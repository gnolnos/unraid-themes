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

# A sheet that is no longer produced by generate.py (renamed, retired) would still
# be in the runtime dir after the copy below - and an old name that Unraid cannot
# classify shows up in the Theme dropdown looking broken. Park it instead of
# deleting it: flash/inject/ is where pasted-ready copies live anyway.
if [ "$DRY" = 1 ]; then
    echo "would park retired sheets in $DEST_BOOT/inject"
else
    mkdir -p "$DEST_BOOT/inject"
    for f in "$DEST_BOOT"/*.css; do
        [ -e "$f" ] || continue
        [ -e "$SRC/native/$(basename "$f")" ] || mv -f "$f" "$DEST_BOOT/inject/"
    done
fi

# Local-only extras. Everything under local/ is yours and stays off the repo, so a
# personal mark never ships to anyone else. logo.css is appended to every sheet
# (the flash copy is the master, so the runtime copy inherits it).
LOGO_MARK="unraid-glass-themes: local logo"
if [ -d "$SRC/local" ]; then
    if [ -f "$SRC/local/logo.css" ]; then
        echo "== adding local/logo.css to every sheet"
        if [ "$DRY" = 1 ]; then
            echo "would append local/logo.css to $(ls -1 "$DEST_BOOT"/*.css 2>/dev/null | wc -l) sheets"
        else
            for f in "$DEST_BOOT"/*.css; do
                grep -qF "$LOGO_MARK" "$f" || cat "$SRC/local/logo.css" >> "$f"
            done
        fi
    fi
    if ls "$SRC"/local/*.png >/dev/null 2>&1; then
        echo "== copying local marks to assets"
        run cp -f "$SRC"/local/*.png "$DEST_BOOT/assets/"
    fi
fi

echo "== installing into the running webGUI ($DEST_RUN)"
run cp -f "$DEST_BOOT"/*.css "$DEST_RUN/"
run mkdir -p "$DEST_RUN/assets"
run cp -f "$DEST_BOOT"/assets/*.jpg "$DEST_RUN/assets/"
run cp -f "$DEST_BOOT"/assets/*.png "$DEST_RUN/assets/"

if grep -qF "$MARK" "$GO" 2>/dev/null; then
    # An older install restored only *.jpg. Rewrite the whole block (it is ours) so
    # a local mark survives a reboot too.
    if ! grep -qF 'assets/* /usr/local/emhttp/webGui/styles/themes/assets/' "$GO"; then
        echo "== widening the assets line in $GO (backing it up first)"
        if [ "$DRY" = 1 ]; then
            echo "would rewrite the restore block to copy the whole assets dir"
        else
            cp -f "$GO" "$GO.bak-glass-$(date +%Y%m%d-%H%M%S)"
            awk -v m="$MARK" 'index($0,m)==1 {skip=3; next} skip>0 {skip--; next} {print}' "$GO" > "$GO.new"
            {
                printf '%s
' "$MARK"
                printf '%s
' "mkdir -p $DEST_RUN/assets"
                printf '%s
' "cp -f $DEST_BOOT/*.css $DEST_RUN/ 2>/dev/null"
                printf '%s
' "cp -f $DEST_BOOT/assets/* $DEST_RUN/assets/ 2>/dev/null"
            } >> "$GO.new"
            cat "$GO.new" > "$GO"
            rm -f "$GO.new"
        fi
    else
        echo "== $GO already has the restore line"
    fi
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
            echo "cp -f $DEST_BOOT/assets/* $DEST_RUN/assets/ 2>/dev/null"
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
