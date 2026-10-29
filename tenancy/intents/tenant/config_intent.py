#!/usr/bin/env python3
"""Onboard a tenant namespace onto the Platform namespace that holds this Tenant.

Validates the interface grants and number ranges, and checks that the tenant's range pools
(tenancy-evi-pool, tenancy-vni-pool, tenancy-tunnel-index-pool), if present, stay inside the ranges.
EDA 26.8.1 denies app intents writes to IndexAllocationPool, so the Platform creates those pools.
Publishes one read-only GrantedInterface per granted Interface into the tenant namespace, so tenants
can see what they may attach to without read access to the Platform namespace.
Writes a TenantState with the resolved Interfaces; the state intent copies it to the Tenant status.
The dev Services build (v7.0.1-xns2) reads Tenants to enforce grants and ranges.

The intent runner provides eda_common and eda_config and no Python standard library.
"""

import eda_common as eda
import eda_config as ecfg

TENANT = eda.Schema(group="tenancy.dtrichards01.github.io", version="v1alpha1", kind="Tenant")
POOL = eda.Schema(group="core.eda.nokia.com", version="v1", kind="IndexAllocationPool")
INTERFACE = eda.Schema(group="interfaces.eda.nokia.com", version="v1", kind="Interface")
GRANTED = eda.Schema(group="tenancy.dtrichards01.github.io", version="v1alpha1", kind="GrantedInterface")
TENANT_STATE = eda.Schema(group="tenancy.dtrichards01.github.io", version="v1alpha1", kind="TenantState")

RANGES = {
    "evi": {"pool": "tenancy-evi-pool", "platform": "evi-pool", "max": 65535},
    "vni": {"pool": "tenancy-vni-pool", "platform": "vni-pool", "max": 16777215},
    "tunnelIndex": {"pool": "tenancy-tunnel-index-pool", "platform": "tunnel-index-pool", "max": None},
}


def fail(msg):
    raise ecfg.ConfigError(msg=msg)


def overlaps(a_start, a_size, b_start, b_size):
    return a_start < b_start + b_size and b_start < a_start + a_size


def parse_vlans(text):
    segments = []
    for part in text.split(","):
        part = part.strip()
        lo, _, hi = part.partition("-")
        hi = hi or lo
        if not (lo.isdigit() and hi.isdigit()) or not (1 <= int(lo) <= int(hi) <= 4094):
            fail("invalid vlans segment %r; use for example 100-199,300" % part)
        segments.append((int(lo), int(hi)))
    return segments


def check_grants(name, platform_ns, grants):
    for g in grants:
        has_if = bool(g.get("interface"))
        has_sel = len(g.get("interfaceSelector") or []) > 0
        if has_if == has_sel:
            fail("Tenant %s: each interfaces entry needs exactly one of interface or interfaceSelector" % name)
        if not g.get("untagged") and not g.get("vlans"):
            fail("Tenant %s: interfaces entry %s grants nothing; set untagged or vlans"
                 % (name, g.get("interface") or g.get("interfaceSelector")))
        if g.get("vlans"):
            parse_vlans(g["vlans"])
        if has_if and not eda.get_cr(schema=INTERFACE, name=g["interface"], ns=platform_ns):
            fail("Tenant %s: Interface %s not found in %s" % (name, g["interface"], platform_ns))


def grants_conflict(a, b):
    if not a.get("interface") or a.get("interface") != b.get("interface"):
        return False
    if a.get("untagged") and b.get("untagged"):
        return True
    for lo1, hi1 in parse_vlans(a["vlans"]) if a.get("vlans") else []:
        for lo2, hi2 in parse_vlans(b["vlans"]) if b.get("vlans") else []:
            if lo1 <= hi2 and lo2 <= hi1:
                return True
    return False


def check_ranges(name, platform_ns, ranges):
    for key, info in RANGES.items():
        r = ranges[key]
        if info["max"] is not None and r["start"] + r["size"] - 1 > info["max"]:
            fail("Tenant %s: %s range ends above %d" % (name, key, info["max"]))
        pool = eda.get_cr(schema=POOL, name=info["platform"], ns=platform_ns)
        for seg in ((pool or {}).get("spec") or {}).get("segments") or []:
            if overlaps(r["start"], r["size"], seg["start"], seg["size"]):
                fail("Tenant %s: %s range %d+%d overlaps Platform pool %s (%d+%d)"
                     % (name, key, r["start"], r["size"], info["platform"], seg["start"], seg["size"]))


