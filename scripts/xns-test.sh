#!/bin/bash
# Run the cross-namespace probes on Talos #2 through the EDA transaction API.
# Probes 1-2 commit (they only emit CrossNsResult). Probe 3 and its control are dry runs.
# Usage: xns-test.sh run | xns-test.sh p3null | xns-test.sh cleanup
set -eu
MODE=$1
SSH=/tmp/k0r4_key_xns
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "MODE=$MODE bash -s" << 'REMOTE'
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
RES=.namespace.resources.cr.xnstest_eda_labs.v1alpha1.crossnsresult

if [ "$MODE" = run ]; then
  echo "== base interface encap"
  Q $BASE '.namespace.resources.cr.interfaces_eda_nokia_com.v1.interface fields [ name, spec.encapType ] where (name = "srl-leaf-1-ethernet-1-6")'
fi

python3 - "$MODE" << 'PY'
import json, os, ssl, sys, time, urllib.request, urllib.error
MODE = sys.argv[1]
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
def brief(x, n=1200):
    s = x if isinstance(x, str) else json.dumps(x)
    return s if len(s) <= n else s[:n] + " ...<truncated>"
def txn(title, crs, dry):
    print("\n=====", title, "(dry run)" if dry else "(commit)")
    st, res = call("POST", "/core/transaction/v2", {"crs": crs, "description": "xnstest " + title, "dryRun": dry})
    print("POST", st, brief(res, 600))
    tid = res.get("id") if isinstance(res, dict) else None
    if not tid: return
    summ = {}
    for _ in range(60):
        _, summ = call("GET", "/core/transaction/v2/result/summary/%s" % tid)
        if isinstance(summ, dict) and str(summ.get("state", "")).lower() in ("complete", "failed"): break
        time.sleep(2)
    print("SUMMARY success=%s state=%s" % (summ.get("success"), summ.get("state")))
    _, ex = call("GET", "/core/transaction/v2/result/execution/%s" % tid)
    if isinstance(ex, dict):
        print("generalErrors", brief(ex.get("generalErrors")))
        print("intentsRun", brief([{"name": (i.get("intentName") or {}).get("name") if isinstance(i.get("intentName"), dict) else i.get("intentName"),
                                     "errors": i.get("errors")} for i in (ex.get("intentsRun") or [])], 2500))
        print("nodesWithConfigChanges", brief(ex.get("nodesWithConfigChanges")))
        print("changedCrs", brief(ex.get("changedCrs"), 1500))
PROBE = {"group": "xnstest.eda.labs", "version": "v1alpha1", "kind": "CrossNsProbe"}
def probe(name, spec):
    return {"type": {"create": {"value": {"apiVersion": "xnstest.eda.labs/v1alpha1", "kind": "CrossNsProbe",
        "metadata": {"name": name, "namespace": TEN}, "spec": spec}}}}
def delete(name):
    return {"type": {"delete": {"gvk": PROBE, "name": name, "namespace": TEN}}}
BD3 = {"group": "services.eda.nokia.com", "version": "v2", "kind": "BridgeDomain", "name": "bd-3"}
if MODE == "run":
    txn("P1 tenant-NS probe reads base-NS BridgeDomain bd-3 and emits a result into base NS",
        [probe("st-probe-1", {"targetNamespace": BASE, "read": BD3, "emitResult": True})], False)
    txn("P2 control: reads pan-inside (exists only in tenant NS) via base NS",
        [probe("st-probe-2", {"targetNamespace": BASE, "read": dict(BD3, name="pan-inside")})], False)
    txn("P3 tenant-NS probe emits a native BridgeInterface into base NS",
        [probe("st-probe-3", {"targetNamespace": BASE,
            "bridgeInterface": {"bridgeDomain": "bd-3", "interface": "srl-leaf-1-ethernet-1-6", "vlanID": "3999"}})], True)
    txn("P3 control: same BridgeInterface created directly in base NS",
        [{"type": {"create": {"value": {"apiVersion": "services.eda.nokia.com/v2", "kind": "BridgeInterface",
            "metadata": {"name": "st-ctl-bi", "namespace": BASE},
            "spec": {"bridgeDomain": "bd-3", "interface": "srl-leaf-1-ethernet-1-6", "vlanID": "3999"}}}}}], True)
elif MODE == "p3null":
    txn("P3 untagged: tenant-NS probe emits a native BridgeInterface into base NS",
        [probe("st-probe-3", {"targetNamespace": BASE,
            "bridgeInterface": {"bridgeDomain": "bd-3", "interface": "srl-leaf-1-ethernet-1-6", "vlanID": "null"}})], True)
    txn("P3 untagged control: same BridgeInterface created directly in base NS",
        [{"type": {"create": {"value": {"apiVersion": "services.eda.nokia.com/v2", "kind": "BridgeInterface",
            "metadata": {"name": "st-ctl-bi", "namespace": BASE},
            "spec": {"bridgeDomain": "bd-3", "interface": "srl-leaf-1-ethernet-1-6", "vlanID": "null"}}}}}], True)
else:
    txn("cleanup delete probes", [delete("st-probe-1"), delete("st-probe-2")], False)
PY

sleep 5
echo
echo "== CrossNsResult rows"
Q $TEN "$RES fields [ name, spec.source, spec.message ]"
Q $BASE "$RES fields [ name, spec.source, spec.message ]"
echo "== probes"
Q $TEN '.namespace.resources.cr.xnstest_eda_labs.v1alpha1.crossnsprobe fields [ name ]'
REMOTE
