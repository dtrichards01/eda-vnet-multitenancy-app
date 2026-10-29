#!/bin/bash
# Read-only: Service Tenancy install state, Namespace CR format, free Platform edge Interfaces.
set -eu
SSH=/tmp/k0r4_key_tntd2
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "bash -s" << 'REMOTE'
K="kubectl --context admin@eda-compute-cluster"
BASE=clab-srl-leaf-spine-dcgw
echo "== install"
$K -n eda-system get appinstaller -o custom-columns=NAME:.metadata.name,RESULT:.status.result --no-headers
$K get crd tenants.tenancy.dtrichards01.github.io -o name
$K -n eda-system get manifest -o custom-columns=NAME:.metadata.name,VER:.metadata.annotations.appstore\\.eda\\.nokia\\.com/version-value --no-headers | grep -E 'services|tenancy'
echo "== Namespace CR (clab-pan-d3l)"
$K -n eda-system get namespaces.core.eda.nokia.com clab-pan-d3l -o yaml | sed -n '/^metadata:/,$p' | grep -vE 'managedFields|time:|manager:|operation:|fieldsType|f:|resourceVersion|uid:|creationTimestamp|generation'
echo "== used interfaces in $BASE (BridgeInterface / RoutedInterface / VLAN)"
USED=$( ( $K get bridgeinterfaces.services.eda.nokia.com -A -o jsonpath='{range .items[*]}{.spec.interface}{"\n"}{end}'; \
          $K get routedinterfaces.services.eda.nokia.com -A -o jsonpath='{range .items[*]}{.spec.interface}{"\n"}{end}' ) | sort -u)
echo "$USED" | tr '\n' ' '; echo
echo "== VLAN interfaceSelectors in $BASE"
$K get vlans.services.eda.nokia.com -n $BASE -o custom-columns=NAME:.metadata.name,SEL:.spec.interfaceSelector --no-headers
echo "== edge interfaces in $BASE (name encap labels)"
$K get interfaces.interfaces.eda.nokia.com -n $BASE -o jsonpath='{range .items[*]}{.metadata.name}{"|"}{.spec.encapType}{"|"}{.spec.type}{"|"}{.metadata.labels}{"|"}{.spec.description}{"\n"}{end}' | grep -vE 'isl|system|loopback|ethernet-1-(4[0-9]|5[0-9])' | grep -E '\|Interface\||\|lag\|' | head -60
REMOTE
