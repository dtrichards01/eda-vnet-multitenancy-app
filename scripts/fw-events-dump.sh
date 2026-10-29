#!/bin/bash
# Read-only: print the events and lastChecked of each FirewallReport in clab-pan-d3l.
set -eu
SSH=/tmp/k0r4_key_fwe
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "bash -s" << 'REMOTE'
K="kubectl --context admin@eda-compute-cluster"
$K -n clab-pan-d3l get firewallreports.firewall.eda.labs -o json | python3 -c '
import json, sys
for item in json.load(sys.stdin)["items"]:
    s = item.get("spec") or {}
    print("==", item["metadata"]["name"], "gen", item["metadata"].get("generation"), "lastChecked", s.get("lastChecked"))
    for e in s.get("events") or []:
        print("  ", e)
'
echo "== fwstatus image and source address"
$K -n eda-system get deploy eda-fwstatus -o jsonpath='{.spec.template.spec.containers[0].image}{"\n"}'
REMOTE
