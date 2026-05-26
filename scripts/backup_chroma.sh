#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$ROOT/rag/chroma_data"
TS="$(date +%Y%m%d_%H%M%S)"
DST="$ROOT/rag/backups/chroma_$TS"

mkdir -p "$ROOT/rag/backups"
if [ ! -d "$SRC" ]; then
  echo "No chroma data directory found at $SRC"
  exit 1
fi

cp -R "$SRC" "$DST"
echo "Backup created: $DST"
