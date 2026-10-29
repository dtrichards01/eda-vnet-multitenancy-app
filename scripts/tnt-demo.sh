#!/bin/bash
# Two-tenant Service Tenancy demo on Talos #2 (Services v7.0.1-xns2 + Service Tenancy v0.1.0).
# Platform namespace clab-srl-leaf-spine-dcgw owns the nodes and Interfaces; tenant-a and tenant-b
# build VirtualNetworks in their own namespaces on Interfaces granted to them.
# Usage: tnt-demo.sh namespaces|platform|services-dry|services|negative|check|teardown
set -eu
STEP=${1:?step}
SSH=/tmp/k0r4_key_tntdemo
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

check() {
  for ns in tenant-a tenant-b; do
    echo "== $ns: pools, BridgeDomain allocations, BridgeInterfaces"
    Q $ns '.namespace.resources.cr.core_eda_nokia_com.v1.indexallocationpool fields [ spec.segments ]'
    Q $ns '.namespace.resources.cr.services_eda_nokia_com.v2.bridgedomain fields [ status.evi, status.vni, status.tunnelIndex, status.operationalState ]'
    Q $ns '.namespace.resources.cr.services_eda_nokia_com.v2.bridgeinterface fields [ spec.interface, spec.vlanID, spec.interfaceNamespace ]'
  done
  echo "== Platform nodes: tenant mac-vrfs and new edge subinterfaces"
  Q $BASE '.namespace.node.srl.network-instance fields [ type, admin-state ] where (type = "mac-vrf" and name ~ "tenant-")'
  Q $BASE '.namespace.node.srl.interface.subinterface fields [ type, vlan.encap.single-tagged.vlan-id ] where (.namespace.node.srl.interface.name = "ethernet-1/20" or .namespace.node.srl.interface.name = "ethernet-1/21")'
  Q $BASE '.namespace.node.srl.tunnel-interface.vxlan-interface fields [ ingress.vni ] where (index >= 10000)'
}
[ "$STEP" = check ] && { check; exit 0; }

python3 << 'PY'
import json, os, ssl, time, urllib.request, urllib.error
EDA = os.environ["EDA"]; TOK = os.environ["TOK"]; STEP = os.environ["STEP"]
BASE = "clab-srl-leaf-spine-dcgw"
TG = "tenancy.dtrichards01.github.io"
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

def brief(x, n=900):
    s = x if isinstance(x, str) else json.dumps(x)
    return s if len(s) <= n else s[:n] + " ...<truncated>"

def txn(title, crs, dry):
    st, res = call("POST", "/core/transaction/v2", {"crs": crs, "description": "tenancy-demo " + title, "dryRun": dry})
    tid = res.get("id") if isinstance(res, dict) else None
    if not tid:
        print("%-62s POST %s %s" % (title, st, brief(res, 400))); return False
    summ = {}
    for _ in range(90):
        _, summ = call("GET", "/core/transaction/v2/result/summary/%s" % tid)
        if isinstance(summ, dict) and str(summ.get("state", "")).lower() in ("complete", "failed"): break
        time.sleep(2)
    _, ex = call("GET", "/core/transaction/v2/result/execution/%s" % tid)
    ok = summ.get("success")
    errs = []
    if isinstance(ex, dict):
        errs = [x for x in (ex.get("generalErrors") or [])]
        for i in ex.get("intentsRun") or []:
            for er in i.get("errors") or []:
                errs.append(er.get("rawError") or er.get("message") or er)
    nodes = sorted({n.get("name") for n in (ex.get("nodesWithConfigChanges") or [])}) if isinstance(ex, dict) else []
    print("%-62s txn %s %s %s nodes=%s" % (title, tid, "dry" if dry else "COMMIT", "OK" if ok else "FAILED", nodes))
    for er in errs[:3]:
        print("      error:", brief(er, 400))
    return ok

def cr(api, kind, name, ns, spec, labels=None):
    md = {"name": name, "namespace": ns}
    if labels: md["labels"] = labels
    return {"type": {"create": {"value": {"apiVersion": api, "kind": kind, "metadata": md, "spec": spec}}}}

def delete(group, version, kind, name, ns):
    return {"type": {"delete": {"gvk": {"group": group, "version": version, "kind": kind}, "name": name, "namespace": ns}}}

