#!/bin/bash
# Read-only: how the Network Client Provider (NCP) is set up, and which namespaces have client-table data.
# Usage: tnt-ncp-inspect.sh
set -eu
SSH=/tmp/k0r4_key_tntncp
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "bash -s" << 'REMOTE'
set -eu
K="kubectl --context admin@eda-compute-cluster"
for c in clientproviders.core.eda.nokia.com clienttables.core.eda.nokia.com networksclientproviderinstances.services.eda.nokia.com; do
  echo "== CRD $c: scope=$($K get crd $c -o jsonpath='{.spec.scope}')"
  $K get crd $c -o json | python3 -c '
import json,sys
c=json.load(sys.stdin); v=[x for x in c["spec"]["versions"] if x.get("storage")][0]
s=v["schema"]["openAPIV3Schema"]["properties"].get("spec",{})
print("   description:", (c["spec"]["versions"][0]["schema"]["openAPIV3Schema"].get("description") or "")[:300].replace("\n"," "))
for k,p in (s.get("properties") or {}).items(): print("   spec.%-24s %s" % (k, (p.get("description") or p.get("type") or "")[:150].replace("\n"," ")))'
done
echo "== instances"
$K get clientproviders.core.eda.nokia.com,clienttables.core.eda.nokia.com -A -o json | python3 -c '
import json,sys
for o in json.load(sys.stdin)["items"]:
    print("  ", o["kind"], o["metadata"].get("namespace"), o["metadata"]["name"], json.dumps(o.get("spec"))[:500])'
REMOTE
