#!/bin/bash
# Show the dev Services AppInstaller status and the installed Services app version.
set -eu
SSH=/tmp/k0r4_key_svcstat
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 bash -s << 'REMOTE'
K="kubectl --context admin@eda-compute-cluster"
$K -n eda-system get appinstaller install-services-xns -o jsonpath='{.status}'; echo
$K -n eda-system get appinstaller install-services-xns -o jsonpath='{.spec.apps[0].version.value}'; echo
$K -n eda-system get deploy -o wide 2>/dev/null | grep -i services || true
$K -n eda-system get pods 2>/dev/null | grep -iE 'appstore|services' || true
$K -n eda-system logs deploy/eda-appstore -c eda-appstore --since=15m 2>/dev/null | grep -iE 'services.eda.nokia.com|signature|error' | tail -15
REMOTE
