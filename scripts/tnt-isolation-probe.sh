#!/bin/bash
# Read-only: how cluster-wide features look to a tenant user (branches, merge requests, pipelines, users, groups).
# Prints CRD scope and instance counts, then the HTTP result of each read as tenant-a and as admin.
set -eu
SSH=/tmp/k0r4_key_tntiso
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 bash -s << 'REMOTE'
set -eu
K="kubectl --context admin@eda-compute-cluster"
echo "== CRD scope and instances"
for c in branches pipelinedefinitions pipelineruns transactionpipelines transactionpipelinerunners; do
  scope=$($K get crd "$c.core.eda.nokia.com" -o jsonpath='{.spec.scope}')
  n=$($K get "$c.core.eda.nokia.com" -A --no-headers 2>/dev/null | wc -l)
  echo "  $c scope=$scope instances=$n"
done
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
import json, os, ssl, urllib.parse, urllib.request, urllib.error
EDA = os.environ["EDA"]; CSEC = os.environ["CSEC"]
ctx = ssl._create_unverified_context()
def login(user, password):
    data = urllib.parse.urlencode({"grant_type": "password", "client_id": "eda", "client_secret": CSEC,
                                   "scope": "openid", "username": user, "password": password}).encode()
    req = urllib.request.Request(EDA + "/core/httpproxy/v1/keycloak/realms/eda/protocol/openid-connect/token", data=data)
    with urllib.request.urlopen(req, context=ctx, timeout=60) as r:
        return json.loads(r.read().decode()).get("access_token")
def call(tok, path):
    req = urllib.request.Request(EDA + path, headers={"Authorization": "Bearer " + tok})
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=60) as r:
            raw = r.read().decode(); return r.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:160]
def summary(st, res):
    if st != 200: return "HTTP %s %s" % (st, res if isinstance(res, str) else json.dumps(res)[:160])
    if isinstance(res, list): return "HTTP 200 items=%d" % len(res)
    if isinstance(res, dict):
        for k in ("items", "results", "data", "mergeRequests", "branches"):
            if isinstance(res.get(k), list): return "HTTP 200 %s=%d" % (k, len(res[k]))
        return "HTTP 200 keys=%s" % sorted(res)[:8]
    return "HTTP 200"
eql = lambda q, ns: "/core/query/v1/eql?" + urllib.parse.urlencode({"query": q, "namespaces": ns})
PROBES = [
    ("branches (CRs)", "/apps/core.eda.nokia.com/v1/branches"),
    ("branch status", "/core/branches/v1/status"),
    ("merge requests", "/core/mergerequest/v1"),
    ("pipeline definitions (eda-system)", "/apps/core.eda.nokia.com/v1/namespaces/eda-system/pipelinedefinitions"),
    ("pipeline runs (eda-system)", "/apps/core.eda.nokia.com/v1/namespaces/eda-system/pipelineruns"),
    ("users", "/core/admin/users"),
    ("user groups", "/core/admin/groups"),
    ("transaction summaries", "/core/transaction/v2/result/summary?size=5"),
]
toks = {"tenant-a": login("tenant-a", "password"), "admin": login("admin", "admin")}
for label, path in PROBES:
    print("== %s  %s" % (label, path))
    for who, tok in toks.items():
        print("   %-9s %s" % (who, summary(*call(tok, path))))
PY
REMOTE
