#!/bin/bash
# Usage: xns-publish.sh v0.1.0
# Build, sign, push and publish the xnstest app, then install it on Talos #2.
set -eu
VERSION=$1
ROOT=/mnt/c/Users/darrenri/Projects/EDA-vnet-multitenancy-app
EDABUILDER=/home/clab/tools/edabuilder-v26.8.1-linux-amd64
KEY=/home/clab/.config/edabuilder/keys/default.key
PASS=/home/clab/.config/edabuilder/keys/default.password
find "$ROOT/xnstest" "$ROOT/scripts" -type f \( -name '*.py' -o -name '*.yaml' -o -name '*.json' -o -name '*.md' -o -name '*.sh' -o -name PROJECT \) -exec sed -i 's/\r$//' {} +
grep -q "xnstest:$VERSION\$" "$ROOT/xnstest/manifest.yaml" || { echo "manifest image is not $VERSION"; exit 1; }
mkdir -p "$ROOT/.sign"
cd "$ROOT"
export SIGNING_KEY_PASSWORD
SIGNING_KEY_PASSWORD=$(cat "$PASS")
echo "== build-push"
"$EDABUILDER" build-push --sign --sign-key "$KEY" --app "manifest=xnstest/manifest.yaml,context=."
echo "== publish"
rm -rf /tmp/xns-catalog-pub
"$EDABUILDER" publish app \
  https://github.com/dtrichards01/private-catalog-eda.git \
  --app "manifest=xnstest/manifest.yaml,context=." \
  --sign-data-dir "$ROOT/.sign" \
  -l /tmp/xns-catalog-pub
unset SIGNING_KEY_PASSWORD
echo PUBLISH_OK
SSH=/tmp/k0r4_key_xns
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "VERSION=$VERSION bash -s" << 'REMOTE'
set -eu
K="kubectl --context admin@eda-compute-cluster"
$K -n eda-system annotate catalog private-catalog-eda eda.nokia.com/refresh=xns-$VERSION --overwrite
seen=0
for i in $(seq 1 18); do
  if $K -n eda-system logs deploy/eda-appstore -c eda-appstore --since=4m | grep -q "xnstest.eda.labs@$VERSION"; then
    seen=1; echo "catalog lists $VERSION"; break
  fi
  echo "waiting for catalog refresh"; sleep 10
done
[ "$seen" = 1 ] || { echo "catalog did not list $VERSION"; exit 1; }
$K -n eda-system delete appinstaller install-xnstest-eda-labs --ignore-not-found --wait=true
cat << YAML | $K apply -f -
apiVersion: appstore.eda.nokia.com/v1
kind: AppInstaller
metadata:
  name: install-xnstest-eda-labs
  namespace: eda-system
spec:
  apps:
    - appId: xnstest.eda.labs
      catalog: private-catalog-eda
      version:
        type: semver
        value: $VERSION
  dryRun: false
  operation: install
YAML
result=pending
for i in $(seq 1 24); do
  result=$($K -n eda-system get appinstaller install-xnstest-eda-labs -o jsonpath='{.status.result}' 2>/dev/null || true)
  echo "result=${result:-pending}"
  if [ "$result" = "Completed" ] || [ "$result" = "Failed" ]; then break; fi
  sleep 10
done
if [ "$result" != "Completed" ] && ! $K get crd crossnsprobes.xnstest.eda.labs >/dev/null 2>&1; then
  $K -n eda-system get appinstaller install-xnstest-eda-labs -o jsonpath='{.status}'; echo
  exit 1
fi
$K get crd crossnsprobes.xnstest.eda.labs crossnsresults.xnstest.eda.labs -o name
REMOTE
