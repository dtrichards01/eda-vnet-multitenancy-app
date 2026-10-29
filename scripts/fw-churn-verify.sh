#!/bin/bash
# Read-only: count FirewallReport writes over WAIT seconds and show the current events.
set -eu
WAIT=${1:-150}
SSH=/tmp/k0r4_key_fwv
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "WAIT=$WAIT bash -s" << 'REMOTE'
K="kubectl --context admin@eda-compute-cluster"
gens() { $K -n clab-pan-d3l get firewallreports.firewall.eda.labs -o jsonpath='{range .items[*]}{.metadata.name}={.metadata.generation}{" "}{end}'; }
A=$(gens); echo "start $A"
sleep "$WAIT"
B=$(gens); echo "after ${WAIT}s $B"
$K -n clab-pan-d3l get firewallreports.firewall.eda.labs -o json | python3 -c '
import json, sys
for item in json.load(sys.stdin)["items"]:
    s = item.get("spec") or {}
    print("==", item["metadata"]["name"], "health", s.get("health"), s.get("operationalState"), "lastChecked", s.get("lastChecked"))
    for e in s.get("events") or []:
        print("  ", e)
'
echo "== collector errors/warnings (last 5m)"
$K -n eda-system logs deploy/eda-fwstatus --since=5m 2>/dev/null | grep -iE '"level":"(error|warn)' | tail -5 | cut -c1-250 || true
REMOTE
