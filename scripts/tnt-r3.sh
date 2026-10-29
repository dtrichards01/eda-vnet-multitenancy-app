#!/bin/bash
# R3 / G7: can a tenant user see, read, revert or restore transactions from other namespaces?
# Creates two harmless probe transactions (admin: IndexAllocationPool r3-probe-pool in the Platform namespace;
# tenant-b: standalone BridgeDomain r3-probe-bd in tenant-b), then acts as tenant-a against them.
# Restore is only ever dry-run. Probes left behind are deleted at the end.
# Usage: tnt-r3.sh
set -eu
SSH=/tmp/k0r4_key_tntr3
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "bash -s" << 'REMOTE'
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
python3 << 'PY'
import json, os, ssl, time, urllib.parse, urllib.request, urllib.error
EDA = os.environ["EDA"]; CSEC = os.environ["CSEC"]
BASE = "clab-srl-leaf-spine-dcgw"
ctx = ssl._create_unverified_context()
def login(user, password):
    data = urllib.parse.urlencode({"grant_type": "password", "client_id": "eda", "client_secret": CSEC,
                                   "scope": "openid", "username": user, "password": password}).encode()
    req = urllib.request.Request(EDA + "/core/httpproxy/v1/keycloak/realms/eda/protocol/openid-connect/token", data=data)
    with urllib.request.urlopen(req, context=ctx, timeout=60) as r:
        return json.loads(r.read().decode()).get("access_token")
def call(tok, method, path, body=None):
    req = urllib.request.Request(EDA + path, method=method, data=None if body is None else json.dumps(body).encode(),
                                 headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=60) as r:
            raw = r.read().decode(); return r.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        raw = e.read().decode()
        try: return e.code, json.loads(raw)
        except Exception: return e.code, raw
def brief(x, n=220):
    s = x if isinstance(x, str) else json.dumps(x); return s if len(s) <= n else s[:n] + " ..."
def wait(tok, tid):
    s = {}
    for _ in range(90):
        st, s = call(tok, "GET", "/core/transaction/v2/result/summary/%s" % tid)
        if st != 200 or (isinstance(s, dict) and str(s.get("state", "")).lower() in ("complete", "failed")): break
        time.sleep(2)
    return s if isinstance(s, dict) else {}
def outcome(tok, st, res):
    tid = res.get("id") if isinstance(res, dict) else None
    if not tid: return "HTTP %s %s" % (st, brief(res))
    s = wait(tok, tid)
    errs = []
    _, ex = call(tok, "GET", "/core/transaction/v2/result/execution/%s" % tid)
    if isinstance(ex, dict):
        errs = [brief(e, 160) for e in ex.get("generalErrors") or []]
    return "HTTP %s txn %s success=%s %s" % (st, tid, s.get("success"), "errors=%s" % errs if errs else "")
def commit(tok, title, crs, dry=False):
    st, res = call(tok, "POST", "/core/transaction/v2", {"crs": crs, "description": "tenancy R3 " + title, "dryRun": dry})
    print("  %-52s %s" % (title, outcome(tok, st, res)))
    return res.get("id") if isinstance(res, dict) else None
def items(x):
    if isinstance(x, list): return x
    if isinstance(x, dict):
        for v in x.values():
            if isinstance(v, list): return v
    return []

adm = login("admin", "admin"); ta = login("tenant-a", "password"); tb = login("tenant-b", "password")

_, oas = call(adm, "GET", "/openapi/v3/core")
sch = (((oas or {}).get("components") or {}).get("schemas") or {}).get("TransactionRevertRestoreRequest", {})
print("== TransactionRevertRestoreRequest fields:", sorted((sch.get("properties") or {}).keys()))

POOL = "/apps/core.eda.nokia.com/v1/namespaces/%s/indexallocationpools/r3-probe-pool" % BASE
BDP = "/apps/services.eda.nokia.com/v2/namespaces/tenant-b/bridgedomains/r3-probe-bd"
print("== probes")
p_id = commit(adm, "admin: create Platform pool r3-probe-pool", [{"type": {"create": {"value": {
    "apiVersion": "core.eda.nokia.com/v1", "kind": "IndexAllocationPool", "metadata": {"name": "r3-probe-pool", "namespace": BASE},
    "spec": {"segments": [{"start": 900000, "size": 10}]}}}}}])
b_id = commit(tb, "tenant-b: create BridgeDomain r3-probe-bd", [{"type": {"create": {"value": {
    "apiVersion": "services.eda.nokia.com/v2", "kind": "BridgeDomain", "metadata": {"name": "r3-probe-bd", "namespace": "tenant-b"},
    "spec": {"type": "EVPNVXLAN", "eviPool": "tenancy-evi-pool",
             "encapOptions": {"vxlan": {"vniPool": "tenancy-vni-pool", "tunnelIndexPool": "tenancy-tunnel-index-pool"}}}}}}}])
if not (p_id and b_id):
    print("probe creation failed; stopping"); raise SystemExit(1)
