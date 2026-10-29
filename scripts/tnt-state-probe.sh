#!/bin/bash
# Test whether a state intent in a tenant namespace can read Platform node state (xnstest v0.1.1 state probe).
# Creates CrossNsResult "state-probe" in the tenant namespace and prints the status the probe writes.
# Usage: tnt-state-probe.sh run [tenant] [bridgedomain] | tnt-state-probe.sh delete [tenant]
set -eu
MODE=$1
T=${2:-tenant-a}
BD=${3:-tenant-a-l2}
SSH=/tmp/k0r4_key_tntstateprobe
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "MODE=$MODE T=$T BD=$BD bash -s" << 'REMOTE'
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
EDA = os.environ["EDA"]; CSEC = os.environ["CSEC"]; T = os.environ["T"]; BD = os.environ["BD"]; MODE = os.environ["MODE"]
BASE = "clab-srl-leaf-spine-dcgw"
GVK = {"group": "xnstest.eda.labs", "version": "v1alpha1", "kind": "CrossNsResult"}
ctx = ssl._create_unverified_context()
def login(user, password):
    data = urllib.parse.urlencode({"grant_type": "password", "client_id": "eda", "client_secret": CSEC,
                                   "scope": "openid", "username": user, "password": password}).encode()
    req = urllib.request.Request(EDA + "/core/httpproxy/v1/keycloak/realms/eda/protocol/openid-connect/token", data=data)
    with urllib.request.urlopen(req, context=ctx, timeout=60) as r:
        return json.loads(r.read().decode()).get("access_token")
TOK = login("admin", "admin")
def call(method, path, body=None):
    req = urllib.request.Request(EDA + path, method=method, data=None if body is None else json.dumps(body).encode(),
                                 headers={"Authorization": "Bearer " + TOK, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=60) as r:
            raw = r.read().decode(); return r.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:400]
def commit(title, crs):
    st, res = call("POST", "/core/transaction/v2", {"crs": crs, "description": "state probe " + title, "dryRun": False})
    tid = res.get("id") if isinstance(res, dict) else None
    if not tid:
        print("POST", st, res); return
    for _ in range(30):
        _, s = call("GET", "/core/transaction/v2/result/summary/%s" % tid)
        if isinstance(s, dict) and str(s.get("state", "")).lower() in ("complete", "failed"): break
        time.sleep(2)
    print("txn %s %s %s" % (tid, title, "OK" if s.get("success") else "FAILED"))
if MODE == "delete":
    commit("delete", [{"type": {"delete": {"gvk": GVK, "name": "state-probe", "namespace": T}}}])
    raise SystemExit
path = '.node{.name=="srl-leaf-1"}.srl.network-instance{.name=="%s"}' % BD
cr = {"apiVersion": "xnstest.eda.labs/v1alpha1", "kind": "CrossNsResult",
      "metadata": {"name": "state-probe", "namespace": T},
      "spec": {"source": "state-probe", "message": "%s|%s" % (BASE, path)}}
commit("run", [{"type": {"replace": {"value": cr}}}])
q = '.namespace.resources.cr.xnstest_eda_labs.v1alpha1.crossnsresult fields [ status.message ] where ( name = "state-probe" )'
for _ in range(20):
    req = urllib.request.Request(EDA + "/core/query/v1/eql?" + urllib.parse.urlencode({"query": q, "namespaces": T}),
                                 headers={"Authorization": "Bearer " + TOK})
    with urllib.request.urlopen(req, context=ctx, timeout=60) as r:
        data = json.loads(r.read().decode()).get("data") or []
    msg = json.dumps(data)
    if "relative" in msg:
        for part in msg.split(" || "):
            print(" ", part)
        break
    time.sleep(3)
else:
    print("no status yet:", msg[:300])
PY
REMOTE
