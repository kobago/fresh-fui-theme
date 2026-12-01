#!/usr/bin/env bash
# Build the FUI themes and install them as a Fresh theme package (no root needed).
# Pick one afterwards with "Select Theme" in the command palette, or set "theme": "fui-cyan" in config.json.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONF="${XDG_CONFIG_HOME:-$HOME/.config}"
DEST="$CONF/fresh/themes/packages/fui-theme"

echo "== build"
python3 "$ROOT/build.py"

echo "== install -> $DEST"
rm -rf "$DEST"
mkdir -p "$DEST/themes"
cp "$ROOT/package.json" "$DEST/"
cp "$ROOT"/themes/fui-*.json "$DEST/themes/"

echo
echo "installed: fui-{cyan,amber,green}"
echo "next: Ctrl+P -> Select Theme -> fui-cyan   (a running Fresh may need a restart)"
