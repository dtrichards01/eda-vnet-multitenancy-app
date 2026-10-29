#!/bin/bash
# List the allocation pools in a namespace (all four pool kinds), with segments.
# Usage: tnt-pools.sh [namespace]   (default tenant-a)
set -eu
NS=${1:-tenant-a}
SSH=/tmp/k0r4_key_tntpools
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "NS=$NS bash -s" << 'REMOTE'
K="kubectl --context admin@eda-compute-cluster"
for kind in indexallocationpools ipallocationpools ipinsubnetallocationpools subnetallocationpools; do
  echo "== $kind"
  $K -n "$NS" get "$kind.core.eda.nokia.com" -o jsonpath='{range .items[*]}{.metadata.name}{"  "}{.spec.segments}{"\n"}{end}' 2>&1 | cut -c1-160
done
REMOTE
