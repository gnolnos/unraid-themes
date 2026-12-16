#!/bin/bash
# Remove the glass themes from a running Unraid box.
#
#   ./uninstall.sh --yes     really do it
#   ./uninstall.sh           show what would be removed
#
# Removes: the theme sheets and their wallpapers from the running webGUI and from
# the flash copy, plus the restore line this repo appended to /boot/config/go.
# Before writing /boot/config/go it keeps a timestamped backup next to it.
set -eu

DEST_BOOT="/boot/config/plugins/unraid-glass-themes"
DEST_RUN="/usr/local/emhttp/webGui/styles/themes"
GO="/boot/config/go"
MARK="# unraid-glass-themes"
YES=0
[ "${1:-}" = "--yes" ] && YES=1

[ "$(id -u)" = 0 ] || { echo "run as root" >&2; exit 1; }

echo "themes to remove (flash):"
ls -1 "$DEST_BOOT"/*.css 2>/dev/null || echo "  (none on flash)"
echo "themes to remove (runtime): black-*.css white-*.css from this repo"
echo "wallpapers: $(ls -1 "$DEST_BOOT"/assets/*.jpg 2>/dev/null | wc -l)"
echo "go file:    strip the '$MARK' block"

if [ "$YES" != 1 ]; then
    echo
    echo "nothing removed - re-run with --yes"
    exit 0
fi

# Drop the marker line and the three lines it introduced. Never touch anything
# else in go - that file is what starts the array.
if [ -f "$GO" ] && grep -qF "$MARK" "$GO"; then
    cp -f "$GO" "$GO.bak-unraid-glass-$(date +%Y%m%d-%H%M%S)"
    awk -v m="$MARK" 'index($0,m)==1 {skip=3; next} skip>0 {skip--; next} {print}' "$GO" > "$GO.new"
    cat "$GO.new" > "$GO"
    rm -f "$GO.new"
    echo "go: marker block removed"
fi

# Only names this repo creates. black.css / white.css / gray.css / azure.css are
# Unraid's own themes and must survive.
rm -f "$DEST_RUN"/black-*.css "$DEST_RUN"/white-*.css 2>/dev/null || true
rm -f "$DEST_RUN"/{blue,green,red,purple,orange,space,pink,yellow}-{dark,light}.css 2>/dev/null || true
rm -f "$DEST_RUN"/assets/epic-calm-*.jpg 2>/dev/null || true
rm -rf "$DEST_BOOT"

echo "removed. switch the theme in Settings -> Display Settings back to black/azure/white."
