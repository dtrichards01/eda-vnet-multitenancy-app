#!/bin/bash
# Read-only: confirm the client eth2 ports are unused (no VNET label, no subinterface on the leaf)
# and that client eth2 links are up.
set -eu
SSH=/tmp/k0r4_key_r1s
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "bash -s" << 'REMOTE'
K="kubectl --context admin@eda-compute-cluster"
NS=clab-srl-leaf-spine-dcgw
echo "== Interface labels on the spare ports"
for i in srl-leaf-2-ethernet-1-5 srl-leaf-1-ethernet-1-6 srl-leaf-6-ethernet-1-5 srl-leaf-5-ethernet-1-6; do
  printf '  %-26s %s\n' "$i" "$($K -n $NS get interfaces.interfaces.eda.nokia.com $i -o jsonpath='{.metadata.labels}{"  enc="}{.spec.encapType}{"  lldp="}{.spec.lldp}')"
done
echo "== leaf subinterfaces and network-instance membership on those ports"
for p in "srl-leaf-2 ethernet-1/5" "srl-leaf-1 ethernet-1/6" "srl-leaf-6 ethernet-1/5" "srl-leaf-5 ethernet-1/6"; do
  set -- $p
  echo "-- $1 $2"
  docker exec "$1" sr_cli -d "info flat interface $2" 2>/dev/null | head -8
  docker exec "$1" sr_cli -d "show interface $2 brief" 2>/dev/null | grep -E 'ethernet' | head -4
done
echo "== client eth2"
for c in client-1 client-2 client-5 client-6; do
  printf '  %-9s %s\n' "$c" "$(docker exec $c ip -br link show eth2 2>&1 | tr -s ' ')  addr: $(docker exec $c ip -4 -br addr show eth2 2>/dev/null | tr -s ' ')"
done
REMOTE
