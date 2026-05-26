#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -ne 1 ]; then
  echo "Usage: bash scripts/restore_chroma.sh /path/to/backup-folder"
  exit 2
fi

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$1"
DST="$ROOT/rag/chroma_data"

if [ ! -d "$SRC" ]; then
  echo "Backup folder does not exist: $SRC"
  exit 1
fi

rm -rf "$DST"
cp -R "$SRC" "$DST"
echo "Restore completed from $SRC"
