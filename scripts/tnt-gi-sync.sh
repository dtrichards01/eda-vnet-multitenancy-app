#!/bin/bash
# Compares each Tenant's interface grants with the GrantedInterfaces the Tenant intent publishes (read-only).
# GrantedInterfaces are intent outputs held in the EDA store, not Kubernetes objects, so this uses the EDA API.
# Usage: tnt-gi-sync.sh
set -eu
SSH=/tmp/k0r4_key_tntgisync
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
export CSEC=$(curl -sk -H "Authorization: Bearer $ADM" "$KC/admin/realms/eda/clients/$CID/client-secret" | python3 -c 'import json,sys; print(json.load(sys.stdin)["value"])')
python3 << 'PY'
import json, os, ssl, urllib.parse, urllib.request, urllib.error
EDA = os.environ["EDA"]; CSEC = os.environ["CSEC"]
BASE = "clab-srl-leaf-spine-dcgw"; TG = "tenancy.dtrichards01.github.io"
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
            return r.status, json.loads(r.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:200]
adm = login("admin", "admin")
st, ifs = call(adm, "/apps/interfaces.eda.nokia.com/v1/namespaces/%s/interfaces" % BASE)
labels = {i["metadata"]["name"]: i["metadata"].get("labels") or {} for i in ifs.get("items") or []}
for t in ("tenant-a", "tenant-b"):
    _, ten = call(adm, "/apps/%s/v1alpha1/namespaces/%s/tenants/%s" % (TG, BASE, t))
    want = set()
    for g in ten["spec"].get("interfaces") or []:
        if g.get("interface"): want.add(g["interface"])
        for sel in g.get("interfaceSelector") or []:
            k, _, v = sel.partition("=")
            want |= {n for n, l in labels.items() if l.get(k) == v}
    print("== %s Tenant grants resolve to: %s" % (t, sorted(want)))
    stt = ten.get("status") or {}
    print("   Tenant status: numInterfaces=%s grantedInterfaces=%r" % (stt.get("numInterfaces"), stt.get("grantedInterfaces")))
    print("   status matches resolution: %s" % (sorted(i.get("interface") for i in stt.get("interfaces") or []) == sorted(want)))
    for who, tok in (("admin", adm), (t, login(t, "password"))):
        st, gi = call(tok, "/apps/%s/v1alpha1/namespaces/%s/grantedinterfaces" % (TG, t))
        have = {o["metadata"]["name"]: o.get("spec") for o in (gi.get("items") or [])} if isinstance(gi, dict) else {}
        print("   GrantedInterfaces seen by %-8s HTTP %s: %s" % (who, st, sorted(have)))
        if who == "admin":
            print("     stale (not granted any more): %s" % sorted(set(have) - want))
            print("     missing (granted, not published): %s" % sorted(want - set(have)))
            for n in sorted(have): print("       %-28s %s" % (n, json.dumps(have[n])[:400]))
    st, gi = call(adm, "/apps/%s/v1alpha1/namespaces/%s/grantedinterfaces" % (TG, BASE))
print("== GrantedInterfaces in the Platform namespace: HTTP %s items=%s" % (st, len(gi.get("items") or []) if isinstance(gi, dict) else gi))
PY
REMOTE