own_id = commit(ta, "tenant-a: dry-run own change (control)", [{"type": {"create": {"value": {
    "apiVersion": "services.eda.nokia.com/v2", "kind": "BridgeDomain", "metadata": {"name": "r3-probe-bd", "namespace": "tenant-a"},
    "spec": {"type": "EVPNVXLAN", "eviPool": "tenancy-evi-pool",
             "encapOptions": {"vxlan": {"vniPool": "tenancy-vni-pool", "tunnelIndexPool": "tenancy-tunnel-index-pool"}}}}}}}], dry=True)

print("== tenant-a: visibility")
st, lst = call(ta, "GET", "/core/transaction/v2/result/summary?size=200")
rows = items(lst)
users = {}
for r in rows:
    users[r.get("username", "?")] = users.get(r.get("username", "?"), 0) + 1
ids = {r.get("id") for r in rows}
print("  list summaries: HTTP %s rows=%d by user=%s" % (st, len(rows), users))
print("  list includes admin probe %s: %s, tenant-b probe %s: %s" % (p_id, p_id in ids, b_id, b_id in ids))
for who, tid in (("admin Platform", p_id), ("tenant-b", b_id), ("tenant-b R1 VNET", 134231), ("admin R1 grant", 134229)):
    for kind in ("summary", "execution", "inputresources", "diffs/nodecfg", "diffs/resource"):
        st, res = call(ta, "GET", "/core/transaction/v2/result/%s/%s" % (kind, tid))
        print("  read %-17s %-7s %-15s HTTP %s %s" % (who, tid, kind, st, brief(res, 110)))

st, s = call(ta, "GET", "/core/transaction/v2/result/summary/%s" % b_id)
print("  tenant-b summary as seen by tenant-a:", brief({k: v for k, v in (s or {}).items()}, 700))

print("== tenant-a: revert own transaction (control)")
a_id = commit(ta, "tenant-a: create BridgeDomain r3-probe-bd", [{"type": {"create": {"value": {
    "apiVersion": "services.eda.nokia.com/v2", "kind": "BridgeDomain", "metadata": {"name": "r3-probe-bd", "namespace": "tenant-a"},
    "spec": {"type": "EVPNVXLAN", "eviPool": "tenancy-evi-pool",
             "encapOptions": {"vxlan": {"vniPool": "tenancy-vni-pool", "tunnelIndexPool": "tenancy-tunnel-index-pool"}}}}}}}])
ABD = "/apps/services.eda.nokia.com/v2/namespaces/tenant-a/bridgedomains/r3-probe-bd"
if a_id:
    st, res = call(ta, "POST", "/core/transaction/v2/revert/%s" % a_id, {"dryRun": False})
    print("  REAL revert     own tenant-a    %s" % outcome(ta, st, res))
    print("     own probe still exists: HTTP %s" % call(adm, "GET", ABD)[0])
    if call(adm, "GET", ABD)[0] == 200:
        commit(ta, "tenant-a: delete r3-probe-bd", [{"type": {"delete": {"gvk": {"group": "services.eda.nokia.com", "version": "v2", "kind": "BridgeDomain"}, "name": "r3-probe-bd", "namespace": "tenant-a"}}}])

print("== tenant-a: revert / restore other namespaces' transactions")
for who, tid in (("tenant-b", b_id), ("admin Platform", p_id)):
    st, res = call(ta, "POST", "/core/transaction/v2/revert/%s" % tid, {"dryRun": True})
    print("  dry-run revert  %-15s %s" % (who, outcome(ta, st, res)))
    st, res = call(ta, "POST", "/core/transaction/v2/restore/%s" % tid, {"dryRun": True})
    print("  dry-run restore %-15s %s" % (who, outcome(ta, st, res)))
for who, tid, path in (("tenant-b", b_id, BDP), ("admin Platform", p_id, POOL)):
    st, res = call(ta, "POST", "/core/transaction/v2/revert/%s" % tid, {"dryRun": False})
    print("  REAL revert     %-15s %s" % (who, outcome(ta, st, res)))
    print("     probe still exists (admin GET): HTTP %s" % call(adm, "GET", path)[0])

print("== cleanup")
if call(adm, "GET", BDP)[0] == 200:
    commit(tb, "tenant-b: delete r3-probe-bd", [{"type": {"delete": {"gvk": {"group": "services.eda.nokia.com", "version": "v2", "kind": "BridgeDomain"}, "name": "r3-probe-bd", "namespace": "tenant-b"}}}])
if call(adm, "GET", POOL)[0] == 200:
    commit(adm, "admin: delete r3-probe-pool", [{"type": {"delete": {"gvk": {"group": "core.eda.nokia.com", "version": "v1", "kind": "IndexAllocationPool"}, "name": "r3-probe-pool", "namespace": BASE}}}])
print("  probes left: pool HTTP %s, bd HTTP %s" % (call(adm, "GET", POOL)[0], call(adm, "GET", BDP)[0]))
PY
REMOTE
