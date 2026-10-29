"""Build v2.0 of the requirements document from v1.9 (adds Section 20, Platform Gaps and Evidence)."""
import copy
import datetime
import shutil
from xml.sax.saxutils import escape

import docx
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
from docx.table import Table
from docx.text.paragraph import Paragraph

SRC = r"C:\Users\darrenri\Downloads\EDA_VNET_Service_Multitenancy_Requirements_Architecture_v1.9.docx"
OUT = r"C:\Users\darrenri\Downloads\EDA_VNET_Service_Multitenancy_Requirements_Architecture_v2.0.docx"
COPY = r"C:\Users\darrenri\Projects\EDA-vnet-multitenancy-app\docs\EDA_VNET_Service_Multitenancy_Requirements_Architecture_v2.0.docx"

d = docx.Document(SRC)
paras = d.paragraphs


def find(prefix):
    for p in d.paragraphs:
        if p.text.startswith(prefix):
            return p
    raise SystemExit("paragraph not found: " + prefix)


def replace_in_runs(p, old, new):
    for r in p.runs:
        if old in r.text:
            r.text = r.text.replace(old, new)
            return True
    return False


def append_text(p, text):
    run = p.add_run(text)
    if p.runs and len(p.runs) > 1:
        src = p.runs[0]._r.rPr
        if src is not None:
            run._r.insert(0, copy.deepcopy(src))
    return run


def par_after(anchor_el, text, style="Normal", bold_lead=None):
    new_p = parse_xml("<w:p %s/>" % nsdecls("w"))
    anchor_el.addnext(new_p)
    p = Paragraph(new_p, d._body)
    p.style = d.styles[style]
    if bold_lead:
        p.add_run(bold_lead).bold = True
    if text:
        p.add_run(text)
    return p


def cell_xml(text, width, header):
    fill = '<w:shd w:val="clear" w:color="auto" w:fill="17365D"/>' if header else ""
    color = '<w:color w:val="FFFFFF"/>' if header else ""
    border = "".join('<w:%s w:val="single" w:sz="4" w:space="0" w:color="000000"/>' % s
                     for s in ("top", "left", "bottom", "right"))
    lines = text.split("\n")
    pars = "".join(
        '<w:p><w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/></w:pPr>'
        '<w:r><w:rPr>%s<w:sz w:val="17"/></w:rPr><w:t xml:space="preserve">%s</w:t></w:r></w:p>'
        % (color, escape(line)) for line in lines)
    return ('<w:tc><w:tcPr><w:tcW w:w="%d" w:type="dxa"/><w:tcBorders>%s</w:tcBorders>%s'
            '<w:vAlign w:val="center"/></w:tcPr>%s</w:tc>' % (width, border, fill, pars))


def table_after(anchor_el, headers, rows, widths):
    grid = "".join('<w:gridCol w:w="%d"/>' % w for w in widths)
    head = '<w:tr><w:trPr><w:tblHeader/><w:jc w:val="center"/></w:trPr>%s</w:tr>' % "".join(
        cell_xml(h, w, True) for h, w in zip(headers, widths))
    body = "".join('<w:tr><w:trPr><w:jc w:val="center"/></w:trPr>%s</w:tr>' % "".join(
        cell_xml(c, w, False) for c, w in zip(r, widths)) for r in rows)
    xml = ('<w:tbl %s><w:tblPr><w:tblW w:w="%d" w:type="dxa"/><w:jc w:val="center"/>'
           '<w:tblLayout w:type="fixed"/><w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" '
           'w:firstColumn="1" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr>'
           '<w:tblGrid>%s</w:tblGrid>%s%s</w:tbl>' % (nsdecls("w"), sum(widths), grid, head, body))
    tbl = parse_xml(xml)
    anchor_el.addnext(tbl)
    spacer = parse_xml("<w:p %s/>" % nsdecls("w"))
    tbl.addnext(spacer)
    return spacer


# ---- Front matter -------------------------------------------------------
status = find("Status: Draft")
replace_in_runs(status, "1.9", "2.0")
baseline = find("Design baseline:")
changes = par_after(
    baseline._p,
    "Section 20 records the lab evidence from 28 October 2026 and the Platform gaps the Nokia EDA team "
    "needs to close before V1 can be built. Native Service Tenancy is confirmed as the right approach, and "
    "it is blocked only on those gaps. Appendix A (Nutanix) is out of V1 scope. BD-1, BD-2 and BD-4 and "
    "validation items in Sections 15 and 16 now point to the relevant gaps.",
    bold_lead="Changes in v2.0. ")

