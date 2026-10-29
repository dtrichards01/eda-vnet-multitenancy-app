#!/bin/bash
# Anonymous ghcr pull check for the firewall and xnstest app images.
set -u
check() {
  local pkg=$1 tag=$2 tok code
  tok=$(curl -s "https://ghcr.io/token?scope=repository:dtrichards01/private-eda-registry/$pkg:pull" \
    | python3 -c 'import json,sys; print(json.load(sys.stdin).get("token",""))')
  code=$(curl -s -o /dev/null -w '%{http_code}' -H "Authorization: Bearer $tok" \
    -H 'Accept: application/vnd.oci.image.manifest.v1+json' \
    "https://ghcr.io/v2/dtrichards01/private-eda-registry/$pkg/manifests/$tag")
  echo "$pkg:$tag anonymous pull HTTP $code"
}
check firewall v1.3.10
check xnstest v0.1.0
