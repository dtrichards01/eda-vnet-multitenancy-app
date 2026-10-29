#!/bin/bash
# Dry-run tests of the dev Services build (v7.0.1-xns1) on Talos #2 through the EDA transaction API.
# Nothing is committed.
# Usage: svc-test.sh
set -eu
SSH=/tmp/k0r4_key_svc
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
CSEC=$(curl -sk -H "Authorization: Bearer $ADM" "$KC/admin/realms/eda/clients/$CID/client-secret" | python3 -c 'import json,sys; print(json.load(sys.stdin)["value"])')
export TOK=$(curl -sk "$KC/realms/eda/protocol/openid-connect/token" \
  --data-urlencode grant_type=password --data-urlencode client_id=eda \
  --data-urlencode "client_secret=$CSEC" --data-urlencode scope=openid \
  --data-urlencode username=admin --data-urlencode password=admin | python3 -c 'import json,sys; print(json.load(sys.stdin).get("access_token",""))')
[ -n "$TOK" ] || { echo "eda login failed"; exit 1; }
Q() { $K -n eda-system exec deploy/eda-toolbox -- timeout 30 edactl -n "$1" query -o json "$2" 2>&1 | tr -d '\n' | tr -s ' '; echo; }
BASE=clab-srl-leaf-spine-dcgw
TEN=clab-pan-d3l
echo "== tenant BridgeDomain pan-inside"
Q $TEN '.namespace.resources.cr.services_eda_nokia_com.v2.bridgedomain fields [ name, spec.type, spec.eviPool, spec.vniPool, spec.tunnelIndexPool, spec.evi, spec.vni ] where (name = "pan-inside")'

python3 << 'PY'
import json, os, ssl, time, urllib.request, urllib.error
EDA = os.environ["EDA"]; TOK = os.environ["TOK"]
BASE = "clab-srl-leaf-spine-dcgw"; TEN = "clab-pan-d3l"
ctx = ssl._create_unverified_context()
def call(method, path, body=None):
    req = urllib.request.Request(EDA + path, method=method,
        data=None if body is None else json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + TOK, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=60) as r:
            raw = r.read().decode()
            return r.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        raw = e.read().decode()
        try: return e.code, json.loads(raw)
        except Exception: return e.code, raw
def brief(x, n=1500):
    s = x if isinstance(x, str) else json.dumps(x)
    return s if len(s) <= n else s[:n] + " ...<truncated>"
def txn(title, crs):
    print("\n=====", title, "(dry run)")
    st, res = call("POST", "/core/transaction/v2", {"crs": crs, "description": "svc-xns " + title, "dryRun": True})
    print("POST", st, brief(res, 600))
    tid = res.get("id") if isinstance(res, dict) else None
    if not tid: return
    summ = {}
    for _ in range(60):
        _, summ = call("GET", "/core/transaction/v2/result/summary/%s" % tid)
        if isinstance(summ, dict) and str(summ.get("state", "")).lower() in ("complete", "failed"): break
        time.sleep(2)
    print("txn %s success=%s state=%s" % (tid, summ.get("success"), summ.get("state")))
    _, ex = call("GET", "/core/transaction/v2/result/execution/%s" % tid)
    if isinstance(ex, dict):
        print("generalErrors", brief(ex.get("generalErrors")))
        errs = [i for i in (ex.get("intentsRun") or []) if i.get("errors")]
        print("intentErrors", brief(errs, 2000))
        print("nodesWithConfigChanges", brief(ex.get("nodesWithConfigChanges")))
        crs_ = ex.get("changedCrs") or []
        print("changedCrs:")
        for c in crs_:
            g = c.get("gvk") or {}
            print("   %-22s %-28s %s" % (g.get("kind"), c.get("namespace"), [n for n in c.get("names", [])][:6] if c.get("names") else c.get("name")))
        print("intent outputs:")
        for i in ex.get("intentsRun") or []:
            iname = i.get("intentName") or {}
            outs = []
            for o in i.get("outputCrs") or []:
                og = o.get("gvk") or {}
                outs.append("%s %s/%s" % (og.get("kind"), o.get("namespace"), o.get("name")))
            print("   %s %s/%s -> %s" % ((iname.get("gvk") or {}).get("kind"), iname.get("namespace"), iname.get("name"), outs))
def create(kind, name, ns, spec):
    return {"type": {"create": {"value": {"apiVersion": "services.eda.nokia.com/v2", "kind": kind,
        "metadata": {"name": name, "namespace": ns}, "spec": spec}}}}

BI = {"bridgeDomain": "pan-inside", "interface": "srl-leaf-1-ethernet-1-6", "vlanID": "null"}
txn("A tenant BridgeInterface -> Platform Interface (interfaceNamespace set)",
    [create("BridgeInterface", "tnt-bi-1", TEN, dict(BI, interfaceNamespace=BASE))])
txn("A control: same BridgeInterface without interfaceNamespace",
    [create("BridgeInterface", "tnt-bi-1", TEN, BI)])
VNET = {
    "bridgeDomains": [{"name": "tnt-vnet-bd", "spec": {"type": "EVPNVXLAN", "eviPool": "evi-pool"}}],
    "bridgeInterfaces": [{"name": "tnt-vnet-bi", "spec": {"bridgeDomain": "tnt-vnet-bd", "interface": "srl-leaf-1-ethernet-1-6",
                                                          "interfaceNamespace": BASE, "vlanID": "null"}}],
}
txn("B tenant VirtualNetwork with a BridgeInterface on a Platform Interface",
    [create("VirtualNetwork", "tnt-vnet-1", TEN, VNET)])
PY
REMOTE
