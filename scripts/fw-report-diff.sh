#!/bin/bash
# Read-only: which FirewallReport spec fields change between two polls.
set -eu
SSH=/tmp/k0r4_key_fwd
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "bash -s" << 'REMOTE'
K="kubectl --context admin@eda-compute-cluster"
for fw in fortigate fortigate-2 palo-alto; do
  $K -n clab-pan-d3l get firewallreports.firewall.eda.labs $fw -o jsonpath='{.spec}' > /tmp/fwr-$fw-1.json
done
sleep 75
for fw in fortigate fortigate-2 palo-alto; do
  $K -n clab-pan-d3l get firewallreports.firewall.eda.labs $fw -o jsonpath='{.spec}' > /tmp/fwr-$fw-2.json
  python3 - "$fw" << 'PY'
import json, sys
fw = sys.argv[1]
a = json.load(open("/tmp/fwr-%s-1.json" % fw)); b = json.load(open("/tmp/fwr-%s-2.json" % fw))
changed = [k for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]
print("%-12s changed: %s" % (fw, changed))
if "interfaces" in changed:
    ai, bi = a.get("interfaces") or [], b.get("interfaces") or []
    print("   interfaces type/len:", type(ai).__name__, len(ai), len(bi))
    pairs = zip(ai, bi) if isinstance(ai, list) else [(ai, bi)]
    for x, y in pairs:
        if x != y:
            if isinstance(x, dict):
                print("   iface", x.get("name"), {k: (x.get(k), y.get(k)) for k in set(x) | set(y) if x.get(k) != y.get(k)})
            else:
                print("   iface", json.dumps(x)[:150], "->", json.dumps(y)[:150])
if "events" in changed:
    print("   events before:", json.dumps(a.get("events"))[:200])
    print("   events after: ", json.dumps(b.get("events"))[:200])
PY
done
rm -f /tmp/fwr-*.json
REMOTE
