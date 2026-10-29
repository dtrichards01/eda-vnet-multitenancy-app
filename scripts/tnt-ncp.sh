#!/bin/bash
# Networks Client Provider (endpoint discovery) for the tenant namespaces.
#   apply:  admin creates NetworksClientProviderInstances (cluster-scoped) for tenant-a, tenant-b and the Platform namespace
#   test:   queries .namespace.clienttables.networks as admin (each namespace) and as each tenant user
#   delete: removes the instances
# Usage: tnt-ncp.sh apply|test|delete
set -eu
STEP=${1:?apply|test|delete}
SSH=/tmp/k0r4_key_tntncp2
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "STEP=$STEP bash -s" << 'REMOTE'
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
EDA = os.environ["EDA"]; CSEC = os.environ["CSEC"]; STEP = os.environ["STEP"]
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
def brief(x, n=200):
    s = x if isinstance(x, str) else json.dumps(x); return s if len(s) <= n else s[:n] + " ..."
def txn(tok, title, crs):
    st, res = call(tok, "POST", "/core/transaction/v2", {"crs": crs, "description": "tenancy NCP " + title, "dryRun": False})
    tid = res.get("id") if isinstance(res, dict) else None
    if not tid:
        print("  %-40s POST %s %s" % (title, st, brief(res))); return
    s = {}
    for _ in range(60):
        _, s = call(tok, "GET", "/core/transaction/v2/result/summary/%s" % tid)
        if str((s or {}).get("state", "")).lower() in ("complete", "failed"): break
        time.sleep(2)
    print("  %-40s txn %s %s" % (title, tid, "OK" if s.get("success") else "FAILED"))
    if not s.get("success"):
        _, ex = call(tok, "GET", "/core/transaction/v2/result/execution/%s" % tid)
        for i in (ex or {}).get("intentsRun") or []:
            for er in i.get("errors") or []:
                print("      error:", brief(er.get("rawError") or er.get("message") or er, 400))

NS = ["tenant-a", "tenant-b", BASE]
G = {"group": "services.eda.nokia.com", "version": "v2", "kind": "NetworksClientProviderInstance"}
adm = login("admin", "admin")
if STEP == "apply":
    st, oas = call(adm, "GET", "/apps/services.eda.nokia.com")
    vers = [v.get("version") for v in (oas.get("versions") or [])] if isinstance(oas, dict) else oas
    print("services API versions:", brief(vers))
    txn(adm, "create NCP instances", [{"type": {"create": {"value": {
        "apiVersion": "services.eda.nokia.com/v2", "kind": "NetworksClientProviderInstance",
        "metadata": {"name": "ncp-" + n}, "spec": {"namespace": n}}}}} for n in NS])
elif STEP == "delete":
    txn(adm, "delete NCP instances", [{"type": {"delete": {"gvk": G, "name": "ncp-" + n}}} for n in NS])
elif STEP == "test":
    Q = '.namespace.clienttables.networks fields [ mac, ip, bridgeDomain, normalized.node, normalized.interfaceRef ]'
    for who, tok in (("admin", adm), ("tenant-a", login("tenant-a", "password")), ("tenant-b", login("tenant-b", "password"))):
        for n in NS:
            st, res = call(tok, "GET", "/core/query/v1/eql?" + urllib.parse.urlencode({"query": Q, "namespaces": n}))
            data = res.get("data") if isinstance(res, dict) else None
            print("  %-8s %-26s HTTP %s rows=%s" % (who, n, st, len(data) if isinstance(data, list) else brief(res, 120)))
            for row in (data or [])[:8] if who == "admin" or n != BASE else []:
                print("        ", brief(row, 220))
PY
REMOTE
