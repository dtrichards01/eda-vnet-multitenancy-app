#!/usr/bin/env python3
"""Build v2.1 of the requirements document from v2.0: prototype results (Section 20.10),
updated gap evidence, G9 to G11 and B1, and the BD-4 revision.

Usage: doc-v21.py <v2.0.docx> <v2.1.docx>
Paragraph and table indexes are from scripts/doc-inspect.py on the v2.0 file.
"""
import copy
import sys

import docx
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph

src, dst = sys.argv[1], sys.argv[2]
d = docx.Document(src)
P = [Paragraph(e, d) for e in d.element.body.iterchildren() if e.tag.endswith('}p')]
T = d.tables


def expect(p, start):
    if not p.text.startswith(start):
        sys.exit("unexpected paragraph: %r (wanted %r)" % (p.text[:60], start))


def note(p, text):
    """Append an italic version note, sized like the paragraph's last run."""
    last = p.runs[-1]
    r = p.add_run(" " + text)
    r.italic = True
    r.font.size = last.font.size


def set_text(p, text):
    p.runs[0].text = text
    for r in p.runs[1:]:
        r._r.getparent().remove(r._r)


def replace_in(p, old, new):
    for r in p.runs:
        if old in r.text:
            r.text = r.text.replace(old, new)
            return
    sys.exit("text not found in one run: %r" % old)


def cell(t, row, col, text):
    set_text(t.rows[row].cells[col].paragraphs[0], text)


def add_row(t, texts):
    tr = copy.deepcopy(t.rows[-1]._tr)
    t._tbl.append(tr)
    for c, text in enumerate(texts):
        cell(t, len(t.rows) - 1, c, text)


def after(p, text, style):
    el = OxmlElement("w:p")
    p._p.addnext(el)
    np = Paragraph(el, p._parent)
    np.style = d.styles[style]
    np.add_run(text)
    return np


# ---- front matter
expect(P[2], "Status: Draft | Version: 2.0")
replace_in(P[2], "Version: 2.0", "Version: 2.1")
expect(P[6], "Changes in v2.0.")
P[6].runs[0].text = "Changes in v2.1. "
P[6].runs[1].text = (
    "Section 20.10 records the prototype built after v2.0 and tested on 29 October 2026: a Services App fork "
    "(v7.0.1-xns3) and the Service Tenancy App (v0.2.2). With the fork, the model works end to end for L2 VNETs on "
    "EDA 26.8.1. A supported product still needs Nokia to deliver the gaps natively. Section 20.5 now carries the "
    "tested evidence for G1 to G8 and adds G9 to G11 and bug B1, found in testing. BD-4 is revised: the Platform sets "
    "each tenant's EVI, VNI and tunnel index ranges. v2.0 (28 October 2026) recorded evidence E1 to E9 and gaps G1 to "
    "G8, concluded that native Service Tenancy is the right approach, and moved Appendix A (Nutanix) out of V1 scope.")
for s in d.sections:
    for p in s.header.paragraphs + s.footer.paragraphs:
        for r in p.runs:
            r.text = r.text.replace("v2.0", "v2.1")

# ---- 3.2 tenant-owned state
expect(P[35], "Namespace-aware allocation resources.")
note(P[35], "v2.1: the tenant's EVI, VNI and tunnel index pools are created by the Platform from the Tenant's ranges "
            "and are read-only to the tenant (BD-4).")
expect(P[37], "Native service policies")
note(P[37], "v2.1: tenants author Filters, QoS ingress and egress policies and routing policies in their namespace. "
            "Applying them to services on Platform ports needs G11.")

# ---- 8 native service configuration
expect(P[94], "Namespace-aware allocation resources.")
note(P[94], "v2.1: native pools in the tenant namespace, set by the Platform within the Tenant's ranges (BD-4, G9).")
expect(P[98], "Native policies.")
note(P[98], "v2.1: authoring tested; attachment on Platform ports needs G11.")

# ---- 12 decision register
bd = T[2]
note(bd.rows[1].cells[1].paragraphs[0],
     "v2.1: prototyped in a Services fork (interfaceNamespace and nodeNamespace, Section 20.10).")
note(bd.rows[4].cells[1].paragraphs[0],
     "v2.1: revised. Pools stay native EDA resources, but the Platform owns the numbering. Each Tenant carries EVI, "
     "VNI and tunnel index ranges, checked against the Platform pools and other Tenants. The tenant's three pools are "
     "created by the Platform from those ranges and are read-only to the tenant; the other bootstrapped pools are "
     "removed. Needed because bootstrap copies identical pools into every namespace (G9) and uniqueness is not "
     "fabric-wide (G3).")
note(bd.rows[5].cells[1].paragraphs[0],
     "v2.1: Service Tenancy also holds the tenant's number ranges (BD-4). The Platform may limit which policies a "
     "tenant applies on shared ports (G11).")

# ---- 14 acceptance criteria
expect(P[146], "8. A null/untagged")
note(P[146], "v2.1: met at grant level (Section 20.10).")
expect(P[153], "15. Existing namespace-aware")
note(P[153], "v2.1: revised with BD-4. Service Tenancy holds the tenant's EVI, VNI and tunnel index ranges; the pools "
             "and the allocation stay native.")

