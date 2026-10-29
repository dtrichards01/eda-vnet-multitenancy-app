#!/bin/bash
# Usage: xns-install.sh v0.1.0 | xns-install.sh uninstall
# Install an already published xnstest version on Talos #2, or uninstall it.
set -eu
ARG=$1
SSH=/tmp/k0r4_key_xns
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "ARG=$ARG bash -s" << 'REMOTE'
set -eu
K="kubectl --context admin@eda-compute-cluster"
OP=install
VERSION=$ARG
if [ "$ARG" = uninstall ]; then
  OP=delete
  VERSION=$($K -n eda-system get manifest xnstest.eda.labs -o jsonpath='{.spec.image}' | sed 's/.*://')
fi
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
  operation: $OP
YAML
result=pending
for i in $(seq 1 24); do
  result=$($K -n eda-system get appinstaller install-xnstest-eda-labs -o jsonpath='{.status.result}' 2>/dev/null || true)
  echo "result=${result:-pending}"
  if [ "$result" = "Completed" ] || [ "$result" = "Failed" ]; then break; fi
  sleep 10
done
$K -n eda-system get appinstaller install-xnstest-eda-labs -o jsonpath='{.status}' 2>/dev/null; echo
if [ "$OP" = delete ]; then
  $K -n eda-system delete appinstaller install-xnstest-eda-labs --ignore-not-found --wait=true
  $K get crd crossnsprobes.xnstest.eda.labs crossnsresults.xnstest.eda.labs -o name 2>&1 || true
else
  $K get crd crossnsprobes.xnstest.eda.labs crossnsresults.xnstest.eda.labs -o name
fi
REMOTE
