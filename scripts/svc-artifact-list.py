"""List component types in the Services OCI artifact and fetch CRD/schema blobs (public ghcr)."""
import collections
import json
import os
import sys
import urllib.request

REPO = "nokia-eda/apps/services"
TAG = sys.argv[1] if len(sys.argv) > 1 else "v7.0.1"
OUT = os.path.expanduser("~/svc-dev/image/fs")
ACCEPT = ",".join([
    "application/vnd.oci.image.manifest.v1+json",
    "application/vnd.oci.image.index.v1+json"])
token = json.load(urllib.request.urlopen(
    "https://ghcr.io/token?scope=repository:%s:pull" % REPO))["token"]


def get(path, accept=ACCEPT):
    req = urllib.request.Request("https://ghcr.io/v2/%s/%s" % (REPO, path),
                                 headers={"Authorization": "Bearer " + token, "Accept": accept})
    return urllib.request.urlopen(req).read()


root = json.loads(get("manifests/" + TAG))
counts = collections.Counter(s.get("artifactType") for s in root.get("manifests", []))
for k, v in counts.items():
    print(v, k)

shown = False
for sub in root["manifests"]:
    if "crd" not in (sub.get("artifactType") or ""):
        continue
    m = json.loads(get("manifests/" + sub["digest"]))
    if not shown:
        print(json.dumps(m, indent=1)[:1500])
        shown = True
    for blob in [m.get("config", {})] + m.get("layers", []):
        title = blob.get("annotations", {}).get("org.opencontainers.image.title")
        if not title:
            continue
        dest = os.path.join(OUT, title)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "wb") as f:
            f.write(get("blobs/" + blob["digest"], accept="*/*"))
print("crds:", len(os.listdir(os.path.join(OUT, "services", "crds"))) if os.path.isdir(os.path.join(OUT, "services", "crds")) else 0)
print("oas:", len(os.listdir(os.path.join(OUT, "services", "openapiv3"))) if os.path.isdir(os.path.join(OUT, "services", "openapiv3")) else 0)
