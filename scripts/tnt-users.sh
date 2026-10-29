#!/bin/bash
# Tenant users for the Service Tenancy demo: one Role, group and user per tenant namespace.
# Users tenant-a / tenant-b (password "password", lab only) can build VNETs in their own namespace only.
# The role's tableRules let the namespace dashboard show the tenant's own alarms and node state (none: nodes are Platform-owned).
# Tenants read only their three Platform-provided pools (tnt-trim-pools.sh removes the rest). With pools set to
# readWrite, the pools step shows the fork still refuses numbers outside the Tenant ranges.
# Tenants may author Filters, QoS ingress/egress policies and routing policies in their own namespace, and read
# ForwardingClasses and Queues. Node-wide kinds (ControlPlaneFilter, PolicyAttachment) and app deployments are not granted.
# Usage: tnt-users.sh apply|test|dash|pools|policies|delete   (dash: dashboard EQL; pools / policies: permission tests)
set -eu
STEP=${1:?apply|test|dash|pools|policies|delete}
SSH=/tmp/k0r4_key_tntusers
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
export CSEC=$(curl -sk -H "Authorization: Bearer $ADM" "$KC/admin/realms/eda/clients/$CID/client-secret" | python3 -c 'import json,sys; print(json.load(sys.stdin)["value"])')
python3 << 'PY'
import json, os, ssl, time, urllib.parse, urllib.request, urllib.error
EDA = os.environ["EDA"]; CSEC = os.environ["CSEC"]; STEP = os.environ["STEP"]
BASE = "clab-srl-leaf-spine-dcgw"
TG = "tenancy.dtrichards01.github.io"
ctx = ssl._create_unverified_context()

def login(user, password):
    data = urllib.parse.urlencode({"grant_type": "password", "client_id": "eda", "client_secret": CSEC,
                                   "scope": "openid", "username": user, "password": password}).encode()
    req = urllib.request.Request(EDA + "/core/httpproxy/v1/keycloak/realms/eda/protocol/openid-connect/token", data=data)
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=60) as r:
            return json.loads(r.read().decode()).get("access_token")
    except urllib.error.HTTPError as e:
        print("login %s failed: %s" % (user, e.code)); return None

def call(tok, method, path, body=None):
    req = urllib.request.Request(EDA + path, method=method,
        data=None if body is None else json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=60) as r:
            raw = r.read().decode()
            return r.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        raw = e.read().decode()
        try: return e.code, json.loads(raw)
        except Exception: return e.code, raw

def brief(x, n=300):
    s = x if isinstance(x, str) else json.dumps(x)
    return s if len(s) <= n else s[:n] + " ..."

def role(ns):
    return {
        "name": "vnet-builder", "namespace": ns,
        "description": "Service Tenancy: build VNETs in %s on granted Platform Interfaces" % ns,
        "resourceRules": [
            {"apiGroups": ["services.eda.nokia.com"], "resources": ["virtualnetworks", "bridgedomains", "bridgeinterfaces", "vlans"], "permissions": "readWrite"},
            {"apiGroups": ["services.eda.nokia.com"], "resources": ["*"], "permissions": "read"},
            {"apiGroups": ["core.eda.nokia.com"], "resources": ["indexallocationpools"], "permissions": "read"},
            {"apiGroups": [TG], "resources": ["grantedinterfaces"], "permissions": "read"},
            {"apiGroups": ["filters.eda.nokia.com"], "resources": ["filters", "prefixsets"], "permissions": "readWrite"},
            {"apiGroups": ["qos.eda.nokia.com"], "resources": ["ingresspolicys", "egresspolicys"], "permissions": "readWrite"},
            {"apiGroups": ["qos.eda.nokia.com"], "resources": ["forwardingclasss", "queues"], "permissions": "read"},
            {"apiGroups": ["routingpolicies.eda.nokia.com"], "resources": ["policys", "prefixsets", "communitysets", "aspathsets", "tagsets"],
             "permissions": "readWrite"},
        ],
        "tableRules": [{"path": ".namespace.resources.**", "permissions": "read"},
                       {"path": ".namespace.alarms.**", "permissions": "read"},
                       {"path": ".namespace.node.**", "permissions": "read"},
                       {"path": ".namespace.clienttables.**", "permissions": "read"},
                       {"path": ".namespace.apps.**", "permissions": "read"}],
    }

