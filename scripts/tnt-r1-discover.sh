#!/bin/bash
# Read-only: find client-facing edge ports in clab-srl-leaf-spine-dcgw, which services use them,
# and where the client containers run.
set -eu
SSH=/tmp/k0r4_key_r1d
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "bash -s" << 'REMOTE'
K="kubectl --context admin@eda-compute-cluster"
NS=clab-srl-leaf-spine-dcgw
echo "== edge TopoLinks (local -> remote)"
$K -n $NS get topolinks.core.eda.nokia.com -o json | python3 -c '
import json, sys
for i in json.load(sys.stdin)["items"]:
    s = i["spec"]
    for l in s.get("links") or []:
        if l.get("type") == "edge" or not l.get("remote"):
            loc = l.get("local") or {}; rem = l.get("remote") or {}
            print("  %-40s %s %s -> %s %s  labels=%s" % (i["metadata"]["name"], loc.get("node"), loc.get("interface"), rem.get("node"), rem.get("interface"), {k: v for k, v in (i["metadata"].get("labels") or {}).items() if "eda.nokia.com/role" in k or "edge" in k}))
'
echo "== Interfaces with a remote endpoint or edge role"
$K -n $NS get interfaces.interfaces.eda.nokia.com -o json | python3 -c '
import json, sys
for i in json.load(sys.stdin)["items"]:
    lab = i["metadata"].get("labels") or {}
    s = i["spec"]
    role = lab.get("eda.nokia.com/role", "")
    if role in ("edge",) or "client" in json.dumps(lab).lower():
        m = [x.get("node") + ":" + x.get("interface") for x in s.get("members") or []]
        print("  %-36s type=%s enc=%s role=%s members=%s" % (i["metadata"]["name"], s.get("type"), s.get("encapType"), role, m))
'
echo "== Platform BridgeInterfaces / VLANs (what uses edge ports today)"
$K -n $NS get bridgeinterfaces.services.eda.nokia.com -o custom-columns=NAME:.metadata.name,IF:.spec.interface,VLAN:.spec.vlanId,BD:.spec.bridgeDomain --no-headers 2>/dev/null | head -40
$K -n $NS get vlans.services.eda.nokia.com -o custom-columns=NAME:.metadata.name,BD:.spec.bridgeDomain,VLAN:.spec.vlanID,SEL:.spec.interfaceSelector --no-headers 2>/dev/null | head -20
$K -n $NS get virtualnetworks.services.eda.nokia.com --no-headers 2>/dev/null | head -20
echo "== client containers (clab) visible from this host"
docker ps --format '{{.Names}}' 2>/dev/null | grep -i -E 'client|host|srv' | head -20 || echo "  (no docker here)"
REMOTE
