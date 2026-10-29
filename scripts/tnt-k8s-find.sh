#!/bin/bash
# Read-only: lists CRDs whose name matches a regex, with instance counts per namespace.
# Usage: tnt-k8s-find.sh <regex>
set -eu
PAT=${1:?regex}
SSH=/tmp/k0r4_key_tntk8sfind
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "PAT='$PAT' bash -s" << 'REMOTE'
set -eu
K="kubectl --context admin@eda-compute-cluster"
for c in $($K get crd -o name | sed 's#.*/##' | grep -i -E "$PAT"); do
  echo "== $c"
  $K get "$c" -A --no-headers 2>/dev/null | awk '{print $1}' | sort | uniq -c | sed 's/^/   /' | head -12
done
REMOTE