LBL = TG + "/tenant"
IFACES = [
    ("srl-leaf-1-ethernet-1-20", "srl-leaf-1", "ethernet-1-20", "Null", {LBL: "tenant-a"}),
    ("srl-leaf-2-ethernet-1-20", "srl-leaf-2", "ethernet-1-20", "Null", {LBL: "tenant-a"}),
    ("srl-leaf-3-ethernet-1-20", "srl-leaf-3", "ethernet-1-20", "Null", {}),
    ("srl-leaf-4-ethernet-1-20", "srl-leaf-4", "ethernet-1-20", "Null", {}),
    ("srl-leaf-1-ethernet-1-21", "srl-leaf-1", "ethernet-1-21", "Dot1q", {}),
]
def iface(name, node, port, encap, labels):
    labels = dict(labels, **{"eda.nokia.com/role": "edge"})
    return cr("interfaces.eda.nokia.com/v1", "Interface", name, BASE, {
        "description": "tenancy demo edge (unwired)", "enabled": True, "encapType": encap, "lldp": True, "type": "Interface",
        "members": [{"enabled": True, "interface": port, "node": node}]}, labels)

def rng(evi, vni, tun):
    return {"evi": {"start": evi, "size": 1000}, "vni": {"start": vni, "size": 1000}, "tunnelIndex": {"start": tun, "size": 1000}}
TENANTS = {
    "tenant-a": {"tenantNamespace": "tenant-a", "description": "Demo tenant A",
                 "interfaces": [{"interfaceSelector": [LBL + "=tenant-a"], "untagged": True},
                                {"interface": "srl-leaf-1-ethernet-1-21", "vlans": "100-199"}],
                 "ranges": rng(10000, 1010000, 10000)},
    "tenant-b": {"tenantNamespace": "tenant-b", "description": "Demo tenant B",
                 "interfaces": [{"interface": "srl-leaf-3-ethernet-1-20", "untagged": True},
                                {"interface": "srl-leaf-4-ethernet-1-20", "untagged": True},
                                {"interface": "srl-leaf-1-ethernet-1-21", "vlans": "200-299"}],
                 "ranges": rng(11000, 1011000, 11000)},
}

POOLNAMES = {"evi": "tenancy-evi-pool", "vni": "tenancy-vni-pool", "tunnelIndex": "tenancy-tunnel-index-pool"}
TPOOLS = {"eviPool": "tenancy-evi-pool",
          "encapOptions": {"vxlan": {"vniPool": "tenancy-vni-pool", "tunnelIndexPool": "tenancy-tunnel-index-pool"}}}
def bd(extra=None):
    s = dict({"type": "EVPNVXLAN"}, **TPOOLS)
    s.update(extra or {})
    return s
def bi(bdname, interface, vlan):
    return {"bridgeDomain": bdname, "interface": interface, "interfaceNamespace": BASE, "vlanID": vlan}
def vnet(ns, bdname, bis, bd_extra=None):
    name = "vnet-" + ns[-1] if bdname.endswith("-l2") else "test-" + bdname
    return cr("services.eda.nokia.com/v2", "VirtualNetwork", name, ns, {
        "bridgeDomains": [{"name": bdname, "spec": bd(bd_extra)}],
        "bridgeInterfaces": [{"name": n, "spec": bi(bdname, i, v)} for n, i, v in bis]})
VNETS = [
    vnet("tenant-a", "tenant-a-l2", [("a-leaf1", "srl-leaf-1-ethernet-1-20", "null"),
                                     ("a-leaf2", "srl-leaf-2-ethernet-1-20", "null"),
                                     ("a-shared", "srl-leaf-1-ethernet-1-21", "100")]),
    vnet("tenant-b", "tenant-b-l2", [("b-leaf3", "srl-leaf-3-ethernet-1-20", "null"),
                                     ("b-leaf4", "srl-leaf-4-ethernet-1-20", "null"),
                                     ("b-shared", "srl-leaf-1-ethernet-1-21", "200")]),
]

if STEP == "namespaces":
    txn("create namespaces tenant-a, tenant-b", [
        cr("core.eda.nokia.com/v1", "Namespace", n, "eda-system",
           {"description": "Service Tenancy demo " + n, "bootstrap": {"fromNamespace": "eda"}})
        for n in ("tenant-a", "tenant-b")], False)
elif STEP == "platform":
    pools = []
    for n, s in TENANTS.items():
        for key, pname in POOLNAMES.items():
            r = s["ranges"][key]
            pools.append(cr("core.eda.nokia.com/v1", "IndexAllocationPool", pname, n, {"segments": [{"start": r["start"], "size": r["size"]}]}))
    txn("Platform: 5 edge Interfaces + Tenants + tenant range pools",
        [iface(*i) for i in IFACES] + [cr(TG + "/v1alpha1", "Tenant", n, BASE, s) for n, s in TENANTS.items()] + pools, False)
