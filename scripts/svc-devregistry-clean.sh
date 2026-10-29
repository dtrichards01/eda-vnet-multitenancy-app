#!/bin/bash
# Delete the dev Services image tags from the in-cluster edabuilder dev registry.
set -eu
SSH=/tmp/k0r4_key_svc
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "bash -s" << 'REMOTE'
set -eu
K="kubectl --context admin@eda-compute-cluster"
$K -n eda-system exec -i deploy/eda-toolbox -- sh -s << 'POD'
R=http://edabuilder-in-cluster-dev-registry:5555/v2/nokia-eda/apps/services
A="application/vnd.oci.image.index.v1+json,application/vnd.oci.image.manifest.v1+json"
for t in $(curl -s $R/tags/list | sed 's/.*"tags":\[//; s/\].*//; s/"//g; s/,/ /g'); do
  d=$(curl -sI -H "Accept: $A" $R/manifests/$t | tr -d '\r' | awk -F': ' 'tolower($1)=="docker-content-digest"{print $2}')
  code=$(curl -s -o /dev/null -w '%{http_code}' -X DELETE $R/manifests/$d)
  echo "$t $d delete=$code"
done
echo "remaining: $(curl -s $R/tags/list)"
POD
REMOTE
