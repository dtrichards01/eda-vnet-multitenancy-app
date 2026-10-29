#!/bin/bash
# Read-only: request schemas for EDA admin users, groups and roles, plus coreAccessItems examples.
set -eu
SSH=/tmp/k0r4_key_apis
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
import json, os, ssl, urllib.request
EDA = os.environ["EDA"]; TOK = os.environ["TOK"]
ctx = ssl._create_unverified_context()
def get(p):
    req = urllib.request.Request(EDA + p, headers={"Authorization": "Bearer " + TOK})
    with urllib.request.urlopen(req, context=ctx, timeout=60) as r:
        return json.loads(r.read().decode())
spec = get("/openapi/v3/core")
comps = spec.get("components", {}).get("schemas", {})
def resolve(s, depth=0):
    if depth > 3 or not isinstance(s, dict): return s
    if "$ref" in s:
        return resolve(comps.get(s["$ref"].split("/")[-1], {}), depth + 1)
    out = {}
    for k, v in s.items():
        if k == "properties":
            out[k] = {pk: resolve(pv, depth + 1) for pk, pv in v.items()}
        elif k == "items":
            out[k] = resolve(v, depth + 1)
        elif k in ("type", "required", "enum", "description"):
            out[k] = v if k != "description" else v[:90]
    return out
rp = spec["paths"]["/core/admin/users/{uuid}/resetpassword"]["put"]
print("== resetpassword body:", json.dumps(resolve(rp["requestBody"]["content"]["application/json"]["schema"])))
op = spec["paths"]["/core/admin/groups"]["post"]
body = resolve(op["requestBody"]["content"]["application/json"]["schema"])
print("== group fields:", sorted(body.get("properties", {}).keys()))
raw = comps.get(op["requestBody"]["content"]["application/json"]["schema"]["$ref"].split("/")[-1], {})
print("== group.roles:", raw.get("properties", {}).get("roles", {}).get("description"))
print("== group.users:", json.dumps(body["properties"].get("users"))[:300])
groups = get("/core/admin/groups")
print("== existing groups:", json.dumps(groups)[:1500])
roles = get("/core/admin/roles")
print("== cluster roles:", json.dumps(roles)[:2500])
PY
REMOTE