elif STEP in ("services-dry", "services"):
    for v in VNETS:
        md = v["type"]["create"]["value"]["metadata"]
        txn("%s: VirtualNetwork %s" % (md["namespace"], md["name"]), [v], STEP == "services-dry")
elif STEP == "negative":
    print("-- each of these should FAIL (dry run)")
    txn("tenant-b uses tenant-a port leaf-1 e1-20",
        [vnet("tenant-b", "tenant-b-x", [("x", "srl-leaf-1-ethernet-1-20", "null")])], True)
    txn("tenant-a VLAN 250 (tenant-b's range) on shared port",
        [vnet("tenant-a", "tenant-a-x", [("x", "srl-leaf-1-ethernet-1-21", "250")])], True)
    txn("tenant-a untagged on shared port",
        [vnet("tenant-a", "tenant-a-x", [("x", "srl-leaf-1-ethernet-1-21", "null")])], True)
    txn("tenant-a explicit EVI 101 (Platform bd-1's EVI)",
        [vnet("tenant-a", "tenant-a-x", [("x", "srl-leaf-1-ethernet-1-21", "150")], {"evi": 101})], True)
    txn("tenant-a BridgeDomain on bootstrap evi-pool/vni-pool",
        [vnet("tenant-a", "tenant-a-x", [("x", "srl-leaf-1-ethernet-1-21", "150")],
              {"eviPool": "evi-pool", "encapOptions": {"vxlan": {"vniPool": "vni-pool", "tunnelIndexPool": "tunnel-index-pool"}}})], True)
    txn("tenant-a explicit import route target",
        [vnet("tenant-a", "tenant-a-x", [("x", "srl-leaf-1-ethernet-1-21", "150")], {"importTarget": "target:1:101"})], True)
    txn("clab-pan-d3l (not a tenant) uses a Platform port",
        [cr("services.eda.nokia.com/v2", "BridgeInterface", "x", "clab-pan-d3l", bi("pan-inside", "srl-leaf-3-ethernet-1-20", "null"))], True)
    txn("Platform: Tenant tenant-c overlapping tenant-a EVI range",
        [cr(TG + "/v1alpha1", "Tenant", "tenant-c", BASE, {"tenantNamespace": "tenant-c", "ranges": rng(10500, 1020000, 20000)})], True)
    txn("Platform: Tenant tenant-c overlapping Platform evi-pool",
        [cr(TG + "/v1alpha1", "Tenant", "tenant-c", BASE, {"tenantNamespace": "tenant-c", "ranges": rng(200, 1020000, 20000)})], True)
    print("-- this one should SUCCEED (dry run): tenant-a VLAN 150 on shared port")
    txn("tenant-a second VNET, VLAN 150 on shared port",
        [vnet("tenant-a", "tenant-a-y", [("y", "srl-leaf-1-ethernet-1-21", "150")])], True)
elif STEP == "edit-dry":
    s = dict(TENANTS["tenant-a"], description="Demo tenant A (edited)")
    s["interfaces"] = s["interfaces"] + [{"interface": "srl-leaf-2-ethernet-1-20", "vlans": "300"}]
    v = {"apiVersion": TG + "/v1alpha1", "kind": "Tenant", "metadata": {"name": "tenant-a", "namespace": BASE}, "spec": s}
    txn("Platform: edit Tenant tenant-a (replace)", [{"type": {"replace": {"value": v}}}], True)
    st, cur = call("GET", "/apps/%s/v1alpha1/namespaces/%s/tenants/tenant-a" % (TG, BASE))
    print("GET tenant-a via apps API:", st, brief(cur, 600))
elif STEP == "teardown":
    txn("delete tenant VirtualNetworks", [delete("services.eda.nokia.com", "v2", "VirtualNetwork", "vnet-" + n[-1], n) for n in ("tenant-a", "tenant-b")], False)
    txn("delete Tenants, tenant pools and demo Interfaces",
        [delete(TG, "v1alpha1", "Tenant", n, BASE) for n in TENANTS] +
        [delete("core.eda.nokia.com", "v1", "IndexAllocationPool", p, n) for n in TENANTS for p in POOLNAMES.values()] +
        [delete("interfaces.eda.nokia.com", "v1", "Interface", i[0], BASE) for i in IFACES], False)
    txn("delete namespaces", [delete("core.eda.nokia.com", "v1", "Namespace", n, "eda-system") for n in ("tenant-a", "tenant-b")], False)
PY
case "$STEP" in platform|services|teardown) sleep 10; check ;; esac
REMOTE
