#!/bin/bash
# Fetch the shipped Services App OCI artifact (public ghcr) into ~/svc-dev/image/fs.
set -e
REPO=nokia-eda/apps/services
TAG=${1:-v7.0.1}
OUT=~/svc-dev/image
rm -rf "$OUT" && mkdir -p "$OUT/fs"
TOKEN=$(curl -s "https://ghcr.io/token?scope=repository:$REPO:pull" | python3 -c 'import sys,json;print(json.load(sys.stdin)["token"])')
export TOKEN REPO OUT
python3 - "$TAG" <<'EOF'
import io, json, os, sys, tarfile, urllib.request
repo, out, token = os.environ["REPO"], os.environ["OUT"], os.environ["TOKEN"]
fs = os.path.join(out, "fs")
ACCEPT = "application/vnd.oci.image.manifest.v1+json,application/vnd.oci.image.index.v1+json"

def get(path, accept=ACCEPT):
    req = urllib.request.Request("https://ghcr.io/v2/%s/%s" % (repo, path),
                                 headers={"Authorization": "Bearer " + token, "Accept": accept})
    return urllib.request.urlopen(req).read()

def save(title, data):
    try:
        with tarfile.open(fileobj=io.BytesIO(data)) as t:
            t.extractall(fs)
            return "tar"
    except tarfile.TarError:
        pass
    if title.endswith("/"):
        return "skip"
    dest = os.path.join(fs, title)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "wb") as f:
        f.write(data)
    return "file"

def walk(ref, stats):
    m = json.loads(get("manifests/" + ref))
    if (m.get("artifactType") or "").endswith("dependency.container.v1"):
        return
    for sub in m.get("manifests", []):
        walk(sub["digest"], stats)
    for l in m.get("layers", []):
        title = l.get("annotations", {}).get("org.opencontainers.image.title", "")
        kind = save(title, get("blobs/" + l["digest"], accept="*/*"))
        stats[kind] = stats.get(kind, 0) + 1

stats = {}
walk(sys.argv[1], stats)
print(stats)
EOF
cd "$OUT/fs"
ls
ls services services/crds | head -40
