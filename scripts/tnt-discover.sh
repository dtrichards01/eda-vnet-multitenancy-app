#!/bin/bash
# Read-only discovery for the Service Tenancy app: pools, roles, users in the base and tenant namespaces.
set -eu
SSH=/tmp/k0r4_key_tntd
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "bash -s" << 'REMOTE'
K="kubectl --context admin@eda-compute-cluster"
for ns in clab-srl-leaf-spine-dcgw clab-pan-d3l; do
  echo "== pools in $ns"
  $K get indexallocationpools.core.eda.nokia.com -n $ns -o custom-columns=NAME:.metadata.name,SEGMENTS:.spec.segments --no-headers | grep -E '^(evi|vni|tunnel-index|vlan)-pool'
done
echo "== evi-pool full spec (tenant)"
$K get indexallocationpools.core.eda.nokia.com -n clab-pan-d3l evi-pool -o yaml | sed -n '/^metadata:/,/^status:/p' | grep -vE 'managedFields|time:|manager:|operation:|fieldsType|f:' | head -40
echo "== roles"
$K get roles.core.eda.nokia.com -A -o custom-columns=NS:.metadata.namespace,NAME:.metadata.name --no-headers | head -20
echo "== a role spec"
R=$($K get roles.core.eda.nokia.com -A -o jsonpath='{.items[0].metadata.namespace}/{.items[0].metadata.name}' 2>/dev/null || true)
[ -n "$R" ] && $K get roles.core.eda.nokia.com -n ${R%%/*} ${R##*/} -o yaml | sed -n '/^spec:/,$p' | head -40
echo "== clusterroles"
$K get clusterroles.core.eda.nokia.com -o custom-columns=NAME:.metadata.name --no-headers | head -20
echo "== namespaces CR"
$K get namespaces.core.eda.nokia.com -A -o custom-columns=NS:.metadata.namespace,NAME:.metadata.name --no-headers
echo "== xnstest still installed?"
$K get crd | grep -c xnstest || true
echo "== BridgeDomains with evi/vni (both namespaces)"
for ns in clab-srl-leaf-spine-dcgw clab-pan-d3l; do
  $K get bridgedomains.services.eda.nokia.com -n $ns -o custom-columns=NS:.metadata.namespace,NAME:.metadata.name,EVIPOOL:.spec.eviPool,ENCAP:.spec.encapOptions,EVI:.status.evi,VNI:.status.vni --no-headers
done
REMOTE