TENANTS = ("tenant-a", "tenant-b")
if STEP in ("apply", "delete"):
    adm = login("admin", "admin")
    st, groups = call(adm, "GET", "/core/admin/groups")
    groups = groups if isinstance(groups, list) else []
    st, users = call(adm, "GET", "/core/admin/users")
    users = users if isinstance(users, list) else []
    for t in TENANTS:
        gname = t + "-users"
        if STEP == "apply":
            st, res = call(adm, "POST", "/core/admin/namespaces/%s/roles" % t, role(t))
            if st == 409:
                st, res = call(adm, "PUT", "/core/admin/namespaces/%s/roles/vnet-builder" % t, role(t))
            print("role %s:vnet-builder" % t, st, brief(res))
            g = next((g for g in groups if g.get("name") == gname), None)
            if not g:
                st, res = call(adm, "POST", "/core/admin/groups", {"name": gname, "description": "Service Tenancy users for " + t})
                print("group", gname, st, brief(res))
                _, groups = call(adm, "GET", "/core/admin/groups")
                groups = groups if isinstance(groups, list) else []
                g = next((g for g in groups if g.get("name") == gname), None)
            if not g:
                print("group %s not found after create" % gname); continue
            st, res = call(adm, "PUT", "/core/admin/groups/%s/roles" % g["uuid"], [t + ":vnet-builder"])
            print("group %s roles" % gname, st, brief(res))
            u = next((u for u in users if u.get("username") == t), None)
            ubody = {"username": t, "email": t + "@tenancy.lab", "enabled": True, "firstName": t, "lastName": "demo"}
            if u:
                st, res = call(adm, "PUT", "/core/admin/users/" + u["uuid"], dict(ubody, uuid=u["uuid"]))
            else:
                st, res = call(adm, "POST", "/core/admin/users", ubody)
            print("user", t, st, brief(res))
            _, users = call(adm, "GET", "/core/admin/users")
            users = users if isinstance(users, list) else []
            u = next((u for u in users if u.get("username") == t), None)
            if u:
                st, res = call(adm, "PUT", "/core/admin/users/%s/resetpassword" % u["uuid"], {"value": "password", "temporary": False})
                print("user %s password" % t, st, brief(res))
                st, res = call(adm, "POST", "/core/admin/groups/%s/users" % g["uuid"], {"userID": u["uuid"]})
                print("user %s -> %s" % (t, gname), st, brief(res))
        else:
            u = next((u for u in users if u.get("username") == t), None)
            if u: print("delete user", t, call(adm, "DELETE", "/core/admin/users/" + u["uuid"])[0])
            g = next((g for g in groups if g.get("name") == gname), None)
            if g: print("delete group", gname, call(adm, "DELETE", "/core/admin/groups/" + g["uuid"])[0])
            print("delete role", t, call(adm, "DELETE", "/core/admin/namespaces/%s/roles/vnet-builder" % t)[0])

