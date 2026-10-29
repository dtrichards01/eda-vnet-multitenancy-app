#!/bin/bash
# Read-only: find what writes firewall.eda.labs FirewallReports and its poll interval settings.
set -eu
SSH=/tmp/k0r4_key_fwr
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "bash -s" << 'REMOTE'
K="kubectl --context admin@eda-compute-cluster"
echo "== firewall app manifest"
$K -n eda-system get manifest firewall.eda.labs -o jsonpath='{.metadata.annotations.appstore\.eda\.nokia\.com/version-value}{"  "}{.spec.image}{"\n"}' 2>/dev/null
echo "== workloads mentioning firewall"
$K get deploy,sts -A 2>/dev/null | grep -i firewall
echo "== firewall CRDs"
$K get crd | grep -i firewall.eda.labs
echo "== FirewallReport (fortigate) managedFields managers + generation"
$K -n clab-pan-d3l get firewallreports.firewall.eda.labs fortigate -o json 2>/dev/null | python3 -c '
import json, sys
d = json.load(sys.stdin)
print(" generation", d["metadata"].get("generation"))
for m in d["metadata"].get("managedFields", []):
    print(" ", m.get("manager"), m.get("operation"), m.get("time"), m.get("subresource", ""))
print(" spec keys", sorted((d.get("spec") or {}).keys()))
print(" status keys", sorted((d.get("status") or {}).keys()))
'
echo "== other firewall resources (settings/config) in clab-pan-d3l"
for r in $($K api-resources --api-group=firewall.eda.labs -o name 2>/dev/null); do
  echo "-- $r: $($K -n clab-pan-d3l get $r --no-headers 2>/dev/null | wc -l)"
done
D=$($K get deploy -A -o jsonpath='{range .items[*]}{.metadata.namespace}/{.metadata.name}{"\n"}{end}' | grep -i firewall | head -1)
if [ -n "$D" ]; then
  echo "== $D env/args (names; values only for interval-like keys)"
  $K -n ${D%%/*} get deploy ${D##*/} -o json | python3 -c '
import json, sys
d = json.load(sys.stdin)
for c in d["spec"]["template"]["spec"]["containers"]:
    print(" ", c["name"], "args:", c.get("args"))
    for e in c.get("env", []):
        n = e["name"]; v = e.get("value", "")
        show = any(w in n.lower() for w in ("interval", "period", "poll", "resync", "seconds", "refresh"))
        print("   ", n, v if show else "")
'
  echo "== recent logs"
  $K -n ${D%%/*} logs deploy/${D##*/} --since=2m 2>/dev/null | tail -8 | cut -c1-250
fi
REMOTE
