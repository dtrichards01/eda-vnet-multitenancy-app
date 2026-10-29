#!/bin/bash
# Build, sign, push and publish the Service Tenancy app to the private registry and catalog,
# then install it on Talos #2 from private-catalog-eda.
# Usage: tnt-publish.sh v0.1.0 [install-only]
set -eu
VERSION=$1
ROOT=/mnt/c/Users/darrenri/Projects/EDA-vnet-multitenancy-app
EDABUILDER=/home/clab/tools/edabuilder-v26.8.1-linux-amd64
KEY=/home/clab/.config/edabuilder/keys/default.key
PASS=/home/clab/.config/edabuilder/keys/default.password
find "$ROOT/tenancy" "$ROOT/scripts" -type f \( -name '*.py' -o -name '*.yaml' -o -name '*.json' -o -name '*.md' -o -name '*.sh' -o -name PROJECT \) -exec sed -i 's/\r$//' {} +
grep -q "private-eda-registry/tenancy:$VERSION\$" "$ROOT/tenancy/manifest.yaml" || { echo "manifest image is not private tenancy:$VERSION"; exit 1; }
if [ "${2:-}" != install-only ]; then
  mkdir -p "$ROOT/.sign"
  cd "$ROOT"
  export SIGNING_KEY_PASSWORD
  SIGNING_KEY_PASSWORD=$(cat "$PASS")
  echo "== build-push"
  "$EDABUILDER" build-push --sign --sign-key "$KEY" --app "manifest=tenancy/manifest.yaml,context=."
  echo "== publish"
  rm -rf /tmp/tnt-catalog-pub
  "$EDABUILDER" publish app \
    https://github.com/dtrichards01/private-catalog-eda.git \
    --app "manifest=tenancy/manifest.yaml,context=." \
    --sign-data-dir "$ROOT/.sign" \
    ${FORCE:+--force} \
    -l /tmp/tnt-catalog-pub
  unset SIGNING_KEY_PASSWORD
  echo PUBLISH_OK
fi
SSH=/tmp/k0r4_key_tnt
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "VERSION=$VERSION bash -s" << 'REMOTE'
set -eu
K="kubectl --context admin@eda-compute-cluster"
APP=tenancy.dtrichards01.github.io
$K -n eda-system annotate catalog private-catalog-eda eda.nokia.com/refresh=tnt-$(date +%s) --overwrite
seen=0
for i in $(seq 1 18); do
  if $K -n eda-system logs deploy/eda-appstore -c eda-appstore --since=5m | grep -q "$APP@$VERSION"; then
    seen=1; echo "catalog lists $VERSION"; break
  fi
  echo "waiting for catalog refresh"; sleep 10
done
[ "$seen" = 1 ] || echo "catalog refresh not seen in logs; trying install anyway"
$K -n eda-system delete appinstaller install-tenancy --ignore-not-found --wait=true
cat << YAML | $K apply -f -
apiVersion: appstore.eda.nokia.com/v1
kind: AppInstaller
metadata:
  name: install-tenancy
  namespace: eda-system
spec:
  apps:
    - appId: $APP
      catalog: private-catalog-eda
      version:
        type: semver
        value: $VERSION
  dryRun: false
  operation: install
YAML
result=pending
for i in $(seq 1 36); do
  result=$($K -n eda-system get appinstaller install-tenancy -o jsonpath='{.status.result}' 2>/dev/null || true)
  echo "result=${result:-pending}"
  if [ "$result" = "Completed" ] || [ "$result" = "Failed" ]; then break; fi
  sleep 10
done
$K -n eda-system get appinstaller install-tenancy -o jsonpath='{.status}' | head -c 1500; echo
$K get crd tenants.$APP -o name
REMOTE