def check_other_tenants(name, platform_ns, spec):
    for other in ecfg.list_crs(schema=TENANT, filter=[], label_filter=[], ns=platform_ns) or []:
        oname = other["metadata"]["name"]
        if oname == name:
            continue
        ospec = other.get("spec") or {}
        if ospec.get("tenantNamespace") == spec["tenantNamespace"]:
            fail("Tenant %s: namespace %s is already onboarded by Tenant %s" % (name, spec["tenantNamespace"], oname))
        for key in RANGES:
            a, b = spec["ranges"][key], (ospec.get("ranges") or {}).get(key)
            if b and overlaps(a["start"], a["size"], b["start"], b["size"]):
                fail("Tenant %s: %s range overlaps Tenant %s" % (name, key, oname))
        for g in spec.get("interfaces") or []:
            for og in ospec.get("interfaces") or []:
                if grants_conflict(g, og):
                    fail("Tenant %s: grant on %s overlaps Tenant %s (untagged or VLANs)" % (name, g["interface"], oname))


def selector_matches(selector, labels):
    for expr in selector:
        key, _, value = expr.partition("=")
        if labels.get(key.strip()) != value.strip():
            return False
    return True


def resolve_grants(platform_ns, grants):
    """Map each granted Interface name to (Interface CR, untagged, [vlans])."""
    resolved = {}
    selected = [g for g in grants if not g.get("interface")]
    candidates = ecfg.list_crs(schema=INTERFACE, filter=[], label_filter=[], ns=platform_ns) if selected else []
    for g in grants:
        if g.get("interface"):
            matches = [eda.get_cr(schema=INTERFACE, name=g["interface"], ns=platform_ns)]
        else:
            matches = [c for c in candidates
                       if selector_matches(g["interfaceSelector"], (c.get("metadata") or {}).get("labels") or {})]
        for if_cr in matches:
            entry = resolved.setdefault(if_cr["metadata"]["name"], [if_cr, False, []])
            entry[1] = entry[1] or bool(g.get("untagged"))
            if g.get("vlans"):
                entry[2].append(g["vlans"])
    return resolved


def publish_grants(name, platform_ns, tenant_ns, grants):
    """Write one GrantedInterface per resolved Interface; return the resolved entries, sorted by name."""
    entries = []
    for if_name, (if_cr, untagged, vlans) in sorted(resolve_grants(platform_ns, grants).items()):
        ifspec = if_cr.get("spec") or {}
        members = ifspec.get("members") or [{}]
        spec = {
            "interface": if_name,
            "interfaceNamespace": platform_ns,
            "node": ",".join(sorted({m.get("node", "") for m in members})),
            "port": ",".join(m.get("interface", "") for m in members),
            "untagged": untagged,
            "tenant": name,
        }
        if ifspec.get("description"):
            spec["description"] = ifspec["description"]
        if vlans:
            spec["vlans"] = ",".join(vlans)
        eda.update_cr(schema=GRANTED, name=if_name, ns=tenant_ns, spec=spec)
        entries.append({k: spec[k] for k in ("interface", "node", "port", "untagged", "vlans") if k in spec})
    return entries


def process_cr(cr):
    if not cr:
        return
    name = cr["metadata"]["name"]
    platform_ns = cr["metadata"]["namespace"]
    spec = cr.get("spec") or {}
    tenant_ns = spec.get("tenantNamespace")
    if not tenant_ns or tenant_ns == platform_ns:
        fail("Tenant %s: tenantNamespace must be set and differ from %s" % (name, platform_ns))
    check_grants(name, platform_ns, spec.get("interfaces") or [])
    check_ranges(name, platform_ns, spec["ranges"])
    check_other_tenants(name, platform_ns, spec)
    for key, info in RANGES.items():
        r = spec["ranges"][key]
        pool = eda.get_cr(schema=POOL, name=info["pool"], ns=tenant_ns)
        for seg in ((pool or {}).get("spec") or {}).get("segments") or []:
            if seg["start"] < r["start"] or seg["start"] + seg["size"] > r["start"] + r["size"]:
                fail("Tenant %s: pool %s in %s (%d+%d) is outside the %s range %d+%d"
                     % (name, info["pool"], tenant_ns, seg["start"], seg["size"], key, r["start"], r["size"]))
    entries = publish_grants(name, platform_ns, tenant_ns, spec.get("interfaces") or [])
    eda.update_cr(schema=TENANT_STATE, name=name, spec={"tenantNamespace": tenant_ns, "interfaces": entries})
