#!/bin/bash
# Read-only: client container to leaf-port mapping, client IPs, vnet-3/vnet-4 VLAN selectors,
# and which edge Interfaces those selectors match.
set -eu
SSH=/tmp/k0r4_key_r1c
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "bash -s" << 'REMOTE'
K="kubectl --context admin@eda-compute-cluster"
NS=clab-srl-leaf-spine-dcgw
TOPO=$HOME/3-tier-dci/clab-s-spine-spine-leaf-srl-only.yaml
echo "== clab links with clients ($TOPO)"
grep -E 'client' "$TOPO" | grep -E 'endpoints' | sed 's/^ *//' | head -30
echo "== client IPs"
for c in $(docker ps --format '{{.Names}}' | grep -E '^client-[0-9]+$' | sort -V); do
  printf '  %-10s %s\n' "$c" "$(docker exec "$c" sh -c "ip -4 -br addr show | grep -v '^lo' | grep -v eth0 | tr -s ' ' | tr '\n' ';'" 2>/dev/null)"
done
echo "== vnet VLAN specs"
$K -n $NS get virtualnetworks.services.eda.nokia.com vnet-3 vnet-4 vnet-1 -o json | python3 -c '
import json, sys
for i in json.load(sys.stdin)["items"]:
    for v in i["spec"].get("vlans") or []:
        print("  ", i["metadata"]["name"], v.get("name"), json.dumps(v.get("spec")))
'
echo "== edge Interface labels"
$K -n $NS get interfaces.interfaces.eda.nokia.com -l eda.nokia.com/role=edge -o json | python3 -c '
import json, sys
for i in json.load(sys.stdin)["items"]:
    lab = {k: v for k, v in (i["metadata"].get("labels") or {}).items() if not k.startswith("eda.nokia.com/") or k in ("eda.nokia.com/role",)}
    print("  %-34s %s" % (i["metadata"]["name"], lab))
'
REMOTE
