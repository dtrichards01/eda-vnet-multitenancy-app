#!/bin/bash
# R1 dataplane test for the Service Tenancy demo on existing, unused client links (eth2 of the vnet-1/vnet-2 clients).
#   tenant-a: client-1 eth2 (srl-leaf-2 e1-5) 10.99.0.1, client-2 eth2 (srl-leaf-1 e1-6) 10.99.0.2
#   tenant-b: client-5 eth2 (srl-leaf-6 e1-5) 10.99.0.3, client-6 eth2 (srl-leaf-5 e1-6) 10.99.0.4
# One shared subnet, so a failed cross-tenant ping shows isolation, not a missing route.
# Platform grants are applied as admin; VNET changes are made as the tenant users. Cleanup removes exactly these.
# alarm: takes client-1 eth2 down, compares what admin and tenant-a see (alarms, Interface and BridgeDomain state), then brings it up.
# R1_TENANTS limits the run, for example R1_TENANTS=tenant-a for the lasting tenant-a demo (DC1 only, no DCI).
# prune: as the tenant user, removes every BridgeInterface except the clients from the VNET (unwired demo ports).
# Usage: [R1_TENANTS="tenant-a tenant-b"] tnt-r1.sh apply|test|alarm|prune|cleanup
set -eu
STEP=${1:?apply|test|alarm|prune|cleanup}
R1_TENANTS=${R1_TENANTS:-tenant-a tenant-b}
SSH=/tmp/k0r4_key_tntr1
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "STEP=$STEP R1_TENANTS='$R1_TENANTS' bash -s" << 'REMOTE'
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

export R1_TENANTS
HOSTS=""
for h in client-1:10.99.0.1:tenant-a client-2:10.99.0.2:tenant-a client-5:10.99.0.3:tenant-b client-6:10.99.0.4:tenant-b; do
  case " $R1_TENANTS " in *" ${h##*:} "*) HOSTS="$HOSTS $h" ;; esac
done

clients_up() {
  for h in $HOSTS; do IFS=: read c ip t <<< "$h"
    docker exec "$c" sh -c "ip addr replace $ip/24 dev eth2 && ip link set eth2 up"; echo "  $c eth2 $ip/24 ($t)"; done
}
clients_down() {
  for h in $HOSTS; do IFS=: read c ip t <<< "$h"
    docker exec "$c" sh -c "ip addr del $ip/24 dev eth2 2>/dev/null; ip neigh flush dev eth2" || true; echo "  $c eth2 $ip removed"; done
}
dataplane() {
  echo "== ping matrix (from -> to: result)"
  for src in $HOSTS; do IFS=: read sc sip st <<< "$src"
    for dst in $HOSTS; do IFS=: read dc dip dt <<< "$dst"
      [ "$sc" = "$dc" ] && continue
      if docker exec "$sc" ping -c 3 -W 1 -I eth2 "$dip" > /dev/null 2>&1; then r=REACHABLE; else r=unreachable; fi
      exp=$([ "$st" = "$dt" ] && echo REACHABLE || echo unreachable)
      printf '  %-9s(%s) -> %-9s(%s): %-11s %s\n' "$sc" "$st" "$dc" "$dt" "$r" "$([ "$r" = "$exp" ] && echo ok || echo UNEXPECTED)"
    done
  done
  echo "== leaf MAC tables (tenant mac-vrfs)"
  for p in "srl-leaf-1 tenant-a-l2" "srl-leaf-2 tenant-a-l2" "srl-leaf-5 tenant-b-l2" "srl-leaf-6 tenant-b-l2"; do set -- $p
    case " $R1_TENANTS " in *" ${2%-l2} "*) ;; *) continue ;; esac
    echo "-- $1 $2"
    docker exec "$1" sr_cli -d "show network-instance $2 bridge-table mac-table all" 2>/dev/null | grep -E 'learnt|evpn|Total' | grep -v -E '^\s*$' | head -8 || echo "   (no $2 on $1)"
  done
}

