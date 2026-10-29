#!/bin/bash
# Install the dev Services fork from the private catalog on Talos #2, or revert to built-in v7.0.1.
# Usage: [VERSION=v7.0.1-xns2] svc-private-install.sh dev | svc-private-install.sh revert
set -eu
ARG=$1
DEV_VERSION=${VERSION:-v7.0.1-xns2}
SSH=/tmp/k0r4_key_svc
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "ARG=$ARG DEV_VERSION=$DEV_VERSION bash -s" << 'REMOTE'
set -eu
K="kubectl --context admin@eda-compute-cluster"
if [ "$ARG" = revert ]; then
  CAT=eda-catalog-builtin-apps; VERSION=v7.0.1
else
  CAT=private-catalog-eda; VERSION=$DEV_VERSION
  $K -n eda-system annotate catalog private-catalog-eda eda.nokia.com/refresh=svc-$(date +%s) --overwrite
  seen=0
  for i in $(seq 1 18); do
    if $K -n eda-system logs deploy/eda-appstore -c eda-appstore --since=5m | grep -q "services.eda.nokia.com@$VERSION"; then
      seen=1; echo "private catalog lists $VERSION"; break
    fi
    echo "waiting for catalog refresh"; sleep 10
  done
  [ "$seen" = 1 ] || echo "catalog refresh not seen in logs; trying install anyway"
fi
$K -n eda-system delete appinstaller install-services-xns --ignore-not-found --wait=true
cat << YAML | $K apply -f -
apiVersion: appstore.eda.nokia.com/v1
kind: AppInstaller
metadata:
  name: install-services-xns
  namespace: eda-system
spec:
  apps:
    - appId: services.eda.nokia.com
      catalog: $CAT
      version:
        type: semver
        value: $VERSION
  dryRun: false
  operation: install
YAML
result=pending
for i in $(seq 1 36); do
  result=$($K -n eda-system get appinstaller install-services-xns -o jsonpath='{.status.result}' 2>/dev/null || true)
  echo "result=${result:-pending}"
  if [ "$result" = "Completed" ] || [ "$result" = "Failed" ]; then break; fi
  sleep 10
done
$K -n eda-system get appinstaller install-services-xns -o jsonpath='{.status}' | head -c 1500; echo
$K -n eda-system get manifest services.eda.nokia.com -o yaml | grep -E 'version-value|catalog:|^  image:'
REMOTE