for s in d.sections:
    for p in s.footer.paragraphs:
        replace_in_runs(p, "v1.9", "v2.0")

# ---- Contents table ----------------------------------------------------
toc = d.tables[0]
appendix_row = None
for row in toc.rows:
    if row.cells[0].text.startswith("Appendix A"):
        appendix_row = row
new_row = copy.deepcopy(appendix_row._tr)
appendix_row._tr.addprevious(new_row)
r = Table(toc._tbl, d._body).rows
for row in r:
    if row._tr is new_row:
        row.cells[0].paragraphs[0].runs[0].text = "20. Platform Gaps and Evidence"
        for extra in row.cells[0].paragraphs[0].runs[1:]:
            extra.text = ""
        row.cells[1].paragraphs[0].runs[0].text = "10"
        for extra in row.cells[1].paragraphs[0].runs[1:]:
            extra.text = ""
for run in appendix_row.cells[0].paragraphs[0].runs[-1:]:
    run.text = run.text + " (out of V1 scope)"
for i, run in enumerate(appendix_row.cells[1].paragraphs[0].runs):
    run.text = "13" if i == 0 else ""

# ---- Decision register -------------------------------------------------
decisions = d.tables[2]
notes = {
    "BD-1": " v2.0: confirmed as the target design. EDA 26.8.1 cannot express it yet: needs Platform gaps G1 and G2 (Section 20).",
    "BD-2": " v2.0: server-side enforcement should be native to EDA (gap G4), not intercepted by Service Tenancy.",
    "BD-4": " v2.0: tenant pools on shared nodes need fabric-wide uniqueness and conflict checks across namespaces (gap G3).",
}
for row in decisions.rows:
    key = row.cells[0].text.strip()
    if key in notes:
        p = row.cells[1].paragraphs[-1]
        run = p.add_run(notes[key])
        rpr = p.runs[0]._r.rPr
        if rpr is not None:
            run._r.insert(0, copy.deepcopy(rpr))
        run.italic = True

# ---- Sections 15 and 16 annotations ------------------------------------
annotate = {
    "Cross-scope Interface resolution:": " v2.0 result: not supported natively in EDA 26.8.1 (evidence E3, E4, E5). Needs G1 and G2.",
    "Enforcement integration:": " v2.0 result: no supported admission point for native service resources. Needs G4.",
    "Tenant-safe application surface:": " v2.0: not yet tested; see G6 and G7.",
    "Stable cross-scope Interface identity/reference format": " v2.0: requested from Nokia as G1.",
}
for prefix, note in annotate.items():
    p = find(prefix)
    run = p.add_run(note)
    run.italic = True

# ---- Appendix A out of scope -------------------------------------------
appx = find("Appendix A. EDA Connect and Nutanix Integration")
replace_in_runs(appx, "Nutanix Integration", "Nutanix Integration (out of V1 scope)")
note = par_after(
    appx._p,
    "Out of V1 scope as of v2.0. It is kept for reference only. The same cross-namespace limit applies to "
    "Connect: a plugin in a tenant namespace cannot see Platform Interfaces until G1 and G4 are delivered.")
note.runs[0].italic = True

# ---- Section 20 ---------------------------------------------------------
anchor = appx._p.getprevious()
while anchor is not None and Paragraph(anchor, d._body).text.strip() == "":
    anchor = anchor.getprevious()
cur = par_after(anchor, "", "Normal")
cur = par_after(cur._p, "20. Platform Gaps and Evidence", "Heading 1")


def H2(text):
    global cur
    cur = par_after(cur._p, text, "Heading 2")


def P(text, lead=None):
    global cur
    cur = par_after(cur._p, text, "Normal", bold_lead=lead)


def B(text, lead=None):
    global cur
    cur = par_after(cur._p, text, "List Bullet", bold_lead=lead)


def T(headers, rows, widths):
    global cur
    spacer = table_after(cur._p, headers, rows, widths)
    cur = Paragraph(spacer, d._body)


H2("20.1 Conclusion")
P("Service Tenancy as specified in this document is the right approach. Tenants own native VNET service "
  "intent in their namespace, the Platform owns Interfaces, and only the Interface dependency is mediated. "
  "It follows a pattern EDA already ships: RouterInterconnect and BridgeDomainInterconnect reference a "
  "Router or BridgeDomain in another namespace.")
