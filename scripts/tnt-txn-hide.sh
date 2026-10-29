#!/bin/bash
# Can a tenant role hide the transaction list? Applies urlRules on tenant-a's vnet-builder role, then checks:
# list summaries, own dry-run commit, own summary and execution. Restores the role afterwards unless KEEP=1.
# Usage: tnt-txn-hide.sh [variant]   variants: list (default), all
set -eu
VARIANT=${1:-list}
SSH=/tmp/k0r4_key_tnttxnhide
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "VARIANT=$VARIANT KEEP=${KEEP:-0} bash -s" << 'REMOTE'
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
import copy, json, os, ssl, time, urllib.parse, urllib.request, urllib.error
EDA = os.environ["EDA"]; CSEC = os.environ["CSEC"]; VARIANT = os.environ["VARIANT"]; KEEP = os.environ["KEEP"] == "1"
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
def brief(x, n=160):
    s = x if isinstance(x, str) else json.dumps(x); return s if len(s) <= n else s[:n] + " ..."
def rows(x):
    if isinstance(x, list): return x
    if isinstance(x, dict):
        for v in x.values():
            if isinstance(v, list): return v
    return []
def probe(label):
    tok = login("tenant-a", "password")
    st, lst = call(tok, "GET", "/core/transaction/v2/result/summary?size=50")
    users = sorted({r.get("username") for r in rows(lst)})
    print("  [%s] list summaries: HTTP %s rows=%d users=%s" % (label, st, len(rows(lst)), users if st == 200 else brief(lst)))
    cr = {"apiVersion": "services.eda.nokia.com/v2", "kind": "BridgeDomain", "metadata": {"name": "txn-hide-probe", "namespace": "tenant-a"},
          "spec": {"type": "EVPNVXLAN", "eviPool": "tenancy-evi-pool",
                   "encapOptions": {"vxlan": {"vniPool": "tenancy-vni-pool", "tunnelIndexPool": "tenancy-tunnel-index-pool"}}}}
    st, res = call(tok, "POST", "/core/transaction/v2", {"crs": [{"type": {"create": {"value": cr}}}], "description": "txn hide probe", "dryRun": True})
    tid = res.get("id") if isinstance(res, dict) else None
    print("  [%s] own dry-run POST: HTTP %s id=%s" % (label, st, tid))
    if tid:
        s = {}
        for _ in range(30):
            sst, s = call(tok, "GET", "/core/transaction/v2/result/summary/%s" % tid)
            if sst != 200 or str((s or {}).get("state", "")).lower() in ("complete", "failed"): break
            time.sleep(2)
        print("  [%s] own summary/{id}: HTTP %s success=%s" % (label, sst, (s or {}).get("success") if isinstance(s, dict) else brief(s)))
        est, ex = call(tok, "GET", "/core/transaction/v2/result/execution/%s" % tid)
        print("  [%s] own execution/{id}: HTTP %s" % (label, est))

adm = login("admin", "admin")
path = "/core/admin/namespaces/tenant-a/roles/vnet-builder"
st, orig = call(adm, "GET", path)
if st != 200:
    print("GET role failed", st, brief(orig)); raise SystemExit(1)
probe("before")
rules = {"list": [{"path": "/core/transaction/v2/result/summary", "permissions": "none"}],
         "all": [{"path": "/core/transaction/**", "permissions": "none"}]}[VARIANT]
role = copy.deepcopy(orig); role["urlRules"] = (orig.get("urlRules") or []) + rules
st, res = call(adm, "PUT", path, role)
print("== PUT role with urlRules %s: HTTP %s %s" % (rules, st, brief(res, 220)))
time.sleep(5)
probe("after")
if not KEEP:
    st, _ = call(adm, "PUT", path, orig)
    print("== role restored: HTTP %s" % st)
PY
REMOTE