# ---- 15 validation items
expect(P[158], "Cross-scope Interface resolution")
note(P[158], "v2.1: proven with the Services fork (Section 20.10). Still needs G1 and G2 natively.")
expect(P[159], "Enforcement integration")
note(P[159], "v2.1: enforced inside the fork's intents only; other Apps and paths bypass it (G4).")
expect(P[160], "Null/untagged realisation")
note(P[160], "v2.1: tested. Untagged tenant attachments carried traffic. Two tenants cannot hold untagged grants on "
             "one port, and an untagged attachment on a port granted only VLANs is refused.")
expect(P[161], "Dynamic loopback consumption")
note(P[161], "v2.1: not built; routed services were outside the prototype.")
expect(P[162], "Dependency tracking")
note(P[162], "v2.1: not built. Granted Interfaces show what is granted, not what is in use.")
expect(P[163], "Association cleanup")
note(P[163], "v2.1: removing a tenant BridgeInterface removes its leaf configuration in the Platform namespace "
             "(tested). The prototype keeps no association metadata.")
expect(P[164], "Tenant-safe application surface")
note(P[164], "v2.1: tested. API access is scoped to the tenant namespace, but the transaction summary list is not "
             "(G7), and the UI shows pages tenants cannot use (G10).")

# ---- 16 design items
expect(P[167], "Stable cross-scope Interface identity")
note(P[167], "v2.1: the fork uses a separate field, BridgeInterface.spec.interfaceNamespace.")

# ---- 17 non-goals
expect(P[184], "Generic Service Tenancy allocation")
note(P[184], "v2.1: unchanged. Service Tenancy sets ranges (BD-4); native pools allocate.")

# ---- 20.1 to 20.9
expect(P[206], "V1 cannot be built on EDA 26.8.1.")
note(P[206], "v2.1: still true natively. The prototype in Section 20.10 adds the missing references in a Services "
             "fork and shows the model works end to end for L2 VNETs. Native adoption, plus G3, G4 and G6, is "
             "needed for a supported product.")
expect(P[207], "One workaround was considered and rejected")
replace_in(P[207], "Work stops at gap identification until Nokia closes gaps G1 to G4.",
           "The prototype in Section 20.10 does not use it: the tenant's service stays in the tenant namespace and is "
           "configured on Platform leaves.")
expect(P[208], "20.2 Test environment and method")
set_text(P[208], "20.2 Test environment and method (E1 to E9)")

g = T[4]
cell(g, 1, 2, "E3, E4, E5. Prototyped as interfaceNamespace on BridgeInterface only (20.10)")
cell(g, 2, 2, "E1, E2, E3. Prototyped as nodeNamespace on BridgeDomainDeployment, L2 only (20.10)")
set_text(g.rows[3].cells[1].paragraphs[0],
         g.rows[3].cells[1].text.rstrip(".") + ". Also device-level names on a shared node, for example mac-vrf names.")
cell(g, 3, 2, "Held only by per-tenant ranges enforced in the fork. mac-vrf names can still clash")
cell(g, 4, 2, "Enforced only inside the fork; other Apps bypass it")
cell(g, 5, 2, "Tested: the tenant's picker is empty. The prototype lists Granted Interfaces instead")
set_text(g.rows[6].cells[1].paragraphs[0],
         g.rows[6].cells[1].text.rstrip(".") + ", plus interface traffic, bridge-domain statistics and endpoints "
         "(Network Client Provider). Every Services state handler that reads node state must read it from the node "
         "namespace.")
cell(g, 6, 2, "Fork fix: real L2 status and alarms in the tenant namespace. Still empty: traffic, statistics, endpoints")
cell(g, 7, 2, "Tested: revert, restore and content are scoped. The summary list shows every transaction to every "
              "tenant, and role urlRules cannot hide it")
add_row(g, ["G9", "Tenant allocation pools: a bootstrap that copies only selected resources, with per-namespace "
                  "ranges, or allow App intents to manage pools.",
            "Bootstrap copied 28 identical pools; 25 removed. App writes to pools are denied", "Required"])
add_row(g, ["G10", "UI navigation and Home per role: hide pages a user's roles cannot read, and let the Platform admin "
                   "set a default navigation panel and Home dashboard per role or namespace.",
            "Tenants see Platform pages that return No permission", "Required"])
add_row(g, ["G11", "Tenant filters and QoS on its own services on Platform ports, within limits the Platform sets. "
                   "The Filters and QoS Apps need the same node-namespace change as BridgeDomainDeployment.",
            "Tenants can author them (403 elsewhere). The fork refuses them on a cross-namespace BridgeInterface",
            "Required"])
add_row(g, ["B1", "Bug: eda-api's Keycloak URL ends in a dot that NO_PROXY does not match, which breaks user "
                  "management behind a proxy.",
            "Fix must be reapplied after every install", "Bug"])