P("V1 cannot be built on EDA 26.8.1. Native service resources resolve their Interface, BridgeDomain and "
  "Router references only within their own namespace. None of the native resources that attach a service to "
  "an access port can point to another namespace. The interconnects are the only native cross-namespace "
  "path, and they stitch WAN services on the DCGWs; they do not attach access ports.")
P("One workaround was considered and rejected: an App that copies each tenant VNET into the Platform "
  "namespace. The real service would then live in the Platform namespace and the tenant's copy would be a "
  "facade, which breaks BD-1, BD-3 and the core invariants in Section 19, and would confuse even a demo. "
  "Work stops at gap identification until Nokia closes gaps G1 to G4.")

H2("20.2 Test environment and method")
B("EDA 26.8.1 lab instance (Talos #2), Services App as shipped with that release.", "Platform: ")
B("clab-srl-leaf-spine-dcgw (shared fabric, TopoNodes, Interfaces, DCGWs) played the Platform namespace. "
  "clab-pan-d3l played the tenant namespace.", "Namespaces: ")
B("Native resources were submitted through the EDA transaction API, mostly as dry runs, so no device "
  "configuration changed. Committed tests only created test resources and were deleted afterwards.", "Method: ")
B("A throwaway App, xnstest.eda.labs v0.1.0, tested whether an App intent can read and write resources in "
  "another namespace. It was installed, tested, uninstalled and removed from the private catalog. Source is "
  "kept in the project repository (xnstest/ and scripts/xns-*.sh).", "Test App: ")

H2("20.3 Evidence")
T(["ID", "Test", "Result", "Txn"], [
    ["E1", "RouterInterconnect in the Platform namespace, routerRef {name: pan-inside-vrf, namespace: clab-pan-d3l}",
     "Succeeded. Config generated for dcgw-1 and dcgw-2.", "131484 (dry run)"],
    ["E2", "Same RouterInterconnect without routerRef.namespace (control)",
     "Failed: missing dependency of type Router. Confirms E1 resolved across namespaces.", "131485 (dry run)"],
    ["E3", "BridgeInterface in the Platform namespace referencing BridgeDomain pan-inside (tenant namespace only)",
     "Failed: missing dependency of type BridgeDomain.", "131486 (dry run)"],
    ["E4", "RoutedInterface in the tenant namespace referencing Platform Interface srl-leaf-1-ethernet-1-6",
     "Failed: missing dependency of type InterfaceState.", "131487 (dry run)"],
    ["E5", "BridgeInterface with spec.bridgeDomainRef {name, namespace}",
     "Rejected by validation: CrValidationErrorUnsupportedSpecField (spec.bridgeDomainRef).", "none (HTTP 400)"],
    ["E6", "App intent in the tenant namespace reads BridgeDomain bd-3 in the Platform namespace (eda.get_cr with ns)",
     "Found. Reading pan-inside the same way returned none, so reads are scoped to the requested namespace.", "131529, 131530"],
    ["E7", "App intent in the tenant namespace creates a resource in the Platform namespace (eda.update_cr with ns)",
     "Created in clab-srl-leaf-spine-dcgw. EDA did not restrict the cross-namespace write.", "131529"],
    ["E8", "App intent in the tenant namespace creates a native BridgeInterface (bd-3, srl-leaf-1-ethernet-1-6, untagged) in the Platform namespace",
     "Succeeded. Config generated for srl-leaf-1, identical to creating the same resource directly (control).", "131535, 131536 (dry run)"],
    ["E9", "Delete the App's probe resources",
     "Their outputs were removed in both namespaces, including the Platform namespace.", "131538"],
], [600, 4166, 3800, 1600])
P("Additional observation: the first E8 attempt used VLAN 3999 on an untagged parent Interface and failed "
  "device validation (vlan-id only configurable if vlan-tagging enabled). The direct-create control failed "
  "identically, so this was lab configuration, not the cross-namespace path (transactions 131531, 131532).")

H2("20.4 What the evidence establishes")
B("EDA can already configure a tenant namespace's service on Platform-namespace nodes. RouterInterconnect "
  "does it for DCGWs (E1, E2).")
B("Native attachment resources cannot reference across namespaces in either direction, and there is no field "
  "to do so (E3, E4, E5). This blocks BD-1.")
B("App intents can read and write across namespaces, and outputs follow the owning resource's lifecycle (E6 to "
  "E9). That is enough for Service Tenancy functions such as loopback fulfilment, but it only lets an App "
  "create copies of services in the Platform namespace, which is the rejected workaround.")
