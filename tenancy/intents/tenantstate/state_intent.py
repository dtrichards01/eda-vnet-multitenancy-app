#!/usr/bin/env python3
"""Copy the resolved grants from TenantState onto the Tenant status, so the Platform sees what selectors matched.

The intent runner provides eda_common and no Python standard library.
"""

import eda_common as eda

TENANT = eda.Schema(group="tenancy.dtrichards01.github.io", version="v1alpha1", kind="Tenant")


def describe(entry):
    access = []
    if entry.get("untagged"):
        access.append("untagged")
    if entry.get("vlans"):
        access.append("vlans " + entry["vlans"])
    return "%s (%s)" % (entry["interface"], ", ".join(access))


def process_state_cr(cr):
    if not cr:
        return
    spec = cr.get("spec") or {}
    interfaces = spec.get("interfaces") or []
    eda.update_cr(
        schema=TENANT,
        name=cr["metadata"]["name"],
        status={
            "numInterfaces": len(interfaces),
            "grantedInterfaces": "; ".join(describe(i) for i in interfaces),
            "interfaces": interfaces,
            "message": "%d interfaces granted to %s" % (len(interfaces), spec.get("tenantNamespace", "")),
        },
    )
