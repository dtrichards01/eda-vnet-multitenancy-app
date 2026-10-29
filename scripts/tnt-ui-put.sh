#!/bin/bash
# Replays a UI edit of Tenant tenant-a with an unchanged body: PUT and a no-op PATCH
# through the app API, plus a dry-run transaction replace. The spec is not modified.
set -eu
SSH=/tmp/k0r4_key_tntput
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "bash -s" << 'REMOTE'
K="kubectl --context admin@eda-compute-cluster"
export EDA=https://100.124.186.55
KC=$EDA/core/httpproxy/v1/keycloak
KCU=$($K -n eda-system get secret keycloak-admin-secret -o jsonpath='{.data.username}' | base64 -d)
KCP=$($K -n eda-system get secret keycloak-admin-secret -o jsonpath='{.data.password}' | base64 -d)
ADM=$(curl -sk "$KC/realms/master/protocol/openid-connect/token" \
  --data-urlencode grant_type=password --data-urlencode client_id=admin-cli \
  --data-urlencode "username=$KCU" --data-urlencode "password=$KCP" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("access_token",""))')
CID=$(curl -sk -H "Authorization: Bearer $ADM" "$KC/admin/realms/eda/clients?clientId=eda" | python3 -c 'import json,sys; print(json.load(sys.stdin)[0]["id"])')
CSEC=$(curl -sk -H "Authorization: Bearer $ADM" "$KC/admin/realms/eda/clients/$CID/client-secret" | python3 -c 'import json,sys; print(json.load(sys.stdin)["value"])')
export TOK=$(curl -sk "$KC/realms/eda/protocol/openid-connect/token" \
  --data-urlencode grant_type=password --data-urlencode client_id=eda \
  --data-urlencode "client_secret=$CSEC" --data-urlencode scope=openid \
  --data-urlencode username=admin --data-urlencode password=admin | python3 -c 'import json,sys; print(json.load(sys.stdin).get("access_token",""))')
python3 << 'PY'
import json, os, ssl, time, urllib.request, urllib.error
EDA = os.environ["EDA"]; TOK = os.environ["TOK"]
ctx = ssl._create_unverified_context()
def call(method, path, body=None, ctype="application/json"):
    req = urllib.request.Request(EDA + path, method=method,
        data=None if body is None else json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + TOK, "Content-Type": ctype})
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=60) as r:
            raw = r.read().decode(); return r.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        raw = e.read().decode()
        try: return e.code, json.loads(raw)
        except Exception: return e.code, raw[:500]
def brief(x, n=700):
    s = x if isinstance(x, str) else json.dumps(x); return s if len(s) <= n else s[:n] + " ..."
G = "tenancy.dtrichards01.github.io"; V = "v1alpha1"; NS = "clab-srl-leaf-spine-dcgw"
P = "/apps/%s/%s/namespaces/%s/tenants/tenant-a" % (G, V, NS)
st, cur = call("GET", P)
print("GET", st, "keys", sorted(cur.keys()) if isinstance(cur, dict) else cur)
print("metadata", brief(cur.get("metadata"), 500))
body = {"apiVersion": cur["apiVersion"], "kind": cur["kind"],
        "metadata": {k: v for k, v in cur["metadata"].items() if k in ("name", "namespace", "labels", "annotations")},
        "spec": cur["spec"]}
st, res = call("PUT", P, body)
print("PUT (unchanged)", st, brief(res))
st, res = call("PATCH", P, {"spec": {"description": cur["spec"].get("description", "")}}, "application/merge-patch+json")
print("PATCH (no-op merge)", st, brief(res))
st, res = call("POST", "/core/transaction/v2", {"crs": [{"type": {"replace": {"value": body}}}], "description": "tenancy ui-edit replay", "dryRun": True})
tid = res.get("id") if isinstance(res, dict) else None
print("txn dry-run POST", st, tid or brief(res))
if tid:
    for _ in range(60):
        _, summ = call("GET", "/core/transaction/v2/result/summary/%s" % tid)
        if str(summ.get("state", "")).lower() in ("complete", "failed"): break
        time.sleep(2)
    _, ex = call("GET", "/core/transaction/v2/result/execution/%s" % tid)
    print("txn", tid, summ.get("state"), summ.get("success"), brief(ex.get("generalErrors") or ex.get("intentsRun") or ex, 700))
PY
REMOTE
