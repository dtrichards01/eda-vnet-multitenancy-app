#!/usr/bin/env python3
"""State-read probe: can a state intent in one namespace read node state in another?

Runs only for a CrossNsResult with spec.source == "state-probe". spec.message is
"<namespace>|<relative path>", for example
clab-srl-leaf-spine-dcgw|.node{.name=="srl-leaf-1"}.srl.network-instance{.name=="tenant-a-l2"}
Findings are written to the CrossNsResult status.message.
"""

import eda_common as eda
import eda_state as estate

RESULT = eda.Schema(group="xnstest.eda.labs", version="v1alpha1", kind="CrossNsResult")


def _first(**kwargs):
    try:
        rows = estate.list_db(**kwargs)
        for row in rows:
            value = row.get("value") or {}
            return "row oper-state=%s" % value.get("oper-state")
        return "no rows"
    except Exception as exc:
        return "raised %s" % exc


def _api():
    out = []
    try:
        out.append("dir=" + ",".join(n for n in dir(estate) if not n.startswith("_")))
    except Exception as exc:
        out.append("dir raised %s" % exc)
    for attr in ("__doc__", "__text_signature__"):
        try:
            out.append("%s=%s" % (attr, getattr(estate.list_db, attr)))
        except Exception as exc:
            out.append("%s raised %s" % (attr, exc))
    try:
        code = estate.list_db.__code__
        out.append("args=" + ",".join(code.co_varnames[:code.co_argcount]))
    except Exception as exc:
        out.append("code raised %s" % exc)
    return out


def process_state_cr(cr):
    spec = cr.get("spec") or {}
    if spec.get("source") != "state-probe":
        return
    target, _, path = (spec.get("message") or "").partition("|")
    fields = ["oper-state"]
    lines = _api()
    lines.append("relative: " + _first(path=path, fields=fields))
    lines.append("absolute: " + _first(path='.namespace{.name=="%s"}%s' % (target, path), fields=fields))
    for kw in ("ns", "namespace"):
        lines.append("kw %s: " % kw + _first(path=path, fields=fields, **{kw: target}))
    eda.update_cr(schema=RESULT, name=cr["metadata"]["name"], status={"message": " || ".join(lines)})
