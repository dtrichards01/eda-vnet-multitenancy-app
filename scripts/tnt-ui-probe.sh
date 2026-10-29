#!/bin/bash
# Read-only: call the API paths the UI uses to open and edit a Tenant, and report which fail.
set -eu
SSH=/tmp/k0r4_key_tntui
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
echo "== kubectl view of Tenants and GrantedInterfaces"
$K get tenants.tenancy.dtrichards01.github.io -A 2>&1 | head
$K get grantedinterfaces.tenancy.dtrichards01.github.io -A 2>&1 | head
python3 << 'PY'
import json, os, ssl, urllib.request, urllib.error
EDA = os.environ["EDA"]; TOK = os.environ["TOK"]
ctx = ssl._create_unverified_context()
def get(p):
    req = urllib.request.Request(EDA + p, headers={"Authorization": "Bearer " + TOK})
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=60) as r:
            raw = r.read().decode(); return r.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        raw = e.read().decode()
        try: return e.code, json.loads(raw)
        except Exception: return e.code, raw[:300]
def brief(x, n=400):
    s = x if isinstance(x, str) else json.dumps(x); return s if len(s) <= n else s[:n] + " ..."
G = "tenancy.dtrichards01.github.io"; V = "v1alpha1"; NS = "clab-srl-leaf-spine-dcgw"
idx = get("/openapi/v3")[1]
entry = [k for k in (idx.get("paths") or {}) if G in k]
print("== openapi index entries for", G, entry)
for k in entry:
    rel = idx["paths"][k].get("x-eda-nokia-com", {}).get("serverRelativeURL") or k
    st, spec = get(rel)
    print("openapi", rel, st, "" if st == 200 else brief(spec))
    if st == 200:
        for p, ops in sorted((spec.get("paths") or {}).items()):
            print("   ", sorted(ops.keys()), p)
for p in [
    "/apps/%s/%s/tenants" % (G, V),
    "/apps/%s/%s/namespaces/%s/tenants" % (G, V, NS),
    "/apps/%s/%s/namespaces/%s/tenants/tenant-a" % (G, V, NS),
    "/apps/%s/%s/namespaces/tenant-a/grantedinterfaces" % (G, V),
    "/apps/interfaces.eda.nokia.com/v1/namespaces/%s/interfaces" % NS,
    "/apps/interfaces.eda.nokia.com/v1alpha1/namespaces/%s/interfaces" % NS,
]:
    st, body = get(p)
    names = [i.get("metadata", {}).get("name") for i in body.get("items", [])][:6] if isinstance(body, dict) else None
    print(st, p, names if names is not None else "", "" if st == 200 else brief(body))
PY
REMOTE
