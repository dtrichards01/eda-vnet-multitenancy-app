#!/bin/bash
# Greps the EDA UI JavaScript bundles for a pattern (read-only; no auth needed for static assets).
# Usage: tnt-ui-grep.sh <regex> [context-chars]
set -eu
PAT=${1:?regex}
CTX=${2:-160}
SSH=/tmp/k0r4_key_tntuigrep
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "PAT='$PAT' CTX='$CTX' bash -s" << 'REMOTE'
set -eu
EDA=https://100.124.186.55
D=/tmp/eda-ui-js2
mkdir -p "$D"
if ! ls "$D"/*.js > /dev/null 2>&1; then
  for u in /ui/app/main /ui/ /; do
    curl -skL "$EDA$u" -o "$D/index.html" -w "index $u -> %{http_code} %{url_effective} %{size_download}\n"
    grep -q -E '\.js' "$D/index.html" && break
  done
  grep -o -E '(src|href)="[^"]+"' "$D/index.html" | head -8
  for s in $(grep -o -E '(src|href)="[^"]+\.js"' "$D/index.html" | sed -E 's/^(src|href)="//; s/"$//'); do
    case "$s" in http*) u="$s" ;; /*) u="$EDA$s" ;; *) u="$EDA/ui/app/$s" ;; esac
    curl -sk "$u" -o "$D/$(basename "$s")"
  done
  for round in 1 2; do
    for f in "$D"/*.js; do
      for c in $(grep -o -E '"\.?/?(assets/)?[A-Za-z0-9_.-]+\.js"' "$f" | tr -d '"' | sed 's#^\./##' | sort -u); do
        b=$(basename "$c"); [ -s "$D/$b" ] && continue
        for base in "$EDA/assets/" "$EDA/"; do
          curl -skf "$base$b" -o "$D/$b" && break || rm -f "$D/$b"
        done
      done
    done
  done
fi
echo "bundles: $(ls "$D"/*.js 2>/dev/null | wc -l)"
grep -o -h -E ".{0,$CTX}($PAT).{0,$CTX}" "$D"/*.js | sort -u | head -40
REMOTE
