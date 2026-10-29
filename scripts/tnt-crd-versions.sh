#!/bin/bash
# Read-only: served versions for CRDs whose name matches a regex.
# Usage: tnt-crd-versions.sh <regex>
set -eu
PAT=${1:?regex}
SSH=/tmp/k0r4_key_tntcrdver
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "PAT='$PAT' bash -s" << 'REMOTE'
set -eu
K="kubectl --context admin@eda-compute-cluster"
for c in $($K get crd -o name | sed 's#.*/##' | grep -i -E "$PAT"); do
  echo "$c $($K get crd "$c" -o jsonpath='{range .spec.versions[?(@.served==true)]}{.name}{" "}{end}')"
done
REMOTE
