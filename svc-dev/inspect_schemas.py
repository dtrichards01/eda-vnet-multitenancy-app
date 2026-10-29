"""Show where the BridgeInterface spec.interface field lives in CRDs, OAS files and Python models."""
import json
import os
import re

import yaml

ROOT = os.path.join(os.path.dirname(__file__), "upstream-v7.0.1", "services")


def find_interface_props(node, path=""):
    if isinstance(node, dict):
        props = node.get("properties")
        if isinstance(props, dict) and "interface" in props and "bridgeDomain" in props:
            yield path
        for k, v in node.items():
            yield from find_interface_props(v, path + "/" + str(k))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from find_interface_props(v, path + "/" + str(i))


for crd in ("bridgeinterfaces", "virtualnetworks", "bridgedomaindeployments"):
    with open(os.path.join(ROOT, "crds", "services.eda.nokia.com_%s.yaml" % crd)) as f:
        docs = [d for d in yaml.safe_load_all(f) if d]
    for d in docs:
        print("CRD", crd, "versions", [(v["name"], v.get("served"), v.get("storage")) for v in d["spec"]["versions"]])
        for p in find_interface_props(d):
            print("   ", p)
    with open(os.path.join(ROOT, "openapiv3", "eda_oas_services.eda.nokia.com_%s.json" % crd)) as f:
        oas = json.load(f)
    print("OAS", crd, list(oas.keys()))
    for p in find_interface_props(oas):
        print("   ", p)

for py in ("bridgeinterface.py", "virtualnetwork.py", "bridgedomaindeployment.py"):
    src = open(os.path.join(ROOT, "api", "v2", "pysrc", py)).read()
    print("PY", py, re.findall(r"^class (\w+)", src, re.M)[:12])
    print("   imports:", re.findall(r"^from .* import .*", src, re.M)[:6])
