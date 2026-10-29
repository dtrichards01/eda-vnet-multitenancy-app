#!/bin/bash
# Read-only: Namespace CRD spec schema and how bootstrap resources are labelled.
set -eu
SSH=/tmp/k0r4_key_nss
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "bash -s" << 'REMOTE'
K="kubectl --context admin@eda-compute-cluster"
$K get crd namespaces.core.eda.nokia.com -o json | python3 -c '
import json, sys
d = json.load(sys.stdin)
for v in d["spec"]["versions"]:
    print("== version", v["name"])
    print(json.dumps(v["schema"]["openAPIV3Schema"]["properties"].get("spec"), indent=1))
'
echo "== bootstrap-labelled pools in eda-system / base"
for ns in eda-system eda clab-srl-leaf-spine-dcgw; do
  echo "-- $ns"
  $K get indexallocationpools.core.eda.nokia.com -n $ns -l eda.nokia.com/bootstrap=true -o custom-columns=NAME:.metadata.name,SEG:.spec.segments --no-headers 2>/dev/null | head -30
done
echo "== resources labelled bootstrap in eda-system (kinds)"
for r in indexallocationpools ipallocationpools subnetallocationpools ipinsubnetallocationpools; do
  echo "-- $r: $($K get $r.core.eda.nokia.com -n eda-system -l eda.nokia.com/bootstrap=true --no-headers 2>/dev/null | wc -l)"
done
REMOTE