expect(P[222], "")
P[222].add_run("G9 to G11 and B1 were added in v2.1 from prototype testing. B numbers are product bugs.")

expect(P[224], "Ask Nokia for G1 to G4 together")
note(P[224], "v2.1: the prototype follows this direction.")
expect(P[231], "20.8 Optional prototype route")
set_text(P[231], "20.8 Prototype route")
note(P[232], "v2.1: built after v2.0 from the public v7.0.1 image, because the Gogs source returns 401 since 26.8.1. "
             "See Section 20.10.")
expect(P[234], "Review Sections 20.5 and 20.6")
set_text(P[234], "Review Sections 20.5, 20.6 and 20.10 with the Nokia EDA services and core teams and agree ownership "
                 "of G1 to G11.")
set_text(P[235], "Decide whether Nokia adopts the fork's changes natively: interfaceNamespace (G1), nodeNamespace (G2) "
                 "and the state-handler fix (G6).")
set_text(P[236], "G7 was tested in v2.1. The remaining ask is a transaction summary list filtered by namespace.")

# ---- 20.10 prototype results
expect(P[237], "Revisit BD-1 wording")
x = after(P[237], "20.10 Prototype results", "Heading 2")
x = after(x, "Built after v2.0 and tested on 29 October 2026 on the same EDA 26.8.1 lab. The Platform namespace is "
             "clab-srl-leaf-spine-dcgw. Tenant namespaces tenant-a and tenant-b were created with "
             "bootstrap.fromNamespace, each with one tenant user. Both Apps are unsupported dev builds from a private "
             "catalog and registry. Detailed results and transaction IDs are in docs/nokia-issues-triage.md in the "
             "project repository.", "Normal")
x = after(x, "Built", "Heading 3")
for text in [
    "Services v7.0.1-xns3, generated by a patch script from the public v7.0.1 image. "
    "BridgeInterface.spec.interfaceNamespace attaches a tenant BridgeInterface to a Platform Interface (G1). "
    "BridgeDomainDeployment.spec.nodeNamespace configures tenant L2 services on Platform leaves (G2). The intents "
    "enforce grants, VLAN ranges and tenant number ranges, and refuse explicit route targets (interim G3 and G4). "
    "The BridgeDomain and BridgeInterface state handlers read leaf state from the node namespace (G6, status and "
    "alarms).",
    "Service Tenancy v0.2.2. Tenant, in the Platform namespace: interface grants by name or label selector, untagged "
    "or VLAN ranges, and EVI, VNI and tunnel index ranges, checked against the Platform pools and other Tenants. "
    "GrantedInterface, read-only, in the tenant namespace.",
    "Tenant role vnet-builder, own namespace only: build VNETs; author Filters, QoS ingress and egress policies and "
    "routing policies; read QoS forwarding classes and queues; read its own state tables. Each tenant namespace keeps "
    "only its EVI, VNI and tunnel index pools (BD-4).",
]:
    x = after(x, text, "List Bullet")
x = after(x, "Results", "Heading 3")
for text in [
    "Build: two tenants built VNETs on granted Platform ports, including one shared Dot1q port split by VLAN range "
    "(tenant-a 100-199, tenant-b 200-299). Numbers came from the tenant ranges.",
    "Guardrails: refused ports not granted, VLANs out of range, untagged use of a port granted only VLANs, numbers "
    "outside the tenant ranges, explicit route targets, a namespace with no Tenant, and Tenants overlapping the "
    "Platform pools or another Tenant.",
    "Access: tenants read and write only their own namespace; other tenants and the Platform return 403. Tenants "
    "revert only their own transactions. Restore is denied.",
    "Dataplane: both tenants used the same subnet on shared leaves. Pings worked within each tenant and failed "
    "across tenants (12 of 12 as expected). MACs were learned over EVPN on each tenant's own VNI.",
    "Tenant view: real status (Up, Degraded, Down). A client link failure raised BridgeInterfaceDown and "
    "BridgeDomainDegraded in the tenant namespace, and both cleared on recovery. Traffic, statistics and endpoints "
    "stay empty (G6).",
    "Cluster-level capabilities (Section 4.2): tenants see every transaction summary (G7). Tenants get 403 on "
    "branches, users and groups. PipelineDefinitions are not namespaced, and tenants have no access. Merge requests "
    "have no list endpoint in the API and were not tested. Users, groups, password policy and identity provider sit "
    "in one realm for the cluster, which matches the V1 non-goals.",
]:
    x = after(x, text, "List Bullet")
x = after(x, "Not built in the prototype", "Heading 3")
for text in [
    "Routed tenant services (Router, IRB, RoutedInterface) and dynamic loopback fulfilment (Section 7).",
    "Configlets and Platform extensions (Section 9).",
    "Dependency tracking, release checks and quotas.",
    "Applying tenant filters and QoS to services on Platform ports (G11).",
    "Multihoming and uplinks on tenant attachments, DCI, and vendors other than SR Linux. The fork allows SR OS "
    "nodes but they were not tested.",
    "UI changes (G10).",
]:
    x = after(x, text, "List Bullet")

d.save(dst)
print("saved", dst)
