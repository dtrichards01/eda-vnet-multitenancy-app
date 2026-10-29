#!/bin/bash
# Read-only: show which edge ports, VLANs and subnets each Platform VNET in clab-srl-leaf-spine-dcgw uses.
set -eu
SSH=/tmp/k0r4_key_r1v
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "bash -s" << 'REMOTE'
K="kubectl --context admin@eda-compute-cluster"
NS=clab-srl-leaf-spine-dcgw
$K -n $NS get virtualnetworks.services.eda.nokia.com -o json | python3 -c '
import json, sys
for i in json.load(sys.stdin)["items"]:
    s = i["spec"]
    print("==", i["metadata"]["name"], "labels", i["metadata"].get("labels"))
    for bd in s.get("bridgeDomains") or []:
        b = bd.get("spec") or {}
        print("   BD", bd.get("name"), "type", b.get("type"), "evi", b.get("evi"), "vni", b.get("vni"))
    for bi in s.get("bridgeInterfaces") or []:
        b = bi.get("spec") or {}
        print("   BI", bi.get("name"), "if", b.get("interface"), "vlan", b.get("vlanID"), "bd", b.get("bridgeDomain"))
    for v in s.get("vlans") or []:
        b = v.get("spec") or {}
        print("   VLAN", v.get("name"), "vlan", b.get("vlanID"), "bd", b.get("bridgeDomain"), "sel", b.get("interfaceSelector"))
    for irb in s.get("irbInterfaces") or []:
        b = irb.get("spec") or {}
        print("   IRB", irb.get("name"), "bd", b.get("bridgeDomain"), "router", b.get("router"), "ip", [a.get("ipv4Address", {}).get("ipPrefix") for a in b.get("ipAddresses") or []])
    for r in s.get("routers") or []:
        print("   ROUTER", r.get("name"))
'
echo "== standalone BridgeInterfaces"
$K -n $NS get bridgeinterfaces.services.eda.nokia.com -o json | python3 -c '
import json, sys
for i in json.load(sys.stdin)["items"]:
    s = i["spec"]; own = [o.get("kind") + "/" + o.get("name") for o in i["metadata"].get("ownerReferences") or []]
    print("  ", i["metadata"]["name"], s.get("interface"), s.get("vlanID"), s.get("bridgeDomain"), own)
' | head -40
REMOTE
