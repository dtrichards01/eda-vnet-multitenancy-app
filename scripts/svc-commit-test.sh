#!/bin/bash
# Committed end-to-end test of the dev Services build (v7.0.1-xns1) on Talos #2.
# A tenant VirtualNetwork in clab-pan-d3l attaches to a Platform Interface on srl-leaf-1.
# Usage: svc-commit-test.sh precheck|create|check|delete
set -eu
STEP=${1:?precheck|create|check|delete}
SSH=/tmp/k0r4_key_svcc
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
CSEC=$(curl -sk -H "Authorization: Bearer $ADM" "$KC/admin/realms/eda/clients/$CID/client-secret" | python3 -c 'import json,sys; print(json.load(sys.stdin)["value"])')
export TOK=$(curl -sk "$KC/realms/eda/protocol/openid-connect/token" \
  --data-urlencode grant_type=password --data-urlencode client_id=eda \
  --data-urlencode "client_secret=$CSEC" --data-urlencode scope=openid \
  --data-urlencode username=admin --data-urlencode password=admin | python3 -c 'import json,sys; print(json.load(sys.stdin).get("access_token",""))')
[ -n "$TOK" ] || { echo "eda login failed"; exit 1; }
Q() { $K -n eda-system exec deploy/eda-toolbox -- timeout 30 edactl -n "$1" query -o json "$2" 2>&1 | tr -d '\n' | tr -s ' '; echo; }
BASE=clab-srl-leaf-spine-dcgw
TEN=clab-pan-d3l
IF=srl-leaf-1-ethernet-1-6

check() {
  echo "== tenant VirtualNetwork / BridgeDomain / BridgeInterface in $TEN"
  Q $TEN '.namespace.resources.cr.services_eda_nokia_com.v2.virtualnetwork fields [ name, status.health, status.operationalState ] where (name = "tnt-vnet-1")'
  Q $TEN '.namespace.resources.cr.services_eda_nokia_com.v2.bridgedomain fields [ name, status.evi, status.vni, status.operationalState ] where (name = "tnt-vnet-bd")'
  Q $TEN '.namespace.resources.cr.services_eda_nokia_com.v2.bridgeinterface fields [ name, spec.interfaceNamespace, status.operationalState ] where (name = "tnt-vnet-bi")'
  echo "== srl-leaf-1 running state ($BASE): mac-vrfs and ethernet-1/6 subinterfaces"
  Q $BASE '.namespace.node.srl.network-instance fields [ type, admin-state, oper-state ] where (.namespace.node.name = "srl-leaf-1" and type = "mac-vrf")'
  Q $BASE '.namespace.node.srl.interface.subinterface fields [ admin-state, oper-state, type ] where (.namespace.node.name = "srl-leaf-1" and .namespace.node.srl.interface.name = "ethernet-1/6")'
}

case "$STEP" in
precheck)
  echo "== $IF in $BASE"
  Q $BASE ".namespace.resources.cr.interfaces_eda_nokia_com.v1.interface fields [ spec.encapType, spec.enabled, spec.type ] where (name = \"$IF\")"
  echo "== BridgeInterfaces already on $IF (all namespaces)"
  Q $BASE ".namespace.resources.cr.services_eda_nokia_com.v2.bridgeinterface fields [ spec.interface, spec.vlanID ] where (spec.interface = \"$IF\")"
  Q $TEN ".namespace.resources.cr.services_eda_nokia_com.v2.bridgeinterface fields [ spec.interface, spec.vlanID, spec.interfaceNamespace ] where (spec.interface = \"$IF\")"
  echo "== tenant evi-pool"
  Q $TEN '.namespace.resources.cr.core_eda_nokia_com.v1.indexallocationpool fields [ name ]'
  check
  exit 0 ;;
check) check; exit 0 ;;
esac

export VLAN=${VLAN:-null}
python3 << 'PY'
import json, os, ssl, time, urllib.request, urllib.error
EDA = os.environ["EDA"]; TOK = os.environ["TOK"]; STEP = os.environ["STEP"]; VLAN = os.environ["VLAN"]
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
    print("\n=====", title, "(COMMIT)")
    st, res = call("POST", "/core/transaction/v2", {"crs": crs, "description": "svc-xns commit " + title, "dryRun": False})
    print("POST", st, brief(res, 600))
    tid = res.get("id") if isinstance(res, dict) else None
    if not tid: return
    summ = {}
    for _ in range(90):
        _, summ = call("GET", "/core/transaction/v2/result/summary/%s" % tid)
        if isinstance(summ, dict) and str(summ.get("state", "")).lower() in ("complete", "failed"): break
        time.sleep(2)
    print("txn %s success=%s state=%s" % (tid, summ.get("success"), summ.get("state")))
    _, ex = call("GET", "/core/transaction/v2/result/execution/%s" % tid)
    if isinstance(ex, dict):
        print("generalErrors", brief(ex.get("generalErrors")))
        print("intentErrors", brief([i for i in (ex.get("intentsRun") or []) if i.get("errors")], 2000))
        print("nodesWithConfigChanges", brief(ex.get("nodesWithConfigChanges")))
gvk = {"group": "services.eda.nokia.com", "version": "v2", "kind": "VirtualNetwork"}
if STEP == "create":
    VNET = {
        "bridgeDomains": [{"name": "tnt-vnet-bd", "spec": {"type": "EVPNVXLAN", "eviPool": "evi-pool"}}],
        "bridgeInterfaces": [{"name": "tnt-vnet-bi", "spec": {"bridgeDomain": "tnt-vnet-bd", "interface": "srl-leaf-1-ethernet-1-6",
                                                              "interfaceNamespace": BASE, "vlanID": VLAN}}],
    }
    txn("create tnt-vnet-1", [{"type": {"create": {"value": {"apiVersion": "services.eda.nokia.com/v2", "kind": "VirtualNetwork",
        "metadata": {"name": "tnt-vnet-1", "namespace": TEN}, "spec": VNET}}}}])
elif STEP == "delete":
    txn("delete tnt-vnet-1", [{"type": {"delete": {"gvk": gvk, "name": "tnt-vnet-1", "namespace": TEN}}}])
PY
sleep 10
check
REMOTE
