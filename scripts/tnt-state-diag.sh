#!/bin/bash
# Read-only: why tenant BridgeDomain/VNET status is Unknown. Runs, as admin, the EDB paths the Services state intents read,
# in the tenant namespace and in the Platform namespace, for the tenant BridgeDomain.
# Usage: tnt-state-diag.sh [tenant] [bridgedomain]   (default tenant-a tenant-a-l2)
set -eu
T=${1:-tenant-a}
BD=${2:-tenant-a-l2}
SSH=/tmp/k0r4_key_tntstatediag
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "T=$T BD=$BD bash -s" << 'REMOTE'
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
import json, os, ssl, urllib.parse, urllib.request, urllib.error
EDA = os.environ["EDA"]; CSEC = os.environ["CSEC"]; T = os.environ["T"]; BD = os.environ["BD"]
BASE = "clab-srl-leaf-spine-dcgw"
ctx = ssl._create_unverified_context()
def login(user, password):
    data = urllib.parse.urlencode({"grant_type": "password", "client_id": "eda", "client_secret": CSEC,
                                   "scope": "openid", "username": user, "password": password}).encode()
    req = urllib.request.Request(EDA + "/core/httpproxy/v1/keycloak/realms/eda/protocol/openid-connect/token", data=data)
    with urllib.request.urlopen(req, context=ctx, timeout=60) as r:
        return json.loads(r.read().decode()).get("access_token")
def eql(tok, ns, q):
    req = urllib.request.Request(EDA + "/core/query/v1/eql?" + urllib.parse.urlencode({"query": q, "namespaces": ns}),
                                 headers={"Authorization": "Bearer " + tok})
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=60) as r:
            return r.status, json.loads(r.read().decode()).get("data")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:200]
def brief(x, n=600):
    s = x if isinstance(x, str) else json.dumps(x); return s if len(s) <= n else s[:n] + " ..."
adm = login("admin", "admin")
Q = [
    ("BridgeDomain status (resource)", '.namespace.resources.cr.services_eda_nokia_com.v2.bridgedomain fields [ name, status.operationalState, status.nodes, status.numSubInterfaces ] where ( name = "%s" )' % BD),
    ("state intent input: .apps.bridgedomain nodes", '.namespace.apps.bridgedomain.node where ( .namespace.apps.bridgedomain.name = "%s" )' % BD),
    ("state intent input: .apps.bridgedomain bridgeinterfaces", '.namespace.apps.bridgedomain.bridgeinterface where ( .namespace.apps.bridgedomain.name = "%s" )' % BD),
    ("state intent input: .apps.bridgedomain status", '.namespace.apps.bridgedomain.status where ( .namespace.apps.bridgedomain.name = "%s" )' % BD),
    ("leaf mac-vrf state (.node.srl.network-instance)", '.namespace.node.srl.network-instance fields [ oper-state, type ] where ( name = "%s" )' % BD),
    ("leaf subinterfaces in the mac-vrf", '.namespace.node.srl.network-instance.interface fields [ oper-state ] where ( .namespace.node.srl.network-instance.name = "%s" )' % BD),
    ("BridgeInterface status (resource)", '.namespace.resources.cr.services_eda_nokia_com.v2.bridgeinterface fields [ name, status.operationalState ]'),
]
for label, q in Q:
    print("==", label)
    for ns in (T, BASE):
        st, d = eql(adm, ns, q)
        n = len(d) if isinstance(d, list) else "-"
        print("   %-26s HTTP %s rows=%s %s" % (ns, st, n, brief(d if isinstance(d, list) else d, 500) if n not in (0, "-") or st != 200 else ""))
PY
REMOTE