if STEP == "dash":
    QUERIES = [
        ("alarms", '.namespace.alarms.v1.alarm fields [ count(*) as count, severity ] where ( cleared = "false" and suppressed = "false")'),
        ("traffic rate", '.namespace.node.srl.interface.traffic-rate fields [sum(in-bps) as "In", sum(out-bps) as "Out"]'),
        ("interfaces", '.namespace.resources.cr.interfaces_eda_nokia_com.v1.interface fields [count(*) as count, status.operationalState]'),
        ("bridge domains", '.namespace.resources.cr.services_eda_nokia_com.v2.bridgedomain fields [count(*) as count, status.operationalState]'),
        ("BD VLANs (apps)", '.namespace.apps.bridgedomain.vlan fields [ count(.namespace.apps.bridgedomain.vlan.name) as "VLANs" ]'),
        ("BD statistics", '.namespace.node.normal.services_eda_nokia_com.v2.bridgedomain.statistics fields [ SUM(activeEntries) as "Active" ]'),
        ("router status", '.namespace.apps.router.status fields [ sum(numIRBInterfaces) as "IRB" ]'),
        ("endpoints", '.namespace.clienttables.networks fields [ count(mac) as "Endpoints" ]'),
    ]
    for t in TENANTS:
        tok = login(t, "password")
        if not tok: continue
        print("==", t)
        for ns in (t, BASE):
            for label, q in QUERIES:
                st, res = call(tok, "GET", "/core/query/v1/eql?" + urllib.parse.urlencode({"query": q, "namespaces": ns}))
                print("  %-26s %-15s HTTP %s %s" % (ns, label, st, brief(res, 150)))

if STEP == "pools":
    POOL_GVK = {"group": "core.eda.nokia.com", "version": "v1", "kind": "IndexAllocationPool"}
    def run(tok, crs, dry, title):
        st, res = call(tok, "POST", "/core/transaction/v2", {"crs": crs, "description": "pool test: " + title, "dryRun": dry})
        tid = res.get("id") if isinstance(res, dict) else None
        if not tid:
            return "POST %s %s" % (st, brief(res, 200))
        for _ in range(60):
            _, s = call(tok, "GET", "/core/transaction/v2/result/summary/%s" % tid)
            if isinstance(s, dict) and str(s.get("state", "")).lower() in ("complete", "failed"): break
            time.sleep(2)
        out = "txn %s %s" % (tid, "OK" if s.get("success") else "FAILED")
        if not s.get("success"):
            _, ex = call(tok, "GET", "/core/transaction/v2/result/execution/%s" % tid)
            errs = []
            if isinstance(ex, dict):
                for i in ex.get("intentsRun") or []:
                    errs += [er.get("rawError") or er.get("message") or er for er in i.get("errors") or []]
                errs += ex.get("generalErrors") or []
            out += " " + brief(errs or s, 260)
        return out
    def pool(name, ns, start, size):
        return {"type": {"create": {"value": {"apiVersion": "core.eda.nokia.com/v1", "kind": "IndexAllocationPool",
                "metadata": {"name": name, "namespace": ns}, "spec": {"segments": [{"start": start, "size": size}]}}}}}
    def vnet(ns, evi_pool):
        cr = {"apiVersion": "services.eda.nokia.com/v2", "kind": "VirtualNetwork", "metadata": {"name": "pool-test", "namespace": ns},
              "spec": {"bridgeDomains": [{"name": "pool-test-bd", "spec": {"type": "EVPNVXLAN", "eviPool": evi_pool,
                       "encapOptions": {"vxlan": {"vniPool": "tenancy-vni-pool", "tunnelIndexPool": "tenancy-tunnel-index-pool"}}}}],
                       "bridgeInterfaces": [{"name": "pool-test-bi", "spec": {"bridgeDomain": "pool-test-bd", "interface": "srl-leaf-1-ethernet-1-21",
                                             "interfaceNamespace": BASE, "vlanID": "150"}}]}}
        return [{"type": {"create": {"value": cr}}}]
    ta, tb = login("tenant-a", "password"), login("tenant-b", "password")
    print("tenant-a creates pool a-own-evi 10500-10599 (inside its EVI range 10000-10999):",
          run(ta, [pool("a-own-evi", "tenant-a", 10500, 100)], False, "tenant-a a-own-evi"))
    print("tenant-a creates pool a-bad-evi 101-110 (Platform EVI numbers):",
          run(ta, [pool("a-bad-evi", "tenant-a", 101, 10)], False, "tenant-a a-bad-evi"))
    print("tenant-a dry-run VNET using a-own-evi:", run(ta, vnet("tenant-a", "a-own-evi"), True, "vnet a-own-evi"))
    print("tenant-a dry-run VNET using a-bad-evi:", run(ta, vnet("tenant-a", "a-bad-evi"), True, "vnet a-bad-evi"))
    print("tenant-b creates a pool in tenant-a:", run(tb, [pool("b-in-a", "tenant-a", 11500, 10)], True, "tenant-b pool in tenant-a"))
    print("tenant-a creates a pool in the Platform namespace:", run(ta, [pool("a-in-base", BASE, 10500, 10)], True, "tenant-a pool in Platform"))
    print("cleanup:", run(ta, [{"type": {"delete": {"gvk": POOL_GVK, "name": n, "namespace": "tenant-a"}}} for n in ("a-own-evi", "a-bad-evi")],
                          False, "tenant-a delete test pools"))