B("EDA does not restrict which namespaces an App may write to (E7). Service Tenancy cannot rely on the "
  "platform to stop a misbehaving App.")

H2("20.5 Platform gaps for the Nokia EDA team")
T(["Gap", "Requirement", "Evidence", "Priority"], [
    ["G1", "Cross-namespace attachment reference: interfaceRef {name, namespace} on BridgeInterface and RoutedInterface, and a namespace qualifier on VLAN interfaceSelectors. Model on routerRef and bridgeDomainRef.",
     "E3, E4, E5", "Blocker"],
    ["G2", "Configure a tenant-namespace BridgeDomain, Router and IRB on leaves whose TopoNodes live in the Platform namespace. Extend the interconnect mechanism to access attachments.",
     "E1, E2, E3", "Blocker"],
    ["G3", "Fabric-wide uniqueness across namespaces for VNI, EVI, tunnel index, route targets, VLAN and subinterface index on a shared parent, and untagged exclusivity. Fabric-wide checks or per-tenant number ranges, with clear conflict errors.",
     "Design analysis; validation is per namespace today", "Blocker"],
    ["G4", "Native permission to reference (in the style of the Kubernetes Gateway API ReferenceGrant): a Platform-owned resource saying which namespaces may reference which Interfaces, by name or label, with allowed encapsulation. Enforced server-side for UI, API and automation.",
     "Required by BD-2 and Section 13; no admission point exists today", "Blocker"],
    ["G5", "Tenant-scoped autocomplete: Interface pickers in the VNET form list only Interfaces granted to the tenant namespace, without read access to the Platform namespace.",
     "Design analysis", "Required"],
    ["G6", "Tenant view of service health: VNET status, deviations and alarms derived from Platform-namespace nodes, visible to the owning tenant only.",
     "Design analysis", "Required"],
    ["G7", "Transaction and revert scoping: tenants see and revert only their own namespace's transactions.",
     "Not yet tested", "Required"],
    ["G8", "Guardrails on cross-namespace writes by App intents: document the intended behaviour and allow restricting the namespaces an App may write to.",
     "E7", "Required"],
], [600, 6066, 2200, 1300])

H2("20.6 Requested direction")
P("Ask Nokia for G1 to G4 together, in the tenant-to-Platform direction: the tenant VirtualNetwork references "
  "granted Platform Interfaces, and EDA enforces the grant natively. This keeps BD-1 as written and gives "
  "tenants the native VNET form with no extra resource.")
P("Fallback if Nokia prefers to extend the interconnect pattern: add an optional namespace to the bridgeDomain "
  "and router references on BridgeInterface and RoutedInterface, so a Platform-side attachment can point at "
  "the tenant's service. This would need BD-1 reworded, and tenants could no longer pick Interfaces inside "
  "their own VNET.")

H2("20.7 Service Tenancy scope once the gaps are closed")
B("Tenant onboarding: namespace, role and Interface grants (G4 resources).")
B("Dynamic loopback fulfilment with one common loN across nodes (Section 7). Possible today with App intents (E7).")
B("Quotas and release checks, including the dependency index for consumed Interfaces.")
B("If G4 is not delivered natively, Service Tenancy would have to provide entitlement enforcement itself, "
  "which needs an admission point EDA does not currently offer.")

H2("20.8 Optional prototype route")
P("The Services App source is available in the EDA in-cluster Gogs repository (eda/apps, branch "
  "app/services.eda.nokia.com). In July 2026 a fix to routerinterconnect/srl.py was built from that source and "
  "deployed on the same lab as services v6.0.2-dci-fix1, then rolled back. A modified Services App could "
  "therefore prototype G1 and G2 for one service variant, for example a BridgeInterface with "
  "interfaceRef.namespace, as a reference implementation for the Nokia team. It would be a lab prototype "
  "only, not a supported path, and is subject to a separate decision.")

H2("20.9 Next steps")
B("Review Sections 20.5 and 20.6 with the Nokia EDA services team and agree ownership of G1 to G8.")
B("Decide whether to build the Section 20.8 prototype to support that discussion.")
B("Test G7 (transaction visibility under namespace-scoped roles) on the current release.")
B("Revisit BD-1 wording once Nokia confirms the direction.")

# ---- Metadata and save -------------------------------------------------
cp = d.core_properties
cp.revision = (cp.revision or 0) + 1
cp.modified = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
d.save(OUT)
import os
os.makedirs(os.path.dirname(COPY), exist_ok=True)
shutil.copyfile(OUT, COPY)
print("saved", OUT)
