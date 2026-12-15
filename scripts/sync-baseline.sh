#!/usr/bin/env bash
# Copy the Baseline design system's built CSS and icon sprite into the app.
#
#   scripts/sync-baseline.sh [path-to-baseline-repo]   (default: ../baseline)
#
# The copies are committed, so the app and its Docker image don't need the
# Baseline repo (or the network) to build. Re-run after Baseline changes.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$(cd "${1:-$ROOT/../baseline}" && pwd)"
DEST="$ROOT/src/tiktok_mp3/static/baseline"

[ -f "$SRC/dist/baseline.css" ] || { echo "No dist/baseline.css in $SRC. Run 'npm run build' there first." >&2; exit 1; }

REV="$(git -C "$SRC" rev-parse --short HEAD 2>/dev/null || echo unknown)"
DIRTY=""
git -C "$SRC" diff --quiet -- dist assets/icons 2>/dev/null || DIRTY=" (with uncommitted changes)"

mkdir -p "$DEST"
{
  echo "/* Baseline ${REV}${DIRTY}: copied from dist/baseline.css by scripts/sync-baseline.sh. Do not edit here. */"
  cat "$SRC/dist/baseline.css"
} > "$DEST/baseline.css"
install -m 644 "$SRC/assets/icons/sprite.svg" "$DEST/sprite.svg"
chmod 644 "$DEST/baseline.css"

echo "Synced Baseline ${REV}${DIRTY} into ${DEST#$ROOT/}"