if STEP == "policies":
    def probe(tok, title, gv, kind, name, ns, spec):
        cr = {"apiVersion": gv, "kind": kind, "metadata": {"name": name, "namespace": ns}, "spec": spec}
        st, res = call(tok, "POST", "/core/transaction/v2", {"crs": [{"type": {"create": {"value": cr}}}], "description": "policy test: " + title, "dryRun": True})
        tid = res.get("id") if isinstance(res, dict) else None
        if not tid:
            detail = res.get("causeIndexedCollection") if isinstance(res, dict) and res.get("causeIndexedCollection") else res
            print("  %-52s POST %s %s" % (title, st, brief(detail, 140 if st == 403 else 700))); return
        for _ in range(60):
            _, s = call(tok, "GET", "/core/transaction/v2/result/summary/%s" % tid)
            if isinstance(s, dict) and str(s.get("state", "")).lower() in ("complete", "failed"): break
            time.sleep(2)
        out = "dry-run txn %s %s" % (tid, "OK" if s.get("success") else "FAILED")
        if not s.get("success"):
            _, ex = call(tok, "GET", "/core/transaction/v2/result/execution/%s" % tid)
            errs = []
            if isinstance(ex, dict):
                for i in ex.get("intentsRun") or []:
                    errs += [er.get("rawError") or er.get("message") or er for er in i.get("errors") or []]
                errs += ex.get("generalErrors") or []
            out += " " + brief(errs or ex, 500)
        print("  %-52s %s" % (title, out))
    def lst(tok, title, path):
        st, res = call(tok, "GET", path)
        n = len(res.get("items") or []) if isinstance(res, dict) else "-"
        print("  %-52s GET %s items=%s" % (title, st, n))
    FILTER = {"entries": [{"type": "IPv4", "ipEntry": {"action": "Accept"}}]}
    IPOL = {"policers": [{"committedRateKbps": 100000, "committedBurstSizeBytes": 16000}]}
    RPOL = {"defaultAction": {"policyResult": "Reject"}}
    PSET = {"prefixes": [{"prefix": "10.99.0.0/24", "startRange": 24, "endRange": 24}]}
    ta = login("tenant-a", "password")
    print("== tenant-a")
    lst(ta, "list own ForwardingClasses (read)", "/apps/qos.eda.nokia.com/v2/namespaces/tenant-a/forwardingclasss")
    lst(ta, "list own Queues (read)", "/apps/qos.eda.nokia.com/v2/namespaces/tenant-a/queues")
    probe(ta, "create Filter in tenant-a", "filters.eda.nokia.com/v1", "Filter", "a-web", "tenant-a", FILTER)
    probe(ta, "create IngressPolicy in tenant-a", "qos.eda.nokia.com/v2", "IngressPolicy", "a-rate", "tenant-a", IPOL)
    probe(ta, "create routing Policy in tenant-a", "routingpolicies.eda.nokia.com/v1", "Policy", "a-deny", "tenant-a", RPOL)
    probe(ta, "create routing PrefixSet in tenant-a", "routingpolicies.eda.nokia.com/v1", "PrefixSet", "a-net", "tenant-a", PSET)
    probe(ta, "create Filter in tenant-b (expect 403)", "filters.eda.nokia.com/v1", "Filter", "a-web", "tenant-b", FILTER)
    probe(ta, "create Filter in the Platform namespace (expect 403)", "filters.eda.nokia.com/v1", "Filter", "a-web", BASE, FILTER)
    probe(ta, "create ControlPlaneFilter in tenant-a (expect 403)", "filters.eda.nokia.com/v1", "ControlPlaneFilter", "a-cpm", "tenant-a", {})
    probe(ta, "create ForwardingClass in tenant-a (expect 403)", "qos.eda.nokia.com/v2", "ForwardingClass", "a-fc", "tenant-a", {})