py() {
STEP=$1 python3 << 'PY'
import json, os, ssl, time, urllib.parse, urllib.request, urllib.error
EDA = os.environ["EDA"]; CSEC = os.environ["CSEC"]; STEP = os.environ["STEP"]
TENANTS = os.environ["R1_TENANTS"].split()
BASE = "clab-srl-leaf-spine-dcgw"; TG = "tenancy.dtrichards01.github.io"
ctx = ssl._create_unverified_context()
def login(user, password):
    data = urllib.parse.urlencode({"grant_type": "password", "client_id": "eda", "client_secret": CSEC,
                                   "scope": "openid", "username": user, "password": password}).encode()
    req = urllib.request.Request(EDA + "/core/httpproxy/v1/keycloak/realms/eda/protocol/openid-connect/token", data=data)
    with urllib.request.urlopen(req, context=ctx, timeout=60) as r:
        return json.loads(r.read().decode()).get("access_token")
def call(tok, method, path, body=None):
    req = urllib.request.Request(EDA + path, method=method, data=None if body is None else json.dumps(body).encode(),
                                 headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=60) as r:
            raw = r.read().decode(); return r.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        raw = e.read().decode()
        try: return e.code, json.loads(raw)
        except Exception: return e.code, raw
def brief(x, n=400):
    s = x if isinstance(x, str) else json.dumps(x); return s if len(s) <= n else s[:n] + " ..."
def txn(tok, who, title, value):
    st, res = call(tok, "POST", "/core/transaction/v2", {"crs": [{"type": {"replace": {"value": value}}}], "description": "tenancy R1 " + title, "dryRun": False})
    tid = res.get("id") if isinstance(res, dict) else None
    if not tid:
        print("  %-8s %-46s POST %s %s" % (who, title, st, brief(res))); return
    s = {}
    for _ in range(90):
        _, s = call(tok, "GET", "/core/transaction/v2/result/summary/%s" % tid)
        if isinstance(s, dict) and str(s.get("state", "")).lower() in ("complete", "failed"): break
        time.sleep(2)
    _, ex = call(tok, "GET", "/core/transaction/v2/result/execution/%s" % tid)
    nodes = sorted({n.get("name") for n in (ex.get("nodesWithConfigChanges") or [])}) if isinstance(ex, dict) else []
    print("  %-8s %-46s txn %s %s nodes=%s" % (who, title, tid, "OK" if s.get("success") else "FAILED", nodes))
    if not s.get("success") and isinstance(ex, dict):
        for i in ex.get("intentsRun") or []:
            for er in i.get("errors") or []:
                print("      error:", brief(er.get("rawError") or er.get("message") or er))
        for er in ex.get("generalErrors") or []:
            print("      error:", brief(er))

GRANTS = {"tenant-a": ["srl-leaf-2-ethernet-1-5", "srl-leaf-1-ethernet-1-6"],
          "tenant-b": ["srl-leaf-6-ethernet-1-5", "srl-leaf-5-ethernet-1-6"]}
BIS = {"tenant-a": [("a-client1", "srl-leaf-2-ethernet-1-5"), ("a-client2", "srl-leaf-1-ethernet-1-6")],
       "tenant-b": [("b-client5", "srl-leaf-6-ethernet-1-5"), ("b-client6", "srl-leaf-5-ethernet-1-6")]}
VNET = {"tenant-a": ("vnet-a", "tenant-a-l2"), "tenant-b": ("vnet-b", "tenant-b-l2")}
GRANTS = {t: v for t, v in GRANTS.items() if t in TENANTS}
BIS = {t: v for t, v in BIS.items() if t in TENANTS}

def clean(obj):
    return {"apiVersion": obj["apiVersion"], "kind": obj["kind"],
            "metadata": {k: v for k, v in obj["metadata"].items() if k in ("name", "namespace", "labels", "annotations")},
            "spec": obj["spec"]}

if STEP in ("apply", "cleanup"):
    adm = login("admin", "admin")
    if STEP == "apply":
        print("== Platform admin: grant the client ports")
        for t, ports in GRANTS.items():
            st, cur = call(adm, "GET", "/apps/%s/v1alpha1/namespaces/%s/tenants/%s" % (TG, BASE, t))
            v = clean(cur); g = v["spec"].setdefault("interfaces", [])
            have = {x.get("interface") for x in g}
            g += [{"interface": p, "untagged": True} for p in ports if p not in have]
            txn(adm, "admin", "Tenant %s: grant %s" % (t, ", ".join(p.replace("srl-", "").replace("ethernet-", "e") for p in ports)), v)
    print("== tenant users: %s client BridgeInterfaces in their own VNET" % ("add" if STEP == "apply" else "remove"))
    for t, bis in BIS.items():
        tok = login(t, "password")
        name, bd = VNET[t]
        st, cur = call(tok, "GET", "/apps/services.eda.nokia.com/v2/namespaces/%s/virtualnetworks/%s" % (t, name))
        if st != 200:
            print("  %s GET %s: %s %s" % (t, name, st, brief(cur))); continue
        v = clean(cur); names = {n for n, _ in bis}
        rows = [b for b in v["spec"].get("bridgeInterfaces") or [] if b.get("name") not in names]
        if STEP == "apply":
            rows += [{"name": n, "spec": {"bridgeDomain": bd, "interface": i, "interfaceNamespace": BASE, "vlanID": "null"}} for n, i in bis]
        v["spec"]["bridgeInterfaces"] = rows
        txn(tok, t, "%s/%s: %s %s" % (t, name, "add" if STEP == "apply" else "remove", ", ".join(names)), v)
    if STEP == "cleanup":
        print("== Platform admin: remove the client port grants")
        for t, ports in GRANTS.items():
            st, cur = call(adm, "GET", "/apps/%s/v1alpha1/namespaces/%s/tenants/%s" % (TG, BASE, t))
            v = clean(cur)
            v["spec"]["interfaces"] = [x for x in v["spec"].get("interfaces") or [] if x.get("interface") not in ports]
            txn(adm, "admin", "Tenant %s: remove client port grants" % t, v)

if STEP == "prune":
    print("== tenant users: keep only the client BridgeInterfaces in their VNET")
    for t, bis in BIS.items():
        tok = login(t, "password")
        name, bd = VNET[t]
        st, cur = call(tok, "GET", "/apps/services.eda.nokia.com/v2/namespaces/%s/virtualnetworks/%s" % (t, name))
        if st != 200:
            print("  %s GET %s: %s %s" % (t, name, st, brief(cur))); continue
        v = clean(cur); names = {n for n, _ in bis}
        rows = v["spec"].get("bridgeInterfaces") or []
        drop = sorted(b.get("name") for b in rows if b.get("name") not in names)
        if not drop:
            print("  %s/%s: nothing to remove" % (t, name)); continue
        v["spec"]["bridgeInterfaces"] = [b for b in rows if b.get("name") in names]
        txn(tok, t, "%s/%s: remove %s" % (t, name, ", ".join(drop)), v)

if STEP == "test":
    print("== EDA view as each tenant user")
    for t in TENANTS:
        tok = login(t, "password")
        name, bd = VNET[t]
        _, v = call(tok, "GET", "/apps/services.eda.nokia.com/v2/namespaces/%s/virtualnetworks/%s" % (t, name))
        _, b = call(tok, "GET", "/apps/services.eda.nokia.com/v2/namespaces/%s/bridgedomains/%s" % (t, bd))
        _, g = call(tok, "GET", "/apps/%s/v1alpha1/namespaces/%s/grantedinterfaces" % (TG, t))
        print("  %s VNET %s status=%s | BD %s status=%s | granted=%s" % (
            t, name, brief((v or {}).get("status"), 160), bd, brief({k: (b.get("status") or {}).get(k) for k in ("operationalState", "evi", "vni")}, 160),
            sorted(i["metadata"]["name"] for i in (g.get("items") or []))))

if STEP == "alarm-check":
    def eql(tok, ns, q):
        st, res = call(tok, "GET", "/core/query/v1/eql?" + urllib.parse.urlencode({"query": q, "namespaces": ns}))
        return st, (res.get("data") if isinstance(res, dict) else res)
    AQ = '.namespace.alarms.v1.alarm fields [ type, severity, kind, resource ] where ( cleared = "false" and suppressed = "false" )'
    IQ = '.namespace.resources.cr.interfaces_eda_nokia_com.v1.interface fields [ name, status.operationalState ] where ( name = "srl-leaf-2-ethernet-1-5" )'
    adm = login("admin", "admin"); ta = login("tenant-a", "password")
    st, al = eql(adm, BASE, AQ)
    mine = [a for a in al or [] if "leaf-2-ethernet-1-5" in json.dumps(a) or "tenant-a" in json.dumps(a)] if st == 200 else al
    print("  admin    %-26s alarms about leaf-2 e1-5 / tenant-a: %s" % (BASE, brief(mine, 500)))
    st, ifs = eql(adm, BASE, IQ)
    print("  admin    %-26s Interface srl-leaf-2-ethernet-1-5: %s" % (BASE, brief(ifs, 200)))
    st, al = eql(ta, "tenant-a", AQ)
    print("  tenant-a %-26s alarms: HTTP %s %s" % ("tenant-a", st, brief(al, 300)))
    _, b = call(ta, "GET", "/apps/services.eda.nokia.com/v2/namespaces/tenant-a/bridgedomains/tenant-a-l2")
    _, v = call(ta, "GET", "/apps/services.eda.nokia.com/v2/namespaces/tenant-a/virtualnetworks/vnet-a")
    print("  tenant-a %-26s BD tenant-a-l2 operationalState=%s, VNET vnet-a operationalState=%s" % (
        "tenant-a", (b.get("status") or {}).get("operationalState"), ((v or {}).get("status") or {}).get("operationalState")))
PY
}

case "$STEP" in
  apply) py apply; echo "== client eth2 addresses"; clients_up; sleep 20; dataplane ;;
  test) py test; dataplane ;;
  prune) py prune; sleep 30; py alarm-check ;;
  cleanup) py cleanup; echo "== client eth2 addresses"; clients_down ;;
  alarm)
    echo "== baseline"; py alarm-check
    echo "== client-1 eth2 DOWN (srl-leaf-2 e1-5 loses carrier)"; docker exec client-1 ip link set eth2 down; sleep 60; py alarm-check
    echo "== client-1 eth2 UP"; docker exec client-1 ip link set eth2 up; sleep 60; py alarm-check
    dataplane ;;
esac
REMOTE
