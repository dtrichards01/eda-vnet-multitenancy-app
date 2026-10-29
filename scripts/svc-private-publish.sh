#!/bin/bash
# Build, sign and push the dev Services fork to the private ghcr registry, then publish it
# to the private catalog (same flow as xns-publish.sh). Does not install.
set -eu
VERSION=${VERSION:-v7.0.1-xns2}
ROOT=/mnt/c/Users/darrenri/Projects/EDA-vnet-multitenancy-app
SRC=$ROOT/svc-dev/src
EDABUILDER=/home/clab/tools/edabuilder-v26.8.1-linux-amd64
KEY=/home/clab/.config/edabuilder/keys/default.key
PASS=/home/clab/.config/edabuilder/keys/default.password
grep -q "private-eda-registry/services:$VERSION\$" "$SRC/services/manifest.yaml" || { echo "manifest image is not private $VERSION"; exit 1; }
mkdir -p "$ROOT/.sign"
cd "$SRC"
export SIGNING_KEY_PASSWORD
SIGNING_KEY_PASSWORD=$(cat "$PASS")
if [ "${1:-}" != publish-only ]; then
  echo "== build-push"
  "$EDABUILDER" build-push --sign --sign-key "$KEY" --app "manifest=services/manifest.yaml,context=." 2>&1 | grep -vE "INFO building:"
fi
echo "== publish"
rm -rf /tmp/svc-catalog-pub
"$EDABUILDER" publish app \
  https://github.com/dtrichards01/private-catalog-eda.git \
  --app "manifest=services/manifest.yaml,context=." \
  --sign-data-dir "$SRC/.sign" \
  ${FORCE:+--force} \
  -l /tmp/svc-catalog-pub
unset SIGNING_KEY_PASSWORD
echo PUBLISH_OK