if STEP == "test":
    def lst(tok, path):
        st, res = call(tok, "GET", path)
        n = len(res.get("items") or []) if isinstance(res, dict) else "-"
        return "%s items=%s" % (st, n)
    def dry(tok, ns, iface, vlan):
        cr = {"apiVersion": "services.eda.nokia.com/v2", "kind": "VirtualNetwork", "metadata": {"name": "user-test", "namespace": ns},
              "spec": {"bridgeDomains": [{"name": "user-test-bd", "spec": {"type": "EVPNVXLAN", "eviPool": "tenancy-evi-pool",
                       "encapOptions": {"vxlan": {"vniPool": "tenancy-vni-pool", "tunnelIndexPool": "tenancy-tunnel-index-pool"}}}}],
                       "bridgeInterfaces": [{"name": "user-test-bi", "spec": {"bridgeDomain": "user-test-bd", "interface": iface,
                                             "interfaceNamespace": BASE, "vlanID": vlan}}]}}
        st, res = call(tok, "POST", "/core/transaction/v2", {"crs": [{"type": {"create": {"value": cr}}}], "description": "user test", "dryRun": True})
        tid = res.get("id") if isinstance(res, dict) else None
        if not tid: return "POST %s %s" % (st, brief(res, 200))
        for _ in range(60):
            _, s = call(tok, "GET", "/core/transaction/v2/result/summary/%s" % tid)
            if isinstance(s, dict) and str(s.get("state", "")).lower() in ("complete", "failed"): break
            time.sleep(2)
        return "txn %s success=%s" % (tid, s.get("success"))
    for t, other in (("tenant-a", "tenant-b"), ("tenant-b", "tenant-a")):
        tok = login(t, "password")
        if not tok: continue
        print("==", t)
        print("  list own VirtualNetworks      ", lst(tok, "/apps/services.eda.nokia.com/v2/namespaces/%s/virtualnetworks" % t))
        print("  list own GrantedInterfaces    ", lst(tok, "/apps/%s/v1alpha1/namespaces/%s/grantedinterfaces" % (TG, t)))
        print("  list %s VirtualNetworks  " % other, lst(tok, "/apps/services.eda.nokia.com/v2/namespaces/%s/virtualnetworks" % other))
        print("  list Platform Interfaces      ", lst(tok, "/apps/interfaces.eda.nokia.com/v1/namespaces/%s/interfaces" % BASE))
        print("  list Platform Tenants         ", lst(tok, "/apps/%s/v1alpha1/namespaces/%s/tenants" % (TG, BASE)))
        own_if = "srl-leaf-1-ethernet-1-20" if t == "tenant-a" else "srl-leaf-3-ethernet-1-20"
        print("  dry-run VNET in own ns         ", dry(tok, t, "srl-leaf-1-ethernet-1-21", "150" if t == "tenant-a" else "250"))
        print("  dry-run VNET in %s       " % other, dry(tok, other, own_if, "null"))
PY
REMOTE
