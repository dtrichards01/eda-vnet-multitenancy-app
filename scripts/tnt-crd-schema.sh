#!/bin/bash
# Read-only: print part of a CRD's OpenAPI schema (properties and required fields, two levels deep).
# Usage: tnt-crd-schema.sh <crd> <version> [path, e.g. spec.policers]
set -eu
CRD=${1:?crd}
VER=${2:?version}
SUB=${3:-spec}
SSH=/tmp/k0r4_key_tntcrdschema
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 \
  "kubectl --context admin@eda-compute-cluster get crd $CRD -o json" | VER="$VER" SUB="$SUB" python3 -c '
import json, os, sys
doc = json.load(sys.stdin)
s = next(v for v in doc["spec"]["versions"] if v["name"] == os.environ["VER"])["schema"]["openAPIV3Schema"]
for part in os.environ["SUB"].split("."):
    s = s["properties"][part]
    if s.get("type") == "array":
        s = s["items"]
def show(node, indent, depth):
    req = set(node.get("required") or [])
    for k, v in (node.get("properties") or {}).items():
        t = v.get("type"); enum = v.get("enum")
        print("%s%s%s: %s%s" % (indent, k, "*" if k in req else "", t, " enum=%s" % enum if enum else ""))
        if depth and t == "object": show(v, indent + "  ", depth - 1)
        if depth and t == "array" and (v.get("items") or {}).get("type") == "object": show(v["items"], indent + "  ", depth - 1)
print("required at", os.environ["SUB"], s.get("required"))
show(s, "  ", 2)
'
