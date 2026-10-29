#!/bin/bash
# Remove the bootstrapped allocation pools a tenant does not use, keeping only tenancy-evi/vni/tunnel-index-pool.
# Runs as admin in one transaction per tenant namespace.
# Usage: tnt-trim-pools.sh dry|apply [namespaces]   (default "tenant-a tenant-b")
set -eu
MODE=$1
NSS=${2:-tenant-a tenant-b}
SSH=/tmp/k0r4_key_tnttrim
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "MODE=$MODE NSS='$NSS' bash -s" << 'REMOTE'
set -eu
K="kubectl --context admin@eda-compute-cluster"
export EDA=https://100.124.186.55
KC=$EDA/core/httpproxy/v1/keycloak
KCU=$($K -n eda-system get secret keycloak-admin-secret -o jsonpath='{.data.username}' | base64 -d)
KCP=$($K -n eda-system get secret keycloak-admin-secret -o jsonpath='{.data.password}' | base64 -d)
ADM=$(curl -sk "$KC/realms/master/protocol/openid-connect/token" \
  --data-urlencode grant_type=password --data-urlencode client_id=admin-cli \
  --data-urlencode "username=$KCU" --data-urlencode "password=$KCP" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("access_token",""))')
CID=$(curl -sk -H "Authorization: Bearer $ADM" "$KC/admin/realms/eda/clients?clientId=eda" | python3 -c 'import json,sys; print(json.load(sys.stdin)[0]["id"])')
export CSEC=$(curl -sk -H "Authorization: Bearer $ADM" "$KC/admin/realms/eda/clients/$CID/client-secret" | python3 -c 'import json,sys; print(json.load(sys.stdin)["value"])')
export POOLS=$(for ns in $NSS; do for k in IndexAllocationPool:indexallocationpools IPAllocationPool:ipallocationpools IPInSubnetAllocationPool:ipinsubnetallocationpools SubnetAllocationPool:subnetallocationpools; do
  $K -n "$ns" get "${k#*:}.core.eda.nokia.com" -o jsonpath="{range .items[*]}$ns ${k%%:*} {.metadata.name}{\"\\n\"}{end}"; done; done)
python3 << 'PY'
import json, os, ssl, time, urllib.parse, urllib.request, urllib.error
EDA = os.environ["EDA"]; CSEC = os.environ["CSEC"]; MODE = os.environ["MODE"]
KEEP = {"tenancy-evi-pool", "tenancy-vni-pool", "tenancy-tunnel-index-pool"}
ctx = ssl._create_unverified_context()
data = urllib.parse.urlencode({"grant_type": "password", "client_id": "eda", "client_secret": CSEC,
                               "scope": "openid", "username": "admin", "password": "admin"}).encode()
with urllib.request.urlopen(urllib.request.Request(EDA + "/core/httpproxy/v1/keycloak/realms/eda/protocol/openid-connect/token", data=data), context=ctx, timeout=60) as r:
    TOK = json.loads(r.read().decode())["access_token"]
def call(method, path, body=None):
    req = urllib.request.Request(EDA + path, method=method, data=None if body is None else json.dumps(body).encode(),
                                 headers={"Authorization": "Bearer " + TOK, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=60) as r:
            raw = r.read().decode(); return r.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:400]
by_ns = {}
for line in os.environ["POOLS"].split("\n"):
    if line.strip():
        ns, kind, name = line.split()
        by_ns.setdefault(ns, []).append((kind, name))
for ns, pools in by_ns.items():
    drop = [(k, n) for k, n in pools if n not in KEEP]
    print("== %s: keep %s; remove %d: %s" % (ns, sorted(n for _, n in pools if n in KEEP), len(drop), ", ".join(n for _, n in drop)))
    crs = [{"type": {"delete": {"gvk": {"group": "core.eda.nokia.com", "version": "v1", "kind": k}, "name": n, "namespace": ns}}} for k, n in drop]
    if not crs:
        continue
    st, res = call("POST", "/core/transaction/v2", {"crs": crs, "description": "tenancy: remove unused bootstrapped pools from " + ns, "dryRun": MODE != "apply"})
    tid = res.get("id") if isinstance(res, dict) else None
    if not tid:
        print("  POST", st, res); continue
    for _ in range(60):
        _, s = call("GET", "/core/transaction/v2/result/summary/%s" % tid)
        if isinstance(s, dict) and str(s.get("state", "")).lower() in ("complete", "failed"): break
        time.sleep(2)
    print("  txn %s %s %s" % (tid, "(dry run)" if MODE != "apply" else "", "OK" if s.get("success") else "FAILED"))
    if not s.get("success"):
        _, ex = call("GET", "/core/transaction/v2/result/execution/%s" % tid)
        print("  ", json.dumps(ex)[:1200])
PY
REMOTE
