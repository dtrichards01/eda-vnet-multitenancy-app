#!/bin/bash
# Read-only: list recent transactions and what the 'kubernetes' ones change.
set -eu
SSH=/tmp/k0r4_key_txr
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
import collections, json, os, ssl, urllib.request, urllib.error
EDA = os.environ["EDA"]; TOK = os.environ["TOK"]
ctx = ssl._create_unverified_context()
def get(p):
    req = urllib.request.Request(EDA + p, headers={"Authorization": "Bearer " + TOK})
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=60) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return {"http": e.code, "body": e.read().decode()[:300]}
res = get("/core/transaction/v2/result/summary?size=60")
items = res.get("results") if isinstance(res, dict) else res
if not isinstance(items, list):
    print("unexpected:", json.dumps(res)[:800]); raise SystemExit
print("recent transactions:", len(items))
by_user = collections.Counter(i.get("username") for i in items)
print("by user:", dict(by_user))
kinds = collections.Counter()
shown = 0
for i in items:
    if i.get("username") != "kubernetes":
        continue
    tid = i.get("id")
    ex = get("/core/transaction/v2/result/execution/%s" % tid)
    crs = []
    if isinstance(ex, dict):
        for c in ex.get("changedCrs") or []:
            g = c.get("gvk") or {}
            names = c.get("names") or ([c.get("name")] if c.get("name") else [])
            crs.append("%s/%s %s %s" % (g.get("group"), g.get("kind"), c.get("namespace"), names[:3]))
            kinds["%s/%s" % (g.get("group"), g.get("kind"))] += 1
    if shown < 12:
        print(" ", tid, i.get("lastChangeTimestamp") or i.get("timestamp"), i.get("state"), i.get("description", "")[:60], crs[:4])
        shown += 1
print("changed kinds in kubernetes txns:", dict(kinds))
PY
REMOTE
