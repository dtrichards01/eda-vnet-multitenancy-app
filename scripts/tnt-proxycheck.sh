#!/bin/bash
# Read-only: show NO_PROXY of eda-api (proxy URLs reported only as set/unset) and test keycloak reachability.
set -eu
SSH=/tmp/k0r4_key_pxc
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "bash -s" << 'REMOTE'
K="kubectl --context admin@eda-compute-cluster"
for d in eda-api eda-keycloak; do
  echo "== $d"
  $K -n eda-system get deploy $d -o json | python3 -c '
import json, sys
d = json.load(sys.stdin)
for c in d["spec"]["template"]["spec"]["containers"]:
    for e in c.get("env", []):
        n = e["name"]
        if "proxy" in n.lower():
            v = e.get("value") or ""
            print(" ", c["name"], n, v if n.lower() == "no_proxy" else ("set" if v else "unset"))
'
done
echo "== keycloak pods"
$K -n eda-system get pods | grep -i keycloak
echo "== recent eda-api keycloak errors"
$K -n eda-system logs deploy/eda-api --since=10m 2>/dev/null | grep -iE 'keycloak|GetAdminToken' | tail -5 | cut -c1-300
REMOTE
