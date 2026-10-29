#!/usr/bin/env python3
"""Read and write resources in spec.targetNamespace from a probe in another namespace.

The intent runner provides eda_common and no Python standard library.
"""

import eda_common as eda

RESULT = ("xnstest.eda.labs", "v1alpha1", "CrossNsResult")


def _schema(group, version, kind):
    return eda.Schema(group=group, version=version, kind=kind)


def _read(read, target):
    try:
        found = eda.get_cr(
            schema=_schema(read["group"], read["version"], read["kind"]),
            name=read["name"],
            ns=target,
        )
    except Exception as exc:
        return "read %s/%s in %s raised %s" % (read["kind"], read["name"], target, exc)
    if not found:
        return "read %s/%s in %s: none" % (read["kind"], read["name"], target)
    return "read %s/%s in %s: found" % (read["kind"], read["name"], target)


def process_cr(cr):
    if not cr:
        return
    meta = cr.get("metadata") or {}
    spec = cr.get("spec") or {}
    name = meta.get("name")
    home = meta.get("namespace")
    target = spec.get("targetNamespace") or home
    message = "home"
    if spec.get("read"):
        message = _read(spec["read"], target)
    eda.update_cr(
        schema=_schema(*RESULT),
        name=name + "-home",
        ns=home,
        spec={"source": home, "message": message},
    )
    if spec.get("emitResult"):
        eda.update_cr(
            schema=_schema(*RESULT),
            name=name + "-remote",
            ns=target,
            spec={"source": home, "message": "emitted from " + home},
        )
    bi = spec.get("bridgeInterface")
    if bi:
        eda.update_cr(
            schema=_schema("services.eda.nokia.com", "v2", "BridgeInterface"),
            name=name + "-bi",
            ns=target,
            spec={
                "bridgeDomain": bi["bridgeDomain"],
                "interface": bi["interface"],
                "vlanID": str(bi["vlanID"]),
            },
        )
